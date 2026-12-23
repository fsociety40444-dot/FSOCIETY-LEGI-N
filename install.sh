#!/usr/bin/env bash

set -Eeuo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

if [[ -n "${PREFIX:-}" && "$PREFIX" == *com.termux* ]] && command -v pkg >/dev/null 2>&1; then
    PLATFORM="Termux"
    echo "[fsociety] Detectado: $PLATFORM"
    pkg update -y
    pkg install -y python git clang make pkg-config libjpeg-turbo libpng freetype
    PYTHON="python"
elif [[ -r /etc/os-release ]]; then
    . /etc/os-release
    case "${ID:-}" in
        kali|debian|ubuntu|linuxmint)
            PLATFORM="Linux"
            echo "[fsociety] Detectado: $PLATFORM"
            if [[ $EUID -eq 0 ]]; then
                SUDO=""
            elif command -v sudo >/dev/null 2>&1; then
                SUDO="sudo"
            else
                echo "[!] Se necesita sudo o ejecutar como root para instalar dependencias del sistema."
                exit 1
            fi
            $SUDO apt-get update
            $SUDO apt-get install -y python3 python3-pil python3-dnspython python3-phonenumbers git ca-certificates curl dnsutils whois nmap
            for package in exiftool ffmpeg tesseract-ocr poppler-utils; do
                $SUDO apt-get install -y "$package" || echo "[fsociety] Dependencia opcional no instalada: $package"
            done
            PYTHON="python3"
            ;;
        *)
            PLATFORM="Linux"
            echo "[fsociety] Detectado: $PLATFORM"
            PYTHON="python3"
            ;;
    esac
else
    echo "[!] No se pudo identificar el sistema operativo."
    exit 1
fi

command -v "$PYTHON" >/dev/null 2>&1 || {
    echo "[!] Python no está instalado."
    exit 1
}

"$PYTHON" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)' || {
    echo "[!] FSOCIETY requiere Python 3.10 o superior."
    exit 1
}

if [[ ! -f "fsociety.py" ]]; then
    echo "[!] No se encontró fsociety.py. Ejecuta el instalador desde la carpeta del proyecto."
    exit 1
fi

echo "[fsociety] Comprobando dependencias..."

if [[ "$PLATFORM" == "Termux" && -s "requirements.txt" ]]; then
    if grep -Ev '^[[:space:]]*(#|$)' requirements.txt | grep -q .; then
        "$PYTHON" -m pip install -r requirements.txt
    fi
fi

mkdir -p reports
chmod 700 reports
chmod +x fsociety.py

"$PYTHON" -m py_compile fsociety.py

echo "[+] Instalación completada."
echo "[fsociety] Para iniciar el programa, ejecuta:"
echo "python3 fsociety.py"
