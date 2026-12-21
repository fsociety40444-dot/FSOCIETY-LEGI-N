#!/usr/bin/env bash
set -Eeuo pipefail

GREEN='\033[0;32m'
RED='\033[0;31m'
CYAN='\033[0;36m'
RESET='\033[0m'

say() { printf "${CYAN}[fsociety]${RESET} %s\n" "$*"; }
ok()  { printf "${GREEN}[+]${RESET} %s\n" "$*"; }
die() { printf "${RED}[!]${RESET} %s\n" "$*" >&2; exit 1; }

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

if [[ -n "${PREFIX:-}" && "$PREFIX" == *com.termux* ]]; then
    PLATFORM="termux"
elif [[ -r /etc/os-release ]]; then
    . /etc/os-release
    PLATFORM="${ID:-linux}"
else
    PLATFORM="unknown"
fi

say "Detectado: $PLATFORM"

if [[ "$PLATFORM" == "termux" ]]; then
    command -v pkg >/dev/null 2>&1 || die "No se encontró pkg. Ejecuta este instalador dentro de Termux."
    pkg update -y
    pkg install -y python git
elif [[ "$PLATFORM" == "kali" || "$PLATFORM" == "debian" || "$PLATFORM" == "ubuntu" || "$PLATFORM" == "linuxmint" ]]; then
    if [[ $EUID -eq 0 ]]; then
        SUDO=""
    elif command -v sudo >/dev/null 2>&1; then
        SUDO="sudo"
    else
        die "Instala sudo o ejecuta como root para instalar paquetes del sistema."
    fi
    $SUDO apt-get update
    $SUDO apt-get install -y python3 python3-pip python3-venv git ca-certificates curl dnsutils whois nmap
    # Opcionales: si algún paquete no existe en el repositorio, no abortar.
    for package in exiftool ffmpeg tesseract-ocr poppler-utils; do
        $SUDO apt-get install -y "$package" || say "Opcional no instalado: $package"
    done
else
    say "Sistema no reconocido. Se intentará continuar con Python y Git ya instalados."
fi

command -v python3 >/dev/null 2>&1 || command -v python >/dev/null 2>&1 || die "Python no está instalado."
command -v git >/dev/null 2>&1 || say "Git no está instalado (no será necesario para ejecutar localmente)."

if command -v python3 >/dev/null 2>&1; then
    PYTHON="python3"
else
    PYTHON="python"
fi

say "Comprobando dependencias Python..."
"$PYTHON" -m pip install --upgrade pip || say "No se pudo actualizar pip; se continúa."
"$PYTHON" -m pip install -r requirements.txt

mkdir -p reports
chmod 700 reports
chmod +x fsociety.py

"$PYTHON" -m py_compile fsociety.py || die "La comprobación de sintaxis falló."
ok "Instalación completada."
say "Ejecuta: $PYTHON fsociety.py"
