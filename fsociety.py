

import argparse
import csv
import concurrent.futures
import hashlib
import ipaddress
import json
import math
import os
import re
import shutil
import socket
import ssl
import subprocess
import sys
import textwrap
import time
import urllib.error
import urllib.parse
import urllib.request
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

RED      = "\033[91m"
DEEPRED  = "\033[31m"
BLUE     = "\033[94m"
DEEPBLUE = "\033[34m"
WHITE    = "\033[97m"
DIM      = "\033[2m"
BOLD     = "\033[1m"
RESET    = "\033[0m"

WIDTH = 64
ITALIC = "\033[3m"

MESSAGE = "A veces el mundo te quiere detener cuando lo estás logrando, no dejes que nadie te detenga"
MASK_FRAME = False  # True = vuelve a poner el marco sólido alrededor de la máscara
UA = "fsociety-OSINT/3.0"
CONTACT_EMAIL = "fsociety40444@gmail.com"

MASK_ART = [
    '⠀⠉⠉⠉⠉⠉⠉⠉⠉⠉⠛⠛⠓⠲⠶⠶⠶⢶⣶⣦⣤⣤⣄⣀⣀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀',
    '⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠉⠉⠛⠛⠛⠿⣿⣶⣦⣤⣀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀',
    '⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣀⣀⣀⣀⣀⡉⠙⠻⣿⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀',
    '⠀⠀⠀⣀⣀⣀⠠⠤⠤⠴⠶⠶⠶⠒⠒⠛⠛⠛⠛⠛⠛⠛⠛⠛⠛⠛⠛⠛⠛⠛⠛⢿⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀',
    '⠈⠉⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣀⣠⣤⣴⣶⠶⠾⠿⠿⠞⡄⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀',
    '⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣠⣤⠴⠚⠛⠋⠉⠁⠀⠀⠀⠀⠀⠀⠀⠀⠹⣦⣀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀',
    '⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣀⠤⠖⠋⠉⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣻⣿⣿⣿⣿⣿⣷⣶⣤⣄⣀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀',
    '⠀⠀⠀⠀⠀⠀⢀⡠⠔⠊⠉⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣴⣿⡿⠛⠉⠉⠉⠉⠉⠉⠙⠻⠿⣿⣷⣦⣦⡀⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀',
    '⠀⠀⠀⠀⠄⠊⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣠⣿⡿⠋⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠙⠻⢿⣿⣦⣤⡄⠀⠀⠀⠀⠀⠀⠀⠀⠀',
    '⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣿⡿⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⣿⣿⣟⣆⠀⠀⠀⠀⠀⠀⠀⠀',
    '⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢸⣿⡇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠙⠻⢿⣦⣀⠀⠀⠀⠀⠀⠀',
    '⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢸⣿⡇⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠙⠿⠋⠀⠀⠀⠀⠀',
    '⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠘⣿⣷⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀',
    '⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠹⣿⣷⣄⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀',
    '⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠙⠿⣿⣷⣦⣄⣀⣀⣀⣀⣀⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀',
    '⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠙⠛⠿⠿⠿⠿⣿⣿⣿⣿⣿⣿⣷⣶⣶⣤⣤⣀⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀',
    '⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠙⠛⠿⣿⣟⠛⠿⢶⣤⡀⠀⠀⠀⠀⠀⠀',
    '⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠙⠷⣄⠀⠈⠙⠷⣄⡀⠀⠀⠀',
    '⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠉⢷⡀⠀⠀⠈⠳⣆⠀⠀',
    '⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠙⣦⠀⠀⠀⠈⢣⠀',
    '⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⢧⠀⠀⠀⠀⢁',
    '⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⢧⠀⠀⠀⠀',
    '⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠘⡇⠀⠀⠀',
    '⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢹⠀⠀⠀',
    '⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠀⠀⠀',
]


def clear():
    os.system("clear" if os.name == "posix" else "cls")


def box_line(text, color=WHITE, width=WIDTH):
    return f"{DEEPRED}\u2551{RESET}{color} {text.ljust(width - 1)}{RESET}{DEEPRED}\u2551{RESET}"


def term_cols():
    return shutil.get_terminal_size((80, 24)).columns


def center_pad(width):
    """Espacios a la izquierda para centrar algo de `width` columnas."""
    return " " * max(0, (term_cols() - width) // 2)


def print_mask():
    lines = list(MASK_ART)
    if not MASK_FRAME:
        # Quita el marco sólido (misma geometría, solo lo deja en blanco)
        blank = "\u2800"

        def unframe(l):
            l = list(l)
            for i in (0, 1, -1, -2):
                l[i] = blank
            if l[2] in "\u2847\u2807":   # borde interior izquierdo del marco
                l[2] = blank
            if l[-3] == "\u28b8":          # borde interior derecho del marco
                l[-3] = blank
            return "".join(l)

        lines = [unframe(l) for l in lines[1:41]] + lines[41:]
    pad = center_pad(max(len(l) for l in lines))
    print()
    for line in lines:
        print(pad + line)  # sin color
    print()


def banner():
    clear()
    print_mask()
    title = "\U0001F3AD  F S O C I E T Y"
    sub = "CYBER OSINT & SECURITY TOOLKIT"
    env = "Termux / Kali / Linux"
    print(center_pad(len(title) + 1) + f"{BOLD}{title}{RESET}")  # el emoji ocupa 2 columnas
    print(center_pad(len(sub)) + f"{BOLD}{sub}{RESET}")
    print(center_pad(len(env)) + f"{DIM}{env}{RESET}")
    print()
    for line in textwrap.wrap(MESSAGE, width=max(20, min(56, term_cols() - 4))):
        print(center_pad(len(line)) + f"{ITALIC}{line}{RESET}")
    contact = f"¿Algun error? Escribe a {CONTACT_EMAIL}"
    print(center_pad(len(contact)) + f"{DIM}{contact}{RESET}")
    print("\n")


def pause():
    input(f"\n{DIM}Presiona ENTER para volver al menu...{RESET}")


def ask(prompt, indent=""):
    return input(f"{indent}{DEEPRED}[{RESET}{BOLD}{RED}fsociety{RESET}{DEEPRED}]{RESET} {BLUE}{prompt}{RESET}").strip()


def menu_row(number, label):
    return f" {DEEPRED}[{RESET}{BOLD}{RED}{number:>2}{RESET}{DEEPRED}]{RESET} {BLUE}{label}{RESET}"


DASH = "\u2500"


def section(title):
    filler = DASH * max(0, 50 - len(title))
    print(f"\n{DEEPRED}{DASH * 3}{RESET} {BOLD}{RED}{title}{RESET} {DEEPRED}{filler}{RESET}")


def field(k, v):
    print(f"{BLUE}{k:22}{RESET}: {WHITE}{v}{RESET}")


def warn(msg):
    print(f"{RED}{msg}{RESET}")


def ok(msg):
    print(f"{BLUE}{msg}{RESET}")


MAX_HTTP_BYTES = 2_000_000
REPORT_DIR = Path("reports")


def request_json(url, timeout=12):
    """Fetch JSON with scheme checks, a timeout, and a bounded response size."""
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("Solo se permiten URLs HTTPS válidas sin credenciales embebidas.")
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as response:
        length = response.headers.get("Content-Length")
        if length and int(length) > MAX_HTTP_BYTES:
            raise ValueError("Respuesta demasiado grande; se canceló por seguridad.")
        raw = response.read(MAX_HTTP_BYTES + 1)
        if len(raw) > MAX_HTTP_BYTES:
            raise ValueError("Respuesta excede el límite de tamaño permitido.")
        return json.loads(raw.decode("utf-8", "replace"))


def save_report(name, data):
    """Save reports privately; avoid collisions and unsafe filenames."""
    REPORT_DIR.mkdir(mode=0o700, parents=True, exist_ok=True)
    try:
        REPORT_DIR.chmod(0o700)
    except OSError:
        pass
    safe_name = re.sub(r"[^a-zA-Z0-9_-]", "_", str(name))[:48] or "report"
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S_%fZ")
    path = REPORT_DIR / f"{safe_name}_{stamp}.json"
    payload = {
        "_fsociety_report": {"schema_version": 2, "created_utc": datetime.now(timezone.utc).isoformat(),
                             "tool": "fsociety", "note": "Resultados OSINT; verificar manualmente y respetar privacidad."},
        "data": data,
    }
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    fd = os.open(path, flags, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    ok(f"[+] Informe guardado con permisos privados: {path}")
    return str(path)


def valid_domain(domain):
    domain = domain.strip().rstrip(".")
    try:
        domain = domain.encode("idna").decode("ascii").lower()
    except (UnicodeError, AttributeError):
        return None
    pattern = r"(?=.{1,253}$)([a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}"
    return domain if re.fullmatch(pattern, domain) else None


def validate_public_url(raw, default_scheme="https"):
    """Validate a public HTTP(S) URL and reject private/reserved destinations."""
    raw = raw.strip()
    url = raw if re.match(r"^https?://", raw, re.I) else f"{default_scheme}://{raw}"
    parts = urllib.parse.urlsplit(url)
    if parts.scheme.lower() not in ("http", "https") or not parts.hostname:
        raise ValueError("URL inválida: usa un dominio o una URL HTTP(S).")
    if parts.username or parts.password or parts.port not in (None, 80, 443):
        raise ValueError("No se permiten credenciales ni puertos personalizados en esta consulta.")
    host = parts.hostname.rstrip(".").lower()
    try:
        ip = ipaddress.ip_address(host)
        if not ip.is_global:
            raise ValueError("La URL apunta a una IP privada/reservada; bloqueada.")
    except ValueError as exc:
        if "privada/reservada" in str(exc):
            raise
        domain = valid_domain(host)
        if not domain:
            raise ValueError("Nombre de host no válido.")
        try:
            resolved = {ipaddress.ip_address(x[4][0]) for x in socket.getaddrinfo(domain, parts.port or (443 if parts.scheme == "https" else 80))}
        except socket.gaierror as e:
            raise ValueError(f"No se pudo resolver el host: {e}")
        if not resolved or any(not ip.is_global for ip in resolved):
            raise ValueError("El host resuelve a IP privada/reservada o mixta; bloqueado.")
    return urllib.parse.urlunsplit((parts.scheme.lower(), parts.netloc, parts.path or "/", parts.query, ""))


# 01. Telefono — reconocimiento regional multifuente
# Fuentes:
# - Google libphonenumber (metadatos mundiales de numeracion/geocodificacion).
# - WorldPhoneNumberDataset (MIT): https://github.com/levzb/WorldPhoneNumberDataset
#   Snapshot descargable: dataset/AllCountries.csv (seleccion de 116 paises).
# - Ladas mexicanas verificadas con listados de numeracion publicados y referencias ITU.
# El prefijo describe el area de asignacion del rango, nunca la ubicacion actual del titular.

_CO_FIXED_LINE_AREAS = {
    "601": "Bogota D.C. y Cundinamarca",
    "602": "Valle del Cauca, Cauca y Narino",
    "604": "Antioquia, Cordoba y Choco",
    "605": "Atlantico, Bolivar, Cesar, La Guajira, Magdalena y Sucre",
    "606": "Caldas, Quindio y Risaralda",
    "607": "Arauca, Norte de Santander y Santander",
    "608": ("Amazonas, Boyaca, Casanare, Caqueta, Guaviare, Guainia, "
            "Huila, Meta, Tolima, Putumayo, San Andres, Vaupes y Vichada"),
}

# Ladas mexicanas concretas: clave -> (localidad principal, estado).
# El area puede cubrir varias localidades; por eso se informa como asignacion regional.
_MX_LADA_OVERRIDES = {
    "55": ("Ciudad de Mexico", "Ciudad de Mexico"),
    "33": ("Guadalajara", "Jalisco"),
    "81": ("Monterrey", "Nuevo Leon"),
    "664": ("Tijuana", "Baja California"),
    "222": ("Puebla", "Puebla"),
    "477": ("Leon", "Guanajuato"),
    "656": ("Ciudad Juarez", "Chihuahua"),
    "871": ("Torreon", "Coahuila"),
    "442": ("Queretaro", "Queretaro"),
    "444": ("San Luis Potosi", "San Luis Potosi"),
    "999": ("Merida", "Yucatan"),
    "667": ("Culiacan", "Sinaloa"),
    "443": ("Morelia", "Michoacan"),
    "449": ("Aguascalientes", "Aguascalientes"),
    "844": ("Saltillo", "Coahuila"),
    "618": ("Durango", "Durango"),
    "722": ("Toluca", "Estado de Mexico"),
    "614": ("Chihuahua", "Chihuahua"),
    "662": ("Hermosillo", "Sonora"),
    "899": ("Reynosa", "Tamaulipas"),
    "492": ("Zacatecas", "Zacatecas"),
    "868": ("Matamoros", "Tamaulipas"),
    "961": ("Tuxtla Gutierrez", "Chiapas"),
    "833": ("Tampico", "Tamaulipas"),
    "229": ("Veracruz", "Veracruz"),
    "998": ("Cancun", "Quintana Roo"),
    "744": ("Acapulco", "Guerrero"),
    "644": ("Ciudad Obregon", "Sonora"),
    "668": ("Los Mochis", "Sinaloa"),
    "747": ("Chilpancingo", "Guerrero"),
    "777": ("Cuernavaca", "Morelos"),
    "834": ("Ciudad Victoria", "Tamaulipas"),
    "462": ("Irapuato", "Guanajuato"),
    "228": ("Xalapa", "Veracruz"),
    "951": ("Oaxaca", "Oaxaca"),
    "993": ("Villahermosa", "Tabasco"),
    "913": ("Centla", "Tabasco"),
    "914": ("Nacajuca", "Tabasco"),
    "917": ("Huimanguillo", "Tabasco"),
    "932": ("Teapa", "Tabasco"),
    "936": ("Macuspana", "Tabasco"),
}

_PHONE_PREFIX_DATA_URL = (
    "https://raw.githubusercontent.com/levzb/WorldPhoneNumberDataset/"
    "main/dataset/AllCountries.csv"
)
_PHONE_PREFIX_CACHE_FILE = Path.home() / ".cache" / "fsociety" / "phone_prefixes.csv"
_PHONE_PREFIX_CACHE_MAX_BYTES = 1_500_000
_PHONE_PREFIX_ROWS = None
_PHONE_PREFIX_LOAD_SOURCE = "No disponible"

_PHONE_REGION_NAME_ALIASES = {
    "US": {"united states", "united states of america"},
    "CA": {"canada"},
    "PR": {"puerto rico"},
    "DO": {"dominican republic"},
    "VI": {"us virgin islands", "virgin islands, u.s."},
    "GU": {"guam"},
    "AS": {"american samoa"},
    "MP": {"northern mariana islands"},
}


def _phone_normalize_label(value):
    """Normaliza nombres para comparar etiquetas con/sin tildes."""
    value = unicodedata.normalize("NFKD", str(value or ""))
    value = "".join(ch for ch in value if not unicodedata.combining(ch))
    return re.sub(r"\s+", " ", value).strip().casefold()


_PHONE_GEOCODER_LANGUAGES = (
    "es", "en", "pt", "fr", "de", "it", "ru", "zh", "ja",
    "ar", "ko", "nl", "sv", "no", "da", "fi", "pl", "cs",
    "tr", "id", "th", "vi", "uk",
)


def _phone_read_prefix_csv(raw_text):
    """Lee filas regionales CSV y descarta codigos que no sean prefijos reales."""
    rows = []
    reader = csv.DictReader(raw_text.splitlines())
    required = {"Country", "Subdivision", "PrimaryCityOrNote", "CountryCode", "LocalAreaCode"}
    if not reader.fieldnames or not required.issubset(set(reader.fieldnames)):
        return rows
    for row in reader:
        country = (row.get("Country") or "").strip()
        country_code = (row.get("CountryCode") or "").strip()
        subdivision = (row.get("Subdivision") or "").strip()
        city = (row.get("PrimaryCityOrNote") or "").strip()
        if not country or not country_code.startswith("+"):
            continue
        for raw_prefix in (row.get("LocalAreaCode") or "").split(","):
            prefix = raw_prefix.strip()
            # Los ceros iniciales son significativos en varios paises.
            if re.fullmatch(r"\d{1,6}", prefix):
                rows.append({
                    "country": country,
                    "country_code": country_code,
                    "subdivision": subdivision,
                    "city": "" if city in ("—", "-", "N/A") else city,
                    "prefix": prefix,
                })
    return rows


def _phone_load_prefix_rows(force_refresh=False):
    """Carga la base global una vez; cachea localmente y funciona offline con cache."""
    global _PHONE_PREFIX_ROWS, _PHONE_PREFIX_LOAD_SOURCE
    if _PHONE_PREFIX_ROWS is not None and not force_refresh:
        return _PHONE_PREFIX_ROWS

    raw_text = None
    cache_path = _PHONE_PREFIX_CACHE_FILE
    cache_fresh = False
    try:
        if cache_path.is_file() and cache_path.stat().st_size <= _PHONE_PREFIX_CACHE_MAX_BYTES:
            age_seconds = max(0, time.time() - cache_path.stat().st_mtime)
            cache_fresh = age_seconds < 30 * 24 * 3600
            raw_text = cache_path.read_text(encoding="utf-8-sig")
            _PHONE_PREFIX_LOAD_SOURCE = "Cache local WorldPhoneNumberDataset (MIT)"
    except OSError:
        raw_text = None

    if force_refresh or raw_text is None or not cache_fresh:
        try:
            req = urllib.request.Request(
                _PHONE_PREFIX_DATA_URL,
                headers={"User-Agent": UA, "Accept": "text/csv"},
            )
            with urllib.request.urlopen(req, timeout=6) as response:
                payload = response.read(_PHONE_PREFIX_CACHE_MAX_BYTES + 1)
            if len(payload) <= _PHONE_PREFIX_CACHE_MAX_BYTES:
                candidate_text = payload.decode("utf-8-sig", "replace")
                candidate_rows = _phone_read_prefix_csv(candidate_text)
                if candidate_rows:
                    raw_text = candidate_text
                    _PHONE_PREFIX_LOAD_SOURCE = "WorldPhoneNumberDataset (MIT), descarga HTTPS"
                    try:
                        cache_path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
                        temp_path = cache_path.with_suffix(".tmp")
                        temp_path.write_text(raw_text, encoding="utf-8")
                        try:
                            temp_path.chmod(0o600)
                        except OSError:
                            pass
                        temp_path.replace(cache_path)
                    except OSError:
                        pass
        except Exception:
            # La base en cache y los metadatos integrados siguen disponibles sin red.
            if raw_text is None:
                _PHONE_PREFIX_LOAD_SOURCE = "Solo metadatos locales de libphonenumber"

    _PHONE_PREFIX_ROWS = _phone_read_prefix_csv(raw_text) if raw_text else []
    return _PHONE_PREFIX_ROWS


def _phone_match_global_prefix(parsed, phone_lib, country_name_en):
    """Busca el prefijo nacional mas largo en la seleccion global de regiones."""
    rows = _phone_load_prefix_rows()
    if not rows:
        return None

    country_code = "+" + str(parsed.country_code)
    national_number = phone_lib.national_significant_number(parsed)
    number_variants = [national_number]
    region_code = phone_lib.region_code_for_number(parsed) or ""
    # En Argentina, los moviles internacionales llevan un 9 delante del area code.
    if region_code == "AR" and national_number.startswith("9"):
        number_variants.append(national_number[1:])

    candidates = [row for row in rows if row["country_code"] == country_code]
    countries_for_code = {_phone_normalize_label(row["country"]) for row in candidates}
    if len(countries_for_code) > 1:
        allowed_names = set(_PHONE_REGION_NAME_ALIASES.get(region_code, set()))
        if country_name_en:
            allowed_names.add(_phone_normalize_label(country_name_en))
        candidates = [row for row in candidates if _phone_normalize_label(row["country"]) in allowed_names]

    matches = []
    for row in candidates:
        if any(number.startswith(row["prefix"]) for number in number_variants):
            matches.append(row)
    if not matches:
        return None

    longest = max(len(row["prefix"]) for row in matches)
    matches = [row for row in matches if len(row["prefix"]) == longest]
    cities = sorted({row["city"] for row in matches if row["city"]}, key=str.casefold)
    subdivisions = sorted({row["subdivision"] for row in matches if row["subdivision"] and row["subdivision"] not in ("—", "-")}, key=str.casefold)
    return {
        "prefix": matches[0]["prefix"],
        "locality": " / ".join(cities[:4]) if cities else "No especificada en la base",
        "region": " / ".join(subdivisions[:4]) if subdivisions else "No especificada en la base",
        "match_count": len(matches),
        "ambiguous": len(cities) > 1 or len(subdivisions) > 1,
        "source": _PHONE_PREFIX_LOAD_SOURCE,
    }


def _phone_type_label(phone_lib, parsed):
    try:
        number_type = phone_lib.number_type(parsed)
        type_names = {
            getattr(phone_lib.PhoneNumberType, "FIXED_LINE", object()): "Linea fija",
            getattr(phone_lib.PhoneNumberType, "MOBILE", object()): "Movil",
            getattr(phone_lib.PhoneNumberType, "FIXED_LINE_OR_MOBILE", object()): "Fijo o movil",
            getattr(phone_lib.PhoneNumberType, "TOLL_FREE", object()): "Gratis / toll-free",
            getattr(phone_lib.PhoneNumberType, "PREMIUM_RATE", object()): "Tarifa premium",
            getattr(phone_lib.PhoneNumberType, "VOIP", object()): "VoIP",
            getattr(phone_lib.PhoneNumberType, "SHARED_COST", object()): "Costo compartido",
            getattr(phone_lib.PhoneNumberType, "PERSONAL_NUMBER", object()): "Numero personal",
            getattr(phone_lib.PhoneNumberType, "PAGER", object()): "Buscapersonas",
            getattr(phone_lib.PhoneNumberType, "UAN", object()): "Numero de servicio",
            getattr(phone_lib.PhoneNumberType, "UNKNOWN", object()): "No identificado",
        }
        return type_names.get(number_type, "No identificado")
    except Exception:
        return "No identificado"


def _phone_location_info(parsed, phone_lib, geocoder, valid):
    """Fusiona lada/prefijo local, geocoder mundial y reglas regionales conocidas."""
    region_code = phone_lib.region_code_for_number(parsed) or ""
    try:
        country_name = (
            geocoder.country_name_for_number(parsed, "es")
            or geocoder.country_name_for_number(parsed, "en")
            or region_code
            or "No disponible"
        )
        country_name_en = geocoder.country_name_for_number(parsed, "en") or country_name
    except Exception:
        country_name = region_code or "No disponible"
        country_name_en = country_name

    # Primero el prefijo local mas especifico. Se aplica tambien a moviles:
    # algunos paises asignan rangos moviles por zona, pero la portabilidad limita precision.
    prefix_match = None
    national_number = phone_lib.national_significant_number(parsed)
    if region_code == "MX":
        mx_codes = sorted(_MX_LADA_OVERRIDES, key=len, reverse=True)
        for code in mx_codes:
            if national_number.startswith(code):
                locality, subdivision = _MX_LADA_OVERRIDES[code]
                prefix_match = {
                    "prefix": code,
                    "locality": locality,
                    "region": subdivision,
                    "match_count": 1,
                    "ambiguous": False,
                    "source": "Tabla de LADAS regionales de Mexico (referencias publicas)",
                }
                break

    if prefix_match is None:
        prefix_match = _phone_match_global_prefix(parsed, phone_lib, country_name_en)

    # Geocodificador de Google libphonenumber: fallback mundial para region/ciudad.
    country_variants = {_phone_normalize_label(country_name), _phone_normalize_label(region_code)}
    geo_region = "No disponible para este rango de numeracion"
    for language in _PHONE_GEOCODER_LANGUAGES:
        try:
            localized_country = geocoder.country_name_for_number(parsed, language) or ""
            if localized_country:
                country_variants.add(_phone_normalize_label(localized_country))
        except Exception:
            continue

    for language in _PHONE_GEOCODER_LANGUAGES:
        lookup_functions = []
        if valid:
            lookup_functions.append(getattr(geocoder, "description_for_valid_number", None))
        lookup_functions.append(getattr(geocoder, "description_for_number", None))
        for lookup in lookup_functions:
            if lookup is None:
                continue
            try:
                candidate = (lookup(parsed, language) or "").strip()
            except Exception:
                continue
            if candidate and _phone_normalize_label(candidate) not in country_variants:
                geo_region = candidate
                break
        if geo_region != "No disponible para este rango de numeracion":
            break

    # Conserva la agrupacion colombiana de los codigos geograficos fijos.
    if region_code == "CO" and valid:
        try:
            fixed_line = getattr(phone_lib.PhoneNumberType, "FIXED_LINE", None)
            if fixed_line is not None and phone_lib.number_type(parsed) == fixed_line:
                area_code = national_number[:3]
                if area_code in _CO_FIXED_LINE_AREAS:
                    geo_region = _CO_FIXED_LINE_AREAS[area_code]
        except Exception:
            pass

    if prefix_match:
        # El prefijo exacto proporciona la localidad; el geocoder refuerza la region.
        region = prefix_match["region"]
        if region in ("", "No especificada en la base"):
            region = geo_region
        locality = prefix_match["locality"]
        confidence = "Media: prefijo regional encontrado; puede ser compartido o portable" if prefix_match["ambiguous"] else "Alta para el area de asignacion del prefijo; no para ubicacion actual"
        source = prefix_match["source"]
        prefix = prefix_match["prefix"]
    else:
        region = geo_region
        locality = "No identificada por el prefijo disponible"
        confidence = "Media: region estimada por metadatos" if region != "No disponible para este rango de numeracion" else "Limitada: solo se puede identificar el pais"
        source = "Google libphonenumber (fallback mundial)"
        prefix = "No disponible"

    return {
        "country_name": country_name,
        "region": region,
        "locality": locality,
        "regional_prefix": prefix,
        "location_confidence": confidence,
        "location_source": source,
        "geocoder_region": geo_region,
        "national_number": national_number,
        "region_code": region_code,
    }


# Operadores moviles de Colombia por prefijo (NDC) y bloque de numeracion.
# Fuentes: CRC y listados publicos. Indica a quien se asigno el numero;
# con portabilidad numerica el operador actual puede ser otro.
# Bloques (desde, hasta) sobre los ultimos 7 digitos, para prefijos compartidos.
_CO_MOBILE_BLOCKS = {
    "302": [(2000000, 4699999, "Tigo"), (4700000, 8699999, "WOM")],
    "304": [(2000000, 3899999, "Tigo")],
    "305": [(7000000, 9599999, "ETB")],
    "319": [(2000000, 7999999, "Virgin Mobile"), (8000000, 9999999, "Tigo (antes Movistar)")],
    "323": [(2000000, 5999999, "Claro"), (6000000, 9999999, "WOM")],
    "324": [(1000000, 1999999, "WOM"), (2000000, 6999999, "Tigo"), (7000000, 9999999, "WOM")],
}
_CO_MOBILE_NDC = {
    **dict.fromkeys(("300", "301", "303"), "Tigo"),
    "304": "Tigo o ETB (prefijo compartido)",
    "305": "Movil Exito o Tigo (prefijo compartido)",
    **dict.fromkeys(("310", "311", "312", "313", "314", "320", "321", "322"), "Claro"),
    **dict.fromkeys(("315", "316", "317", "318"), "Tigo (antes Movistar)"),
    "333": "Operador virtual (Virgin, Suma u otro)",
    "350": "WOM",
    "351": "WOM",
}


def _co_operator(national_number):
    """Operador de un movil colombiano (10 digitos que empiezan por 3) o None."""
    if len(national_number) != 10 or not national_number.startswith("3") or not national_number.isdigit():
        return None
    ndc, subscriber = national_number[:3], int(national_number[3:])
    for low, high, name in _CO_MOBILE_BLOCKS.get(ndc, ()):
        if low <= subscriber <= high:
            return name
    return _CO_MOBILE_NDC.get(ndc)


def _phone_operator(parsed, phone_lib):
    """Operador del rango: tabla propia para Colombia, libphonenumber para el resto."""
    if parsed.country_code == 57:
        name = _co_operator(phone_lib.national_significant_number(parsed))
        if name:
            return name
    try:
        from phonenumbers import carrier
        return carrier.name_for_number(parsed, "es") or "No identificado"
    except Exception:
        return "No identificado"


def _phone_intelligence_summary(location, valid, possible, line_type, carrier_name, time_zones):
    """Crea una explicacion heuristica a partir de señales independientes."""
    country = location.get("country_name", "Pais no identificado")
    region = location.get("region", "Region no identificada")
    locality = location.get("locality", "No identificada")
    prefix = location.get("regional_prefix", "No disponible")

    if locality != "No identificada por el prefijo disponible":
        summary = f"La numeracion coincide con el area de {locality}, {region} (prefijo {prefix}) en {country}."
    elif region != "No disponible para este rango de numeracion":
        summary = f"El rango se asocia con {region}, {country}; no hay una localidad mas precisa confirmada por el prefijo."
    else:
        summary = f"Se identifico {country}, pero los datos publicos disponibles no permiten precisar una localidad."

    validation = "numero valido segun el plan actual" if valid else ("longitud posible, pero rango no validado" if possible else "numero no validado por el plan actual")
    details = [f"Validacion: {validation}.", f"Tipo estimado: {line_type}."]
    if carrier_name:
        details.append(f"Metadato de operador del rango: {carrier_name}.")
    if time_zones:
        details.append(f"Zona(s) horaria(s) asociada(s): {time_zones}.")
    return summary + " " + " ".join(details)


def phone_module(number=None):
    try:
        import phonenumbers
        from phonenumbers import geocoder
    except ImportError:
        warn("Instala la dependencia: pip install phonenumbers")
        return

    number = number or ask("Numero (ej. 310 123 4567; extranjeros con +): ")
    try:
        parsed = phonenumbers.parse(number, "CO")  # sin "+" se asume Colombia
    except phonenumbers.NumberParseException as e:
        warn(f"Numero no valido: {e}")
        return

    valid = phonenumbers.is_valid_number(parsed)
    possible = phonenumbers.is_possible_number(parsed)
    region_code = phonenumbers.region_code_for_number(parsed) or "No disponible"
    location = _phone_location_info(parsed, phonenumbers, geocoder, valid)

    operator = _phone_operator(parsed, phonenumbers)

    result = {
        "input_last4": re.sub(r"\D", "", number)[-4:],
        "valid": valid,
        "possible": possible,
        "e164": phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164),
        "international": phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.INTERNATIONAL),
        "country_region_code": region_code,
        "country_name": location["country_name"],
        "region": location["region"],
        "locality_or_area": location["locality"],
        "regional_prefix": location["regional_prefix"],
        "operador": operator,
    }

    section("PHONE NUMBER INTELLIGENCE")
    for key, value in result.items():
        field(key, value)

    # El informe conserva exactamente los campos solicitados.
    save_report("phone_audit", result)




def phone_digital_footprint_module(number=None):
    """Autoauditoria de menciones públicas exactas del número del propio usuario."""
    section("PHONE NUMBER DIGITAL FOOTPRINT")
    number = (number or ask("Tu número (incluye + y código de país si no es de Colombia): ")).strip()
    try:
        import phonenumbers
        parsed = phonenumbers.parse(number, "CO")
        if not phonenumbers.is_valid_number(parsed):
            warn("El número no parece válido. Revisa el código de país.")
            return
        e164 = phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
        international = phonenumbers.format_number(
            parsed, phonenumbers.PhoneNumberFormat.INTERNATIONAL
        )
    except ImportError:
        warn("Instala la dependencia: pip install phonenumbers")
        return
    except Exception as exc:
        warn(f"No se pudo validar el número: {exc}")
        return

    confirm = ask("Confirma que es tu número o tienes autorización expresa. Escribe SI: ")
    if confirm.strip().upper() != "SI":
        warn("Auditoría cancelada.")
        return

    # Variantes exactas del número para ampliar la cobertura de páginas públicas
    # indexadas, sin consultar cuentas ni servicios privados.
    national = phonenumbers.format_number(
        parsed, phonenumbers.PhoneNumberFormat.NATIONAL
    )
    variants = {
        e164,
        international,
        re.sub(r"\D", "", international),
        national,
        re.sub(r"\D", "", national),
    }
    queries = [f'"{value}"' for value in sorted(variants) if value]

    results, seen = [], set()
    for query in queries:
        try:
            batch = public_web_search(query, max_results=12)
        except Exception as exc:
            warn(f"Error de búsqueda: {exc}")
            continue
        for item in batch:
            url = item.get("url", "")
            if url and url not in seen:
                seen.add(url)
                results.append(item)

    field("Número auditado", "••••••" + e164[-4:])
    field("Variantes consultadas", len(queries))
    field("Menciones encontradas", len(results))
    if results:
        _print_search_results(results, max_results=20)
    else:
        print("Sin resultados.")

    save_report("phone_digital_footprint", {
        "number_masked": "••••••" + e164[-4:],
        "query_count": len(queries),
        "results": results,
        "result_count": len(results),
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "scope": "exact phone-number variants in publicly indexed web pages",
    })


# 02. IP pública (IPv4/IPv6) + geolocalización aproximada
def ip_module(ip=None):
    if not _confirm_authorized("la IP propia o el activo autorizado"):
        return
    ip = ip or ask("IP publica propia/autorizada (IPv4 o IPv6, vacio = tu IP actual): ")
    try:
        if not ip:
            ip = request_json("https://api64.ipify.org?format=json")["ip"]
        parsed = ipaddress.ip_address(ip)
    except Exception as e:
        warn(f"IP invalida o no se pudo resolver: {e}")
        return
    if not parsed.is_global:
        warn(f"IP privada/reservada: {parsed}. No tiene geolocalizacion publica.")
        return
    try:
        data = request_json("https://ipwho.is/" + urllib.parse.quote(str(parsed)))
    except Exception as e:
        warn(f"No se pudo consultar el servicio de geolocalizacion: {e}")
        return
    if data.get("success") is not True:
        warn(f"Consulta fallida: {data.get('message', 'sin detalle')}")
        return
    data = {
        "ip": data.get("ip", str(parsed)),
        "country": data.get("country"),
        "region": data.get("region"),
        "city": data.get("city"),
        "postal_code": data.get("postal"),
        "latitude": data.get("latitude"),
        "longitude": data.get("longitude"),
        "timezone": (data.get("timezone") or {}).get("id"),
        "isp": (data.get("connection") or {}).get("isp"),
        "org": (data.get("connection") or {}).get("org"),
        "asn": (data.get("connection") or {}).get("asn"),
        "proxy": (data.get("security") or {}).get("proxy"),
        "hosting": (data.get("security") or {}).get("hosting"),
    }

    try:
        host = socket.gethostbyaddr(str(parsed))[0]
    except Exception:
        host = "No disponible"
    section("PUBLIC IP INTELLIGENCE")
    for k, v in data.items():
        field(k, v)
    field("reverse_dns", host)
    if data.get("latitude") is not None and data.get("longitude") is not None:
        field("coordenadas_aproximadas", f"{data['latitude']}, {data['longitude']}")
    data["reverse_dns"] = host
    save_report("ip_metadata", data)


# 03. Dominio: DNS + TLS
def domain_module(domain=None):
    raw = domain or ask("Dominio (sin https://): ")
    domain = valid_domain(raw)
    if not domain:
        warn("Formato de dominio no reconocido.")
        return
    result = {"domain": domain, "resolved_ips": [], "tls": {}, "checked_utc": datetime.now(timezone.utc).isoformat()}
    try:
        result["resolved_ips"] = sorted({x[4][0] for x in socket.getaddrinfo(domain, None)})
    except Exception as e:
        result["dns_error"] = str(e)
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((domain, 443), timeout=6) as sock:
            with ctx.wrap_socket(sock, server_hostname=domain) as ssock:
                cert = ssock.getpeercert()
                result["tls"] = {
                    "tls_version": ssock.version(),
                    "subject": cert.get("subject"),
                    "issuer": cert.get("issuer"),
                    "not_before": cert.get("notBefore"),
                    "not_after": cert.get("notAfter"),
                }
    except Exception as e:
        result["tls_error"] = str(e)
    section("DOMAIN / DNS / TLS AUDIT")
    field("Dominio", domain)
    field("Direcciones DNS", ", ".join(result["resolved_ips"]) or "No resueltas")
    field("TLS", result.get("tls") or result.get("tls_error", "No disponible"))
    save_report("domain_audit", result)
    return result


# 04. WHOIS (cliente raw socket, sin dependencias externas)
def _whois_query(server, query, timeout=8):
    with socket.create_connection((server, 43), timeout=timeout) as s:
        s.sendall((query + "\r\n").encode())
        data = b""
        while True:
            chunk = s.recv(4096)
            if not chunk:
                break
            data += chunk
        return data.decode("utf-8", "replace")


def whois_lookup(domain, timeout=8):
    tld = domain.rsplit(".", 1)[-1]
    try:
        iana_resp = _whois_query("whois.iana.org", tld, timeout)
    except Exception as e:
        return f"No se pudo contactar whois.iana.org: {e}"
    m = re.search(r"(?im)^refer:\s*(\S+)", iana_resp)
    if not m:
        return iana_resp
    registry_server = m.group(1)
    try:
        registry_resp = _whois_query(registry_server, domain, timeout)
    except Exception as e:
        return iana_resp + f"\n\n[No se pudo consultar {registry_server}: {e}]"
    m2 = re.search(r"(?im)^\s*(?:Registrar WHOIS Server|WHOIS Server):\s*(\S+)", registry_resp)
    if m2 and m2.group(1) and m2.group(1) != registry_server:
        try:
            deeper = _whois_query(m2.group(1), domain, timeout)
            if deeper.strip():
                return deeper
        except Exception:
            pass
    return registry_resp


def whois_module(domain=None):
    raw = domain or ask("Dominio para WHOIS (sin https://): ")
    domain = valid_domain(raw)
    if not domain:
        warn("Formato de dominio no reconocido.")
        return
    section("WHOIS LOOKUP")
    text = whois_lookup(domain)
    print(f"{WHITE}{text.strip()[:4000]}{RESET}")
    save_report("whois_lookup", {"domain": domain, "raw": text})


# 05. Enumeracion de subdominios via Certificate Transparency (crt.sh)
def _crtsh_subdomains(domain, timeout=25):
    query = urllib.parse.quote(f"%.{domain}")
    url = f"https://crt.sh/?q={query}&output=json"
    data = request_json(url, timeout=timeout)
    names = set()
    for entry in data:
        for raw_name in str(entry.get("name_value", "")).split("\n"):
            name = raw_name.strip().lower().lstrip("*.")
            if name and (name == domain or name.endswith("." + domain)):
                names.add(name)
    return sorted(names)


def subdomains_module(domain=None):
    raw = domain or ask("Dominio para enumerar subdominios (sin https://): ")
    domain = valid_domain(raw)
    if not domain:
        warn("Formato de dominio no reconocido.")
        return
    try:
        names = _crtsh_subdomains(domain)
    except Exception as e:
        warn(f"No se pudo consultar crt.sh (puede estar saturado): {e}")
        return
    section(f"SUBDOMAIN ENUMERATION (crt.sh) — {len(names)} encontrados")
    for n in names[:200]:
        print(f"{BLUE}\u2022{RESET} {WHITE}{n}{RESET}")
    if len(names) > 200:
        print(f"{DIM}... y {len(names) - 200} mas (ver informe guardado).{RESET}")
    save_report("subdomains", {"domain": domain, "count": len(names), "subdomains": names})


# 06. Cabeceras HTTP de seguridad
SECURITY_HEADERS = {
    "strict-transport-security": "Fuerza conexiones HTTPS (HSTS)",
    "content-security-policy": "Mitiga inyeccion de contenido/XSS",
    "x-content-type-options": "Evita MIME sniffing",
    "x-frame-options": "Mitiga clickjacking",
    "referrer-policy": "Controla la fuga de informacion por Referer",
    "permissions-policy": "Restringe el acceso a APIs del navegador",
    "cross-origin-opener-policy": "Aisla el contexto de navegacion (Spectre/XS-Leaks)",
}


def headers_module(target=None):
    if not _confirm_authorized("el sitio web propio/autorizado"):
        return
    raw = target or ask("Dominio o URL propio/autorizado (ej. ejemplo.com): ")
    try:
        url = validate_public_url(raw)
    except ValueError as e:
        warn(f"Destino rechazado: {e}")
        return
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    class PublicOnlyRedirectHandler(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            try:
                validate_public_url(newurl)
            except ValueError:
                warn("Redirección a destino privado/no válido bloqueada.")
                return None
            return super().redirect_request(req, fp, code, msg, headers, newurl)
    opener = urllib.request.build_opener(PublicOnlyRedirectHandler())
    try:
        with opener.open(req, timeout=10) as resp:
            headers = {k.lower(): v for k, v in resp.getheaders()}
            status = resp.status
            final_url = resp.geturl()
    except urllib.error.HTTPError as e:
        headers = {k.lower(): v for k, v in e.headers.items()}
        status = e.code
        final_url = url
    except Exception as e:
        warn(f"No se pudo conectar: {e}")
        return
    section(f"HTTP SECURITY HEADERS — {final_url} [{status}]")
    report = {"url": final_url, "status": status, "present": {}, "missing": []}
    for h, desc in SECURITY_HEADERS.items():
        if h in headers:
            print(f"{BLUE}[OK]{RESET}      {WHITE}{h}{RESET}: {headers[h]}  {DIM}({desc}){RESET}")
            report["present"][h] = headers[h]
        else:
            print(f"{RED}[FALTA]{RESET}   {WHITE}{h}{RESET}  {DIM}({desc}){RESET}")
            report["missing"].append(h)
    save_report("http_headers", report)


# 07. Nmap — restringido a localhost / red privada propia
def allowed_local_ip(value):
    try:
        addr = ipaddress.ip_address(value)
    except ValueError:
        return False
    return addr.is_loopback or addr.is_private or addr.is_link_local


def nmap_module(target=None):
    if not shutil.which("nmap"):
        warn("Nmap no esta instalado. En Termux: pkg install nmap")
        return
    if not _confirm_authorized("la red local que vas a analizar"):
        return
    target = target or ask("IP local propia (127.0.0.1 o LAN privada): ")
    try:
        resolved = socket.gethostbyname(target)
    except Exception as e:
        warn(f"No se pudo resolver el objetivo: {e}")
        return
    if not allowed_local_ip(resolved):
        warn("Este modulo escanea unicamente localhost o direcciones privadas/locales.")
        return
    field("Objetivo local", resolved)
    print(f"{DEEPRED}Ejecutando analisis TCP (top 100 puertos, deteccion de servicio)...{RESET}")
    cmd = ["nmap", "-sT", "-sV", "--top-ports", "100", "--reason", "-oN", "-", resolved]
    try:
        run = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        output = run.stdout or run.stderr
        print(output[:18000])
        save_report("nmap_local", {"target": resolved, "profile": "TCP top 100 + service detection",
                                     "return_code": run.returncode, "output": output})
    except subprocess.TimeoutExpired:
        warn("Tiempo agotado. Analisis detenido.")


# 08. Info de red local del dispositivo
def local_network_info():
    section("LOCAL NETWORK INFO")
    try:
        host = socket.gethostname()
        addresses = sorted({x[4][0] for x in socket.getaddrinfo(host, None) if ":" not in x[4][0]})
        field("Hostname", host)
        field("Direcciones locales", ", ".join(addresses) or "No disponibles")
    except Exception as e:
        warn(f"Error: {e}")


# 09. Auditoria de contrasenas / hashes (local)
def _password_strength(pwd):
    charset = 0
    if re.search(r"[a-z]", pwd):
        charset += 26
    if re.search(r"[A-Z]", pwd):
        charset += 26
    if re.search(r"[0-9]", pwd):
        charset += 10
    if re.search(r"[^a-zA-Z0-9]", pwd):
        charset += 33
    charset = max(charset, 1)
    entropy = len(pwd) * math.log2(charset)
    scenarios = {
        "offline rapido (10^10 intentos/seg, GPU)": 10 ** 10,
        "offline moderado (10^6 intentos/seg)": 10 ** 6,
        "online con limite (10 intentos/seg)": 10,
    }
    estimates = {}
    for name, speed in scenarios.items():
        log2_seconds = entropy - math.log2(2 * speed)
        estimates[name] = ("> 10^100 segundos" if log2_seconds > 332.2
                           else ("menos de 1 segundo" if log2_seconds < 0
                                 else _human_time(2 ** log2_seconds)))
    return entropy, estimates


def _human_time(seconds):
    if seconds < 1:
        return "menos de 1 segundo"
    units = [("siglos", 3153600000), ("anios", 31536000), ("dias", 86400), ("horas", 3600), ("min", 60), ("seg", 1)]
    for name, size in units:
        if seconds >= size:
            return f"~{seconds / size:,.1f} {name}"
    return f"{seconds:.1f} seg"


def password_strength_module():
    pwd = ask("Contrasena a evaluar (no se guarda en texto plano): ")
    if not pwd:
        warn("Vacio.")
        return
    entropy, estimates = _password_strength(pwd)
    section("FORTALEZA DE CONTRASENA")
    field("Longitud", len(pwd))
    field("Entropia estimada", f"{entropy:.1f} bits")
    for scenario, t in estimates.items():
        field(f"Tiempo estimado ({scenario})", t)
    save_report("password_strength", {"length": len(pwd), "entropy_bits": round(entropy, 2), "estimates": estimates})


HASH_LENGTHS = {32: "md5", 40: "sha1", 56: "sha224", 64: "sha256", 96: "sha384", 128: "sha512"}


def hash_audit_module():
    print(f"{DIM}Compara un hash que ya posees (por ejemplo, exportado de tus propios sistemas)\n"
          f"contra una wordlist propia. No se conecta a cuentas ni servicios en linea.{RESET}")
    target_hash = ask("Hash objetivo (hex): ").strip().lower()
    if not re.fullmatch(r"[0-9a-f]+", target_hash):
        warn("El hash debe estar en hexadecimal.")
        return
    algo = HASH_LENGTHS.get(len(target_hash))
    if not algo:
        warn(f"No se reconoce el algoritmo por longitud ({len(target_hash)} caracteres).")
        algo = ask("Indica el algoritmo manualmente (md5/sha1/sha224/sha256/sha384/sha512): ").strip().lower()
    if algo not in hashlib.algorithms_available:
        warn("Algoritmo no soportado.")
        return
    wordlist_path = ask("Ruta a tu wordlist (.txt, una palabra por linea): ").strip()
    if not os.path.isfile(wordlist_path):
        warn("Archivo no encontrado.")
        return
    section(f"AUDITORIA DE HASH ({algo.upper()})")
    start = time.time()
    tried = 0
    found = None
    max_lines = 3_000_000
    max_seconds = 120
    with open(wordlist_path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            if tried >= max_lines or (time.time() - start) > max_seconds:
                warn("Limite de tiempo/lineas alcanzado antes de terminar la wordlist.")
                break
            candidate = line.rstrip("\n\r")
            tried += 1
            if hashlib.new(algo, candidate.encode("utf-8", "ignore")).hexdigest() == target_hash:
                found = candidate
                break
    elapsed = time.time() - start
    if found is not None:
        print(f"{BOLD}{BLUE}Coincidencia encontrada{RESET} tras {tried} intentos en {elapsed:.2f}s")
        field("Valor", found)
    else:
        warn(f"Sin coincidencia tras {tried} intentos ({elapsed:.2f}s).")
    save_report("hash_audit", {"algorithm": algo, "tried": tried, "elapsed_seconds": round(elapsed, 2),
                                 "found": bool(found)})


def password_audit_module():
    print(menu_row(1, "Estimar fortaleza de una contrasena"))
    print(menu_row(2, "Auditar un hash contra tu wordlist (cracker local)"))
    choice = ask("Opcion: ")
    if choice == "1":
        password_strength_module()
    elif choice == "2":
        hash_audit_module()
    else:
        warn("Opcion no valida.")


# 10. Recon combinado (combo) sobre un dominio
def combo_recon_module(domain=None):
    if not _confirm_authorized("el dominio propio/autorizado del análisis combinado"):
        return
    raw = domain or ask("Dominio propio/autorizado para recon combinado (sin https://): ")
    domain = valid_domain(raw)
    if not domain:
        warn("Formato de dominio no reconocido.")
        return
    combined = {"domain": domain, "generated_utc": datetime.now(timezone.utc).isoformat()}

    section("1/4 DNS + TLS")
    combined["dns_tls"] = domain_module(domain) or {}

    section("2/4 WHOIS")
    combined["whois"] = whois_lookup(domain)[:4000]
    print(f"{DIM}(resumen en el informe combinado){RESET}")

    section("3/4 SUBDOMINIOS (crt.sh)")
    try:
        names = _crtsh_subdomains(domain)
    except Exception as e:
        names = []
        warn(f"crt.sh no disponible: {e}")
    combined["subdomains"] = names
    print(f"{BLUE}{len(names)}{RESET} subdominios unicos encontrados.")

    section("4/4 CABECERAS HTTP")
    try:
        req = urllib.request.Request(f"https://{domain}", headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=10) as resp:
            headers = {k.lower(): v for k, v in resp.getheaders()}
    except Exception as e:
        headers = {}
        warn(f"No se pudo conectar por HTTPS: {e}")
    present = [h for h in SECURITY_HEADERS if h in headers]
    missing = [h for h in SECURITY_HEADERS if h not in headers]
    combined["headers_present"] = present
    combined["headers_missing"] = missing
    print(f"{BLUE}{len(present)}{RESET} presentes / {RED}{len(missing)}{RESET} ausentes")

    save_report("full_recon", combined)


# 11. Enumeracion de username en redes sociales
# site -> (patron de URL, marcador de texto que delata un "no existe" aun
# con HTTP 200; algunos sitios devuelven 200 para perfiles inexistentes).
BROWSER_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36")

USERNAME_SITES = {
    # Dev / tech
    "GitHub":       ("https://github.com/{}", None),
    "GitLab":       ("https://gitlab.com/{}", None),
    "Bitbucket":    ("https://bitbucket.org/{}/", None),
    "PyPI":         ("https://pypi.org/user/{}/", None),
    "npm":          ("https://www.npmjs.com/~{}", "Not Found"),
    "Dev.to":       ("https://dev.to/{}", None),
    "Keybase":      ("https://keybase.io/{}", None),
    "CodePen":      ("https://codepen.io/{}", None),
    "Replit":       ("https://replit.com/@{}", None),
    "Hacker News":  ("https://news.ycombinator.com/user?id={}", "No such user"),
    "Docker Hub":   ("https://hub.docker.com/u/{}", None),

    # Redes sociales
    "Twitter / X":        ("https://x.com/{}", None),
    "Instagram":          ("https://www.instagram.com/{}/", "Sorry, this page"),
    "TikTok":             ("https://www.tiktok.com/@{}", "Couldn't find this account"),
    "Reddit":             ("https://www.reddit.com/user/{}/about.json", None),
    "Telegram":           ("https://t.me/{}", "If you have Telegram"),
    "Pinterest":          ("https://www.pinterest.com/{}/", None),
    "Tumblr":             ("https://{}.tumblr.com/", "there's nothing here"),
    "VK":                 ("https://vk.com/{}", None),
    "Mastodon (.social)": ("https://mastodon.social/@{}", None),

    # Creadores / blogs
    "Medium":    ("https://medium.com/@{}", None),
    "Substack":  ("https://{}.substack.com/", None),
    "Patreon":   ("https://www.patreon.com/{}", None),
    "Ko-fi":     ("https://ko-fi.com/{}", None),
    "Linktree":  ("https://linktr.ee/{}", None),

    # Gaming / streaming
    "Twitch":     ("https://www.twitch.tv/{}", None),
    "Steam":      ("https://steamcommunity.com/id/{}", "The specified profile could not be found"),
    "Chess.com":  ("https://www.chess.com/member/{}", None),

    # Musica
    "SoundCloud": ("https://soundcloud.com/{}", None),
    "Last.fm":    ("https://www.last.fm/user/{}", None),
    "Spotify":    ("https://open.spotify.com/user/{}", None),

    # Foto / portafolio
    "Flickr":   ("https://www.flickr.com/people/{}/", None),
    "Behance":  ("https://www.behance.net/{}", None),
    "Dribbble": ("https://dribbble.com/{}", None),
    "500px":    ("https://500px.com/p/{}", None),

    # Otros
    "Goodreads":           ("https://www.goodreads.com/{}", None),
    "Letterboxd":          ("https://letterboxd.com/{}/", None),
    "AngelList/Wellfound": ("https://wellfound.com/u/{}", None),
}


# Ampliacion: mas plataformas (patron de URL, marcador o None)
USERNAME_SITES.update({
    # Dev / tech
    "Gist":            ("https://gist.github.com/{}", None),
    "Codeberg":        ("https://codeberg.org/{}", None),
    "Gitea":           ("https://gitea.com/{}", None),
    "SourceForge":     ("https://sourceforge.net/u/{}/", None),
    "Launchpad":       ("https://launchpad.net/~{}", None),
    "HackerOne":       ("https://hackerone.com/{}", None),
    "Bugcrowd":        ("https://bugcrowd.com/{}", None),
    "TryHackMe":       ("https://tryhackme.com/p/{}", None),
    "LeetCode":        ("https://leetcode.com/{}/", None),
    "HackerRank":      ("https://www.hackerrank.com/{}", None),
    "Codeforces":      ("https://codeforces.com/profile/{}", None),
    "CodeChef":        ("https://www.codechef.com/users/{}", None),
    "Kaggle":          ("https://www.kaggle.com/{}", None),
    "Hugging Face":    ("https://huggingface.co/{}", None),
    "RubyGems":        ("https://rubygems.org/profiles/{}", None),
    "Packagist":       ("https://packagist.org/users/{}/", None),
    "NuGet":           ("https://www.nuget.org/profiles/{}", None),
    "Glitch":          ("https://glitch.com/@{}", None),
    "JSFiddle":        ("https://jsfiddle.net/user/{}/", None),
    "Scratch":         ("https://scratch.mit.edu/users/{}/", None),
    "Instructables":   ("https://www.instructables.com/member/{}/", None),
    "Hackaday":        ("https://hackaday.io/{}", None),
    "Hackster":        ("https://www.hackster.io/{}", None),
    "Exercism":        ("https://exercism.org/profiles/{}", None),
    "Observable":      ("https://observablehq.com/@{}", None),
    "Hashnode":        ("https://hashnode.com/@{}", None),
    "Codecademy":      ("https://www.codecademy.com/profiles/{}", None),
    "WordPress.org":   ("https://profiles.wordpress.org/{}/", None),
    "Pastebin":        ("https://pastebin.com/u/{}", None),
    "Thingiverse":     ("https://www.thingiverse.com/{}", None),
    "Sketchfab":       ("https://sketchfab.com/{}", None),
    "Product Hunt":    ("https://www.producthunt.com/@{}", None),
    "Trello":          ("https://trello.com/{}", None),
    "Gravatar":        ("https://gravatar.com/{}", None),
    "About.me":        ("https://about.me/{}", None),
    "Disqus":          ("https://disqus.com/by/{}/", None),
    "Archive.org":     ("https://archive.org/details/@{}", None),
    "Wikipedia":       ("https://en.wikipedia.org/wiki/User:{}", None),

    # Redes sociales / comunidades
    "Facebook":        ("https://www.facebook.com/{}", None),
    "LinkedIn":        ("https://www.linkedin.com/in/{}", None),
    "Snapchat":        ("https://www.snapchat.com/add/{}", None),
    "Threads":         ("https://www.threads.net/@{}", None),
    "Bluesky":         ("https://bsky.app/profile/{}.bsky.social", None),
    "Quora":           ("https://www.quora.com/profile/{}", None),
    "Flipboard":       ("https://flipboard.com/@{}", None),
    "Gab":             ("https://gab.com/{}", None),
    "Minds":           ("https://www.minds.com/{}/", None),
    "OK.ru":           ("https://ok.ru/{}", None),
    "9GAG":            ("https://9gag.com/u/{}", None),
    "Imgur":           ("https://imgur.com/user/{}", None),
    "Mastodon.online": ("https://mastodon.online/@{}", None),
    "Mstdn.social":    ("https://mstdn.social/@{}", None),
    "Fosstodon":       ("https://fosstodon.org/@{}", None),
    "Infosec.exchange": ("https://infosec.exchange/@{}", None),
    "Hachyderm":       ("https://hachyderm.io/@{}", None),
    "Lemmy.world":     ("https://lemmy.world/u/{}", None),
    "Tinder":          ("https://tinder.com/@{}", None),
    "Fandom":          ("https://www.fandom.com/u/{}", None),
    "Disqus (perfil)": ("https://disqus.com/by/{}/about/", None),

    # Video / streaming
    "YouTube":         ("https://www.youtube.com/@{}", None),
    "Vimeo":           ("https://vimeo.com/{}", None),
    "Dailymotion":     ("https://www.dailymotion.com/{}", None),
    "Rumble":          ("https://rumble.com/user/{}", None),
    "Odysee":          ("https://odysee.com/@{}", None),
    "Kick":            ("https://kick.com/{}", None),
    "Giphy":           ("https://giphy.com/{}", None),

    # Blogs / escritura
    "Blogger":         ("https://{}.blogspot.com/", None),
    "WordPress.com":   ("https://{}.wordpress.com/", None),
    "LiveJournal":     ("https://{}.livejournal.com/", None),
    "Weebly":          ("https://{}.weebly.com/", None),
    "Carrd":           ("https://{}.carrd.co/", None),
    "Wattpad":         ("https://www.wattpad.com/user/{}", None),
    "AO3":             ("https://archiveofourown.org/users/{}", None),
    "Slideshare":      ("https://www.slideshare.net/{}", None),
    "Scribd":          ("https://www.scribd.com/{}", None),
    "Gumroad":         ("https://{}.gumroad.com/", None),

    # Links / monetizacion
    "Bio.link":        ("https://bio.link/{}", None),
    "Beacons":         ("https://beacons.ai/{}", None),
    "Solo.to":         ("https://solo.to/{}", None),
    "Lnk.bio":         ("https://lnk.bio/{}", None),
    "Taplink":         ("https://taplink.cc/{}", None),
    "Buy Me a Coffee": ("https://www.buymeacoffee.com/{}", None),
    "Open Collective": ("https://opencollective.com/{}", None),
    "PayPal.me":       ("https://www.paypal.me/{}", None),
    "Cash App":        ("https://cash.app/${}", None),

    # Marketplaces / freelance
    "Etsy":            ("https://www.etsy.com/shop/{}", None),
    "eBay":            ("https://www.ebay.com/usr/{}", None),
    "Fiverr":          ("https://www.fiverr.com/{}", None),
    "Freelancer":      ("https://www.freelancer.com/u/{}", None),
    "Redbubble":       ("https://www.redbubble.com/people/{}", None),

    # Gaming
    "Itch.io":         ("https://{}.itch.io/", None),
    "Game Jolt":       ("https://gamejolt.com/@{}", None),
    "Newgrounds":      ("https://{}.newgrounds.com/", None),
    "Lichess":         ("https://lichess.org/@/{}", None),
    "Speedrun.com":    ("https://www.speedrun.com/users/{}", None),
    "osu!":            ("https://osu.ppy.sh/users/{}", None),
    "Kongregate":      ("https://www.kongregate.com/accounts/{}", None),

    # Musica
    "Bandcamp":        ("https://bandcamp.com/{}", None),
    "Mixcloud":        ("https://www.mixcloud.com/{}/", None),
    "ReverbNation":    ("https://www.reverbnation.com/{}", None),
    "Genius":          ("https://genius.com/{}", None),
    "Audiomack":       ("https://audiomack.com/{}", None),
    "Smule":           ("https://www.smule.com/{}", None),
    "Discogs":         ("https://www.discogs.com/user/{}", None),
    "RateYourMusic":   ("https://rateyourmusic.com/~{}", None),

    # Arte / foto
    "DeviantArt":      ("https://www.deviantart.com/{}", None),
    "ArtStation":      ("https://www.artstation.com/{}", None),
    "VSCO":            ("https://vsco.co/{}", None),
    "Unsplash":        ("https://unsplash.com/@{}", None),
    "Pexels":          ("https://www.pexels.com/@{}", None),
    "Pixabay":         ("https://pixabay.com/users/{}/", None),

    # Anime / cine / otros
    "MyAnimeList":     ("https://myanimelist.net/profile/{}", None),
    "AniList":         ("https://anilist.co/user/{}", None),
    "Trakt":           ("https://trakt.tv/users/{}", None),
    "Duolingo":        ("https://www.duolingo.com/profile/{}", None),
    "Untappd":         ("https://untappd.com/user/{}", None),
})


USERNAME_SITE_FILTERS = {
    "professional": {
        "GitHub", "GitLab", "Bitbucket", "PyPI", "npm", "Dev.to", "Keybase", "CodePen", "Replit",
        "Hacker News", "Docker Hub", "Gist", "Codeberg", "Gitea", "SourceForge", "Launchpad",
        "HackerOne", "Bugcrowd", "TryHackMe", "LeetCode", "HackerRank", "Codeforces", "CodeChef",
        "Kaggle", "Hugging Face", "RubyGems", "Packagist", "NuGet", "Glitch", "JSFiddle", "Scratch",
        "Instructables", "Hackaday", "Hackster", "Exercism", "Observable", "Hashnode", "Codecademy",
        "WordPress.org", "Product Hunt", "LinkedIn", "AngelList/Wellfound", "Fiverr", "Freelancer",
    },
    "social": {
        "Twitter / X", "Instagram", "TikTok", "Reddit", "Telegram", "Pinterest", "Tumblr", "VK",
        "Mastodon (.social)", "Facebook", "Snapchat", "Threads", "Bluesky", "Quora", "Flipboard", "Gab",
        "Minds", "OK.ru", "9GAG", "Imgur", "Mastodon.online", "Mstdn.social", "Fosstodon",
        "Infosec.exchange", "Hachyderm", "Lemmy.world",
    },
    "gaming": {
        "Twitch", "Steam", "Chess.com", "Lichess", "Speedrun.com", "osu!", "Kongregate",
        "Itch.io", "Game Jolt", "Newgrounds",
    },
}


def _check_username(site, pattern, marker, username, timeout=15, _retry=True):
    url = pattern.format(username)
    req = urllib.request.Request(url, headers={
        "User-Agent": BROWSER_UA,
        "Accept-Language": "en-US,en;q=0.9",
        "Accept": "text/html,application/json,*/*",
    })
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            status = resp.status
            if marker:
                body = resp.read(200_000).decode("utf-8", "replace")
                exists = status == 200 and marker.lower() not in body.lower()
            else:
                exists = status == 200
            return site, url, status, exists
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return site, url, e.code, False
        if e.code == 429 and _retry:
            time.sleep(2.5)
            return _check_username(site, pattern, marker, username, timeout, _retry=False)
        # 401/403/429/5xx = la plataforma bloqueo o limito la consulta;
        # eso NO es prueba de que el perfil no exista, asi que queda "unknown".
        return site, url, e.code, None
    except Exception:
        return site, url, None, None


def username_module(username=None, site_group=None):
    if not _confirm_authorized("el alias propio o autorizado"):
        return
    username = (username or ask("Username propio/autorizado (sin @): ")).strip()
    if not username or re.search(r"[\\/\s]", username):
        warn("Username no valido.")
        return
    if site_group is not None and site_group not in USERNAME_SITE_FILTERS:
        warn("Grupo de plataformas no reconocido.")
        return
    sites = USERNAME_SITES if site_group is None else {
        name: details for name, details in USERNAME_SITES.items() if name in USERNAME_SITE_FILTERS[site_group]
    }
    section(f"USERNAME ENUMERATION — @{username}")
    field("Grupo", site_group or "todas las plataformas compatibles")
    sherlock = shutil.which("sherlock") if site_group is None else None
    if sherlock:
        print(f"{DIM}Sherlock detectado: se ejecutará en esta terminal (sin navegador).{RESET}")
        os.makedirs("reports", exist_ok=True)
        output_path = os.path.join("reports", f"sherlock_{re.sub(r'[^a-zA-Z0-9_-]', '_', username)}.txt")
        try:
            result = subprocess.run(
                [sherlock, "--print-found", "--no-color", "--timeout", "15", "--output", output_path, username],
                timeout=600, check=False
            )
            if result.returncode == 0:
                ok(f"Sherlock terminó. Informe local: {output_path}")
            else:
                warn(f"Sherlock terminó con código {result.returncode}; revisa su salida en pantalla.")
            return
        except subprocess.TimeoutExpired:
            warn("Sherlock superó el límite de 10 minutos; se detuvo el proceso.")
            return
        except OSError as exc:
            warn(f"No se pudo iniciar Sherlock: {exc}")
            return
    print(f"{DIM}Usando comprobación HTTP integrada ({len(sites)} plataformas del grupo seleccionado).{RESET}")
    print(f"{DIM}Instalación opcional en Termux: python -m pip install sherlock-project{RESET}\n")
    found, not_found, unknown = [], [], []
    with concurrent.futures.ThreadPoolExecutor(max_workers=25) as ex:
        futures = [ex.submit(_check_username, site, pattern, marker, username)
                   for site, (pattern, marker) in sites.items()]
        done = 0
        for fut in concurrent.futures.as_completed(futures):
            done += 1
            print(f"{DIM}  [{done}/{len(futures)}]{RESET}", end="\r", flush=True)
            site, url, status, exists = fut.result()
            if exists is True:
                print(f"{BLUE}[+]{RESET} {WHITE}{site:20}{RESET} {url}")
                found.append({"site": site, "url": url})
            elif exists is False:
                not_found.append({"site": site, "url": url, "status": status})
            else:
                unknown.append({"site": site, "url": url, "status": status})
    print(f"\n{BOLD}{BLUE}{len(found)}{RESET} posible(s) coincidencia(s) de {len(sites)} plataformas "
          f"({len(not_found)} descartadas, {len(unknown)} bloqueadas/sin respuesta).")
    if unknown:
        sample = ", ".join(u["site"] for u in unknown[:6])
        print(f"{DIM}Bloquearon o no respondieron (no es prueba de ausencia): {sample}"
              f"{'...' if len(unknown) > 6 else ''}{RESET}")
    print(f"{DIM}Nota: un '200 OK' no siempre confirma el perfil; revisa manualmente los casos dudosos.{RESET}")
    save_report("username_enum", {"username": username, "site_group": site_group, "found": found,
                                    "not_found": not_found, "unknown": unknown})


# 12. Email intelligence (formato, dominio desechable, DNS, Gravatar)
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")

DISPOSABLE_DOMAINS = {
    "mailinator.com", "10minutemail.com", "guerrillamail.com", "tempmail.com",
    "yopmail.com", "trashmail.com", "getnada.com", "dispostable.com",
    "maildrop.cc", "throwawaymail.com", "temp-mail.org", "fakeinbox.com",
    "sharklasers.com", "discard.email",
}


def _mx_records(domain, timeout=5):
    try:
        import dns.resolver  # dependencia opcional (pip install dnspython)
    except ImportError:
        return None
    try:
        answers = dns.resolver.resolve(domain, "MX", lifetime=timeout)
        return sorted((r.preference, str(r.exchange).rstrip(".")) for r in answers)
    except Exception:
        return []


def _gravatar_url(email):
    h = hashlib.md5(email.strip().lower().encode("utf-8")).hexdigest()
    return f"https://www.gravatar.com/avatar/{h}?d=404"


def _has_gravatar(email, timeout=8):
    req = urllib.request.Request(_gravatar_url(email), headers={"User-Agent": UA}, method="HEAD")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status == 200
    except urllib.error.HTTPError as e:
        return e.code == 200
    except Exception:
        return None


def email_module(email=None):
    if not _confirm_authorized("el correo electrónico"):
        return
    email = (email or ask("Correo propio/autorizado: ")).strip()
    if not EMAIL_RE.fullmatch(email):
        warn("Formato de email no valido.")
        return
    domain = email.rsplit("@", 1)[1].lower()
    section("EMAIL INTELLIGENCE")
    field("Email", email)
    field("Formato", "valido")
    disposable = domain in DISPOSABLE_DOMAINS
    field("Dominio desechable conocido", "si" if disposable else "no")

    try:
        socket.getaddrinfo(domain, None)
        resolves = True
    except Exception:
        resolves = False
    field("El dominio resuelve en DNS", "si" if resolves else "no")

    mx = _mx_records(domain)
    if mx is None:
        field("Registros MX", "no disponible (instala: pip install dnspython)")
    elif mx:
        field("Registros MX", ", ".join(f"{p} {h}" for p, h in mx))
    else:
        field("Registros MX", "ninguno encontrado")

    gravatar = _has_gravatar(email)
    if gravatar is True:
        field("Gravatar", f"perfil publico encontrado -> {_gravatar_url(email).split('?')[0]}")
    elif gravatar is False:
        field("Gravatar", "sin perfil publico")
    else:
        field("Gravatar", "no se pudo verificar")

    save_report("email_intel", {
        "email_sha256": hashlib.sha256(email.strip().lower().encode("utf-8")).hexdigest(),
        "domain": domain, "disposable": disposable,
        "dns_resolves": resolves, "mx_records": mx, "gravatar": gravatar,
    })


# 13. Metadatos EXIF/GPS de imagenes (sobre una foto que ya tienes)
def _convert_to_degrees(value):
    d, m, s = value
    return d + (m / 60.0) + (s / 3600.0)


def exif_module(path=None, authorized=False):
    try:
        from PIL import Image
        from PIL.ExifTags import TAGS, GPSTAGS
    except ImportError:
        warn("Instala la dependencia: pip install Pillow")
        return
    if not authorized and not _confirm_authorized("la imagen y sus metadatos"):
        return
    path = (path or ask("Ruta a tu imagen (jpg/png/tiff): ")).strip().strip('"').strip("'")
    if not os.path.isfile(path):
        warn("Archivo no encontrado.")
        return
    try:
        img = Image.open(path)
        exif_raw = img.getexif()
    except Exception as e:
        warn(f"No se pudo leer la imagen: {e}")
        return
    section(f"EXIF / GPS METADATA — {os.path.basename(path)}")
    if not exif_raw:
        print(f"{DIM}La imagen no contiene metadatos EXIF (o fueron eliminados).{RESET}")
        save_report("exif_metadata", {"file": path, "has_exif": False})
        return
    tags, gps_info = {}, {}
    for tag_id, value in exif_raw.items():
        tag = TAGS.get(tag_id, tag_id)
        if tag == "GPSInfo":
            try:
                gps_ifd = exif_raw.get_ifd(tag_id)
            except Exception:
                gps_ifd = value if isinstance(value, dict) else {}
            for gps_id, gps_val in gps_ifd.items():
                gps_info[GPSTAGS.get(gps_id, gps_id)] = gps_val
        else:
            tags[tag] = value
    for k in ("Make", "Model", "DateTime", "Software", "ImageDescription"):
        if k in tags:
            field(k, tags[k])
    lat = lon = None
    if gps_info:
        try:
            lat = _convert_to_degrees(gps_info["GPSLatitude"])
            if gps_info.get("GPSLatitudeRef") == "S":
                lat = -lat
            lon = _convert_to_degrees(gps_info["GPSLongitude"])
            if gps_info.get("GPSLongitudeRef") == "W":
                lon = -lon
        except (KeyError, TypeError, ZeroDivisionError):
            lat = lon = None
    if lat is not None and lon is not None:
        field("GPS", f"{lat:.6f}, {lon:.6f}")
    else:
        print(f"{DIM}No se encontraron coordenadas GPS en los metadatos.{RESET}")
    save_report("exif_metadata", {
        "file_name": os.path.basename(path), "has_exif": True,
        "tags": {str(k): str(v) for k, v in tags.items()},
        "gps_present": lat is not None,
    })


# 14. VIN lookup (NHTSA vPIC, base publica de vehiculos)
def vin_module(vin=None):
    if not _confirm_authorized("el VIN de tu vehículo o un vehículo autorizado"):
        return
    vin = (vin or ask("VIN de tu vehículo/autorizado (17 caracteres): ")).strip().upper()
    if not re.fullmatch(r"[A-HJ-NPR-Z0-9]{17}", vin):
        warn("VIN no valido (17 caracteres alfanumericos, sin I/O/Q).")
        return
    url = f"https://vpic.nhtsa.dot.gov/api/vehicles/decodevin/{urllib.parse.quote(vin)}?format=json"
    try:
        data = request_json(url, timeout=12)
    except Exception as e:
        warn(f"No se pudo consultar la base de datos NHTSA: {e}")
        return
    results = {r["Variable"]: r["Value"] for r in data.get("Results", []) if r.get("Value")}
    section(f"VIN LOOKUP (NHTSA) — {vin}")
    for k in ("Make", "Model", "Model Year", "Vehicle Type", "Plant Country",
              "Manufacturer Name", "Body Class", "Engine Number of Cylinders", "Fuel Type - Primary"):
        if k in results:
            field(k, results[k])
    save_report("vin_lookup", {"vin": vin, "results": results})


# 15. CVE lookup (NVD) — solo informacion de vulnerabilidades, sin exploits
def cve_module(query=None):
    query = (query or ask("CVE ID (ej. CVE-2021-44228) o palabra clave: ")).strip()
    if not query:
        warn("Consulta vacia.")
        return
    params = {"cveId": query.upper()} if re.fullmatch(r"(?i)CVE-\d{4}-\d{4,}", query) else {"keywordSearch": query}
    url = "https://services.nvd.nist.gov/rest/json/cves/2.0?" + urllib.parse.urlencode(params)
    try:
        data = request_json(url, timeout=15)
    except Exception as e:
        warn(f"No se pudo consultar la NVD: {e}")
        return
    vulns = data.get("vulnerabilities", [])
    if not vulns:
        warn("Sin resultados.")
        return
    section(f"CVE LOOKUP (NVD) — '{query}' ({len(vulns)} resultado(s), mostrando hasta 5)")
    print(f"{DIM}Solo informacion publica (descripcion/severidad); no se generan exploits.{RESET}")
    report_items = []
    for item in vulns[:5]:
        cve = item.get("cve", {})
        cve_id = cve.get("id", "?")
        descs = cve.get("descriptions", [])
        desc_en = next((d["value"] for d in descs if d.get("lang") == "en"), descs[0]["value"] if descs else "Sin descripcion.")
        metrics = cve.get("metrics", {})
        severity, score = "N/D", "N/D"
        for key in ("cvssMetricV31", "cvssMetricV30", "cvssMetricV2"):
            if metrics.get(key):
                cvss = metrics[key][0].get("cvssData", {})
                severity = metrics[key][0].get("baseSeverity", cvss.get("baseSeverity", "N/D"))
                score = cvss.get("baseScore", "N/D")
                break
        published = cve.get("published", "N/D")
        print(f"\n{BOLD}{RED}{cve_id}{RESET}  {DIM}(publicado {str(published)[:10]}){RESET}")
        field("Severidad / Score", f"{severity} / {score}")
        print(f"{WHITE}{desc_en[:400]}{RESET}")
        print(f"{DIM}https://nvd.nist.gov/vuln/detail/{cve_id}{RESET}")
        report_items.append({"id": cve_id, "severity": severity, "score": score,
                              "description": desc_en, "published": published})
    save_report("cve_lookup", {"query": query, "results": report_items})


# 16. SMTP banner check — solo lectura de banner y soporte STARTTLS
def smtp_module(host=None):
    print(f"{DIM}Este modulo solo lee el banner del servidor y revisa si ofrece STARTTLS;\n"
          f"no envia correos ni intenta relay. Usalo contra servidores propios o autorizados.{RESET}")
    if not _confirm_authorized("el servidor SMTP propio/autorizado"):
        return
    host = (host or ask("Servidor SMTP propio/autorizado (ej. mail.midominio.com): ")).strip()
    if not host:
        warn("Host vacio.")
        return
    port = 25
    try:
        with socket.create_connection((host, port), timeout=10) as sock:
            sock.settimeout(10)
            banner_raw = sock.recv(1024).decode("utf-8", "replace").strip()
            sock.sendall(b"EHLO fsociety.local\r\n")
            ehlo_resp = sock.recv(4096).decode("utf-8", "replace")
            sock.sendall(b"QUIT\r\n")
    except Exception as e:
        warn(f"No se pudo conectar al puerto {port}: {e}")
        return
    starttls = "STARTTLS" in ehlo_resp.upper()
    section(f"SMTP BANNER — {host}:{port}")
    field("Banner", banner_raw)
    field("STARTTLS soportado", "si" if starttls else "no")
    print(f"{DIM}Extensiones EHLO:{RESET}")
    for line in ehlo_resp.strip().splitlines():
        print(f"  {WHITE}{line.strip()}{RESET}")
    save_report("smtp_banner", {"host": host, "port": port, "banner": banner_raw,
                                  "starttls": starttls, "ehlo": ehlo_resp})


# 17. OSINT FRAMEWORK — selector interno de módulos por categoría.
# Cada categoría se despacha a una acción ejecutada desde la terminal.
OSINT_DIRECTORY = [
    ('👤', 'Username Investigation', []),
    ('🔎', 'People Search Engines', []),
    ('📂', 'Public Records', []),
    ('🏢', 'Business Records', []),
    ('💛', 'Dating (verificacion de perfiles / anti-catfishing)', []),
    ('👨\u200d👩\u200d👧', 'Genealogy & Family Links', []),
    ('🎓', 'Professional & Employment', []),
    ('🪪', 'Identity Verification', []),
    ('📧', 'Email Address', []),
    ('📞', 'Telephone Numbers', []),
    ('💬', 'Instant Messaging', []),
    ('📇', 'Contact Enrichment', []),
    ('🌐', 'Domain Name', []),
    ('📍', 'IP & MAC Address', []),
    ('☁️', 'Cloud & Hosting', []),
    ('🛰️', 'Network & Wi-Fi', []),
    ('🔌', 'IoT & Device Fingerprinting', []),
    ('🧭', 'Certificate & DNS Intelligence', []),
    ('🖼️', 'Images / Videos / Docs', []),
    ('📋', 'Metadata', []),
    ('🎥', 'Deepfake & Synthetic Media', []),
    ('🗣️', 'Audio & Voice Analysis', []),
    ('🧾', 'OCR & Document Mining', []),
    ('👥', 'Social Networks', []),
    ('💬', 'Forums & Communities', []),
    ('🎮', 'Gaming & Metaverse', []),
    ('📰', 'News & Media Monitoring', []),
    ('🌐', 'Language & Translation', []),
    ('💰', 'Digital Currency', []),
    ('💳', 'Financial & Fraud Intelligence', []),
    ('🛒', 'Marketplace & E-commerce', []),
    ('🔍', 'Threat Intelligence', []),
    ('📡', 'Malicious File Analysis', []),
    ('⚡', 'Exploits & Advisories', []),
    ('🕶️', 'Dark Web (solo investigacion pasiva)', []),
    ('💣', 'Terrorism & Extremism (investigacion academica)', []),
    ('🚨', 'Incident Response OSINT', []),
    ('🔒', 'OpSec (Operational Security)', []),
    ('📱', 'Mobile Emulation', []),
    ('🎓', 'Training & Documentation', []),
]



def _osint_resolve(choice):
    """Resuelve una categoría del directorio (1-40), sin abrir páginas externas."""
    choice = choice.strip().lower()
    if choice.isdigit():
        n = int(choice)
        return [n - 1] if 1 <= n <= len(OSINT_DIRECTORY) else []
    return [i for i, (_, name, _) in enumerate(OSINT_DIRECTORY) if choice and choice in name.lower()]


def _osint_show(idx):
    """Muestra la categoría y su acción interna; nunca lanza un navegador."""
    icon, name, _resources = OSINT_DIRECTORY[idx]
    section(f"{icon}  {name.upper()}")
    print(f"{WHITE}{name}{RESET}")
    print(f"{DIM}La consulta y sus resultados se gestionan desde esta terminal.{RESET}")
    return 19 + idx


def osint_directory_module(query=None):
    print(f"{DIM}Framework interno: elige una categoría para ejecutar su módulo en Termux.\n"
          f"No se abrirá el navegador ni se lanzarán páginas externas.{RESET}")
    if query is not None and query != "*":
        matches = _osint_resolve(query)
        if not matches:
            warn("Sin categorías que coincidan.")
            return
        if len(matches) > 1:
            warn("La búsqueda coincide con varias categorías; usa su número exacto.")
            for i in matches:
                print(menu_row(i + 1, OSINT_DIRECTORY[i][1]))
            return
        functional_osint_module(_osint_show(matches[0]))
        return

    while True:
        section("OSINT FRAMEWORK — MÓDULOS INTERNOS")
        for i, (icon, name, _resources) in enumerate(OSINT_DIRECTORY, 1):
            print(menu_row(i, f"{icon} {name}"))
        choice = ask("Categoría (1-40, ENTER/0 = volver): ")
        if choice in ("", "0", "00"):
            return
        matches = _osint_resolve(choice)
        if len(matches) != 1:
            warn("Categoría no válida o ambigua.")
            continue
        functional_osint_module(_osint_show(matches[0]))
        pause()



# 19-58. Módulos OSINT ampliados ejecutados desde el propio menú.
# Las búsquedas temáticas muestran resultados en Termux; otras categorías
# usan APIs públicas, utilidades locales o guías seguras según corresponda.
OSINT_FUNCTIONAL_CATEGORIES = [
    (19, 'Username Investigation', 'username/profile/public'),
    (20, 'People Search Engines', 'public people search'),
    (21, 'Public Records', 'public records'),
    (22, 'Business Records', 'business registry'),
    (23, 'Dating', 'public dating profile'),
    (24, 'Genealogy & Family Links', 'genealogy family tree'),
    (25, 'Professional & Employment', 'professional employment public profile'),
    (26, 'Identity Verification', 'public identity verification'),
    (27, 'Email Address', 'email address public footprint'),
    (28, 'Telephone Numbers', 'phone number public listing'),
    (29, 'Instant Messaging', 'public messaging username'),
    (30, 'Contact Enrichment', 'public contact information'),
    (31, 'Domain Name', 'domain WHOIS DNS'),
    (32, 'IP & MAC Address', 'IP address public reputation MAC vendor'),
    (33, 'Cloud & Hosting', 'cloud hosting ASN'),
    (34, 'Network & Wi-Fi', 'Wi-Fi network security public documentation'),
    (35, 'IoT & Device Fingerprinting', 'IoT device fingerprinting security'),
    (36, 'Certificate & DNS Intelligence', 'certificate transparency DNS records'),
    (37, 'Images / Videos / Docs', 'image video document reverse search public'),
    (38, 'Metadata', 'file metadata EXIF'),
    (39, 'Deepfake & Synthetic Media', 'deepfake detection synthetic media'),
    (40, 'Audio & Voice Analysis', 'audio analysis voice authenticity'),
    (41, 'OCR & Document Mining', 'OCR document text extraction'),
    (42, 'Social Networks', 'social media public profile'),
    (43, 'Forums & Communities', 'forums communities username'),
    (44, 'Gaming & Metaverse', 'gaming metaverse public profile'),
    (45, 'News & Media Monitoring', 'news media search'),
    (46, 'Language & Translation', 'language translation'),
    (47, 'Digital Currency', 'cryptocurrency blockchain address'),
    (48, 'Financial & Fraud Intelligence', 'financial fraud public alerts'),
    (49, 'Marketplace & E-commerce', 'marketplace ecommerce seller'),
    (50, 'Threat Intelligence', 'threat intelligence indicators'),
    (51, 'Malicious File Analysis', 'malware file hash analysis'),
    (52, 'Exploits & Advisories', 'security exploits advisories'),
    (53, 'Dark Web', 'dark web public reports onion leak mentions'),
    (54, 'Terrorism & Extremism', 'terrorism extremism academic public research'),
    (55, 'Incident Response OSINT', 'incident response security logs'),
    (56, 'OpSec (Operational Security)', 'operational security privacy audit'),
    (57, 'Mobile Emulation', 'Android mobile emulator device testing'),
    (58, 'Training & Documentation', 'OSINT training documentation'),
]

# Herramientas sugeridas por categoría. Se muestran como referencias; FSOCIETY no
# instala ni ejecuta software externo automáticamente.
# Las categorías tienen acciones internas; no se mantienen catálogos de enlaces.


EXTERNAL_REPOSITORIES = {
    "manisso": {
        "name": "Manisso / fsociety (legacy)",
        "url": "https://github.com/Manisso/fsociety.git",
        "folder": "Manisso-fsociety",
        "license": "MIT",
        "summary": "Framework antiguo de pentesting; el README indica Python 2.",
        "warning": "Proyecto legado. Contiene módulos de explotación, fuerza bruta y post-explotación. Clonado solo para inspección; no ejecutar instaladores ni módulos sin revisión y autorización.",
    },
    "stia": {
        "name": "STIA Toolkit",
        "url": "https://github.com/Secret-Tunisian-Information-Agency/STIA.git",
        "folder": "STIA",
        "license": "MIT",
        "summary": "Toolkit que agrupa reconocimiento, utilidades criptográficas y módulos de ataques de contraseñas.",
        "warning": "Su README enumera Hydra, John the Ripper y Ncrack, además de un installer.sh. FSOCIETY no ejecutará ese instalador ni esos módulos automáticamente.",
    },
    "team": {
        "name": "fsociety-team / fsociety (Python 3)",
        "url": "https://github.com/fsociety-team/fsociety.git",
        "folder": "fsociety-team-fsociety",
        "license": "MIT",
        "summary": "Framework modular en Python 3, distribuido también como paquete; su CLI documenta opciones de información y sugerencia de herramientas.",
        "warning": "Se descargará el código fuente para inspección. No se instalarán dependencias ni se ejecutará setup.py automáticamente.",
    },
}


def external_repository_module(repo_key):
    """Clona o actualiza una fuente externa, sin ejecutar su código."""
    repo = EXTERNAL_REPOSITORIES.get(repo_key)
    if not repo:
        warn("Repositorio externo no reconocido.")
        return

    section(f"REPOSITORIO EXTERNO — {repo['name'].upper()}")
    field("Repositorio", repo["url"].removesuffix(".git"))
    field("Licencia declarada", repo["license"])
    print(f"{WHITE}{repo['summary']}{RESET}")
    warn(repo["warning"])

    destination = os.path.join("third_party", repo["folder"])
    exists = os.path.isdir(os.path.join(destination, ".git"))
    if exists:
        field("Estado", f"Ya clonado en {destination}")
        action = ask("¿Actualizar con git pull --ff-only? (s/N): ").lower()
        if action not in ("s", "si", "sí", "y", "yes"):
            return
        command = ["git", "-C", destination, "pull", "--ff-only"]
    else:
        if os.path.exists(destination):
            warn(f"La ruta {destination} ya existe y no parece un repositorio git. No se sobrescribe.")
            return
        action = ask("¿Clonar el código fuente para inspeccionarlo? (s/N): ").lower()
        if action not in ("s", "si", "sí", "y", "yes"):
            print(f"{DIM}No se realizó ninguna descarga.{RESET}")
            return
        if not shutil.which("git"):
            warn("Git no está instalado. Instálalo o clona manualmente el repositorio mostrado arriba.")
            return
        os.makedirs("third_party", exist_ok=True)
        command = ["git", "clone", "--depth", "1", repo["url"], destination]

    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=240, check=False)
    except subprocess.TimeoutExpired:
        warn("La operación de Git superó el límite de tiempo.")
        return
    except OSError as exc:
        warn(f"No se pudo iniciar Git: {exc}")
        return

    if result.returncode == 0:
        ok(f"Repositorio disponible en: {destination}")
        print(f"{DIM}FSOCIETY no ha ejecutado scripts, instaladores ni herramientas del repositorio.{RESET}")
    else:
        warn("Git no pudo completar la operación.")
        detail = (result.stderr or result.stdout or "Sin detalles").strip()
        print(f"{DIM}{detail[-1200:]}{RESET}")


class _SearchResultParser:
    """Extrae resultados HTML de DuckDuckGo y decodifica sus redirecciones."""
    def __init__(self):
        self.items = []

    def parse(self, page):
        pattern = re.compile(
            r'<a[^>]*class=["\\\'][^"\\\']*result__a[^"\\\']*["\\\'][^>]*href=["\\\']([^"\\\']+)["\\\'][^>]*>(.*?)</a>',
            re.I | re.S
        )
        for match in pattern.finditer(page):
            href = html_unescape(match.group(1)).strip()
            title = html_unescape(re.sub(r'<[^>]+>', '', match.group(2))).strip()
            parsed = urllib.parse.urlparse(href)
            if parsed.netloc.endswith("duckduckgo.com"):
                redirected = urllib.parse.parse_qs(parsed.query).get("uddg", [None])[0]
                if redirected:
                    href = urllib.parse.unquote(redirected)
            elif href.startswith("//"):
                href = "https:" + href
            if href.startswith(("http://", "https://")) and title:
                if not any(item["url"] == href for item in self.items):
                    self.items.append({"title": title, "url": href})


def html_unescape(value):
    import html
    return html.unescape(value)


def public_web_search(query, max_results=10, timeout=18):
    """Busca en la web pública; devuelve títulos/URLs, no extrae datos privados."""
    url = "https://html.duckduckgo.com/html/?" + urllib.parse.urlencode({"q": query})
    req = urllib.request.Request(url, headers={
        "User-Agent": BROWSER_UA,
        "Accept": "text/html,application/xhtml+xml",
    })
    with urllib.request.urlopen(req, timeout=timeout) as response:
        page = response.read(1_500_000).decode("utf-8", "replace")
    parser = _SearchResultParser()
    parser.parse(page)
    # Eliminar resultados duplicados por URL.
    unique, seen = [], set()
    for item in parser.items:
        if item["url"] not in seen:
            seen.add(item["url"])
            unique.append(item)
    return unique[:max_results]


def _confirm_authorized(action):
    """Compatibilidad con módulos antiguos: no muestra el molesto prompt de confirmación."""
    return True


def run_module_with_logo(fn, *args, **kwargs):
    """Ejecuta un módulo y cierra su salida con la máscara/logo de fsociety."""
    try:
        return fn(*args, **kwargs)
    finally:
        print_mask()


def _print_search_results(results, max_results=8):
    if not results:
        warn("No se encontraron resultados parseables.")
        return
    for i, item in enumerate(results[:max_results], 1):
        print(f"\n{BLUE}[{i}]{RESET} {WHITE}{item.get('title', 'Sin título')}{RESET}")
        print(f"    {DIM}{item.get('url', '')}{RESET}")


def _topic_search(title, suffix="", official_only=False):
    term = ask(f"Tema, organización o producto para {title} (no datos de una persona): ").strip()
    if not term:
        return
    if EMAIL_RE.fullmatch(term) or re.search(r"(?:\+?\d[\d .()-]{7,}\d)", term) or "@" in term:
        warn("No se aceptan correos, teléfonos ni identificadores personales en esta búsqueda.")
        return
    query = term
    if official_only:
        query = f'{term} (site:gov OR site:gov.co OR site:edu OR site:org)'
    if suffix:
        query = f"{query} {suffix}"
    field("Consulta", query)
    print(f"{DIM}Consultando fuentes públicas; los resultados se muestran aquí y no se abre el navegador.{RESET}")
    try:
        results = public_web_search(query, max_results=8)
    except Exception as exc:
        warn(f"Consulta no disponible: {exc}")
        return
    _print_search_results(results)
    if results:
        save_report("public_search", {"query": query, "results": results,
                                      "retrieved_at_utc": datetime.now(timezone.utc).isoformat()})


def file_hash(path):
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def file_audit_module(path=None):
    path = (path or ask("Ruta del archivo propio/autorizado: ")).strip().strip('"').strip("'")
    if not os.path.isfile(path):
        warn("Archivo no encontrado o no es un archivo regular.")
        return
    try:
        stat = os.stat(path)
        result = {"file_name": os.path.basename(path), "size_bytes": stat.st_size,
                  "modified_local": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                  "sha256": file_hash(path)}
    except OSError as exc:
        warn(f"No se pudo leer el archivo: {exc}")
        return
    section("FILE / MEDIA / DOCUMENT AUDIT")
    for key, value in result.items():
        field(key, value)
    exiftool = shutil.which("exiftool")
    if exiftool:
        try:
            proc = subprocess.run([exiftool, "-s", "-FileType", "-MIMEType", "-CreateDate", path],
                                  capture_output=True, text=True, timeout=20, check=False)
            if proc.stdout.strip():
                print(f"\n{WHITE}{proc.stdout.strip()[:3000]}{RESET}")
                result["exiftool_summary"] = proc.stdout.strip()[:3000]
        except (OSError, subprocess.TimeoutExpired) as exc:
            warn(f"ExifTool no pudo completar el análisis: {exc}")
    else:
        print(f"{DIM}ExifTool no instalado: se hizo el hash SHA-256 con Python.{RESET}")
    save_report("file_audit", result)


def gedcom_module(path=None):
    path = (path or ask("Ruta a un GEDCOM propio (.ged): ")).strip().strip('"').strip("'")
    if not os.path.isfile(path):
        warn("Archivo GEDCOM no encontrado.")
        return
    try:
        text_data = Path(path).read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        warn(f"No se pudo leer el GEDCOM: {exc}")
        return
    individuals = len(re.findall(r"(?m)^\s*\d+\s+@[^@]+@\s+INDI\s*$", text_data))
    families = len(re.findall(r"(?m)^\s*\d+\s+@[^@]+@\s+FAM\s*$", text_data))
    living_unknown = len(re.findall(r"(?m)^\s*1\s+DEAT\b", text_data))
    section("LOCAL GENEALOGY FILE SUMMARY")
    field("Personas (registros INDI)", individuals)
    field("Familias (registros FAM)", families)
    field("Registros sin evento DEAT", max(0, individuals - living_unknown))
    print(f"{DIM}No se extraen ni publican nombres, fechas ni relaciones de personas vivas.{RESET}")
    save_report("gedcom_summary", {"file_name": os.path.basename(path), "individual_records": individuals,
                                   "family_records": families, "records_without_death_event": max(0, individuals-living_unknown)})


def audio_analysis_module(path=None):
    path = (path or ask("Ruta a audio propio/autorizado: ")).strip().strip('"').strip("'")
    if not os.path.isfile(path):
        warn("Archivo de audio no encontrado.")
        return
    if not _confirm_authorized("el archivo de audio"):
        return
    section("AUDIO / VOICE FILE ANALYSIS")
    result = {"file_name": os.path.basename(path), "sha256": file_hash(path)}
    ffprobe = shutil.which("ffprobe")
    if ffprobe:
        try:
            proc = subprocess.run([ffprobe, "-v", "error", "-show_format", "-show_streams", "-of", "json", path],
                                  capture_output=True, text=True, timeout=30, check=False)
            if proc.returncode == 0:
                metadata = json.loads(proc.stdout or "{}")
                result["media_metadata"] = metadata
                field("Metadatos multimedia", json.dumps(metadata.get("format", {}), ensure_ascii=False)[:1200])
            else:
                warn((proc.stderr or "ffprobe no pudo analizar el archivo")[:500])
        except (OSError, subprocess.TimeoutExpired, json.JSONDecodeError) as exc:
            warn(f"Error al analizar audio: {exc}")
    else:
        warn("ffprobe no está instalado; se muestra únicamente el hash SHA-256.")
    whisper = shutil.which("whisper")
    if whisper and ask("¿Transcribir localmente con Whisper instalado? (s/N): ").lower() in ("s", "si", "sí", "y", "yes"):
        try:
            proc = subprocess.run([whisper, path, "--output_format", "txt", "--output_dir", "reports"],
                                  capture_output=True, text=True, timeout=600, check=False)
            if proc.returncode == 0:
                ok("Transcripción local guardada en reports/.")
            else:
                warn((proc.stderr or "Whisper no pudo completar la transcripción")[-1000:])
        except (OSError, subprocess.TimeoutExpired) as exc:
            warn(f"No se pudo ejecutar Whisper: {exc}")
    else:
        print(f"{DIM}No se identifican personas por su voz. Whisper es opcional y procesa el audio localmente.{RESET}")
    save_report("audio_audit", result)


def ocr_module(path=None):
    path = (path or ask("Ruta a imagen/PDF propio o autorizado: ")).strip().strip('"').strip("'")
    if not os.path.isfile(path):
        warn("Archivo no encontrado.")
        return
    if not _confirm_authorized("el documento"):
        return
    suffix = Path(path).suffix.lower()
    if suffix == ".pdf" and shutil.which("pdftotext"):
        command = [shutil.which("pdftotext"), "-layout", path, "-"]
    elif shutil.which("tesseract"):
        command = [shutil.which("tesseract"), path, "stdout"]
    else:
        warn("Instala tesseract (pkg install tesseract) o poppler (pkg install poppler) para OCR/PDF local.")
        return
    try:
        proc = subprocess.run(command, capture_output=True, text=True, timeout=120, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        warn(f"OCR/PDF no pudo ejecutarse: {exc}")
        return
    if proc.returncode != 0:
        warn((proc.stderr or "No se pudo extraer texto")[-1000:])
        return
    extracted = proc.stdout[:20000]
    section("OCR / DOCUMENT TEXT (LOCAL)")
    print(extracted or "[No se detectó texto]")
    save_report("ocr_text", {"file_name": os.path.basename(path), "text_preview": extracted,
                              "truncated": len(proc.stdout) > len(extracted)})


def news_module():
    term = ask("Tema/noticia (no nombres o datos de personas particulares): ").strip()
    if not term or EMAIL_RE.fullmatch(term) or "@" in term:
        warn("Consulta vacía o contiene un identificador personal.")
        return
    params = {"query": term, "mode": "ArtList", "format": "json", "maxrecords": "10", "sort": "DateDesc"}
    url = "https://api.gdeltproject.org/api/v2/doc/doc?" + urllib.parse.urlencode(params)
    try:
        data = request_json(url, timeout=25)
    except Exception as exc:
        warn(f"GDELT no disponible: {exc}")
        return
    articles = data.get("articles", [])
    section(f"NEWS MONITORING — {len(articles)} RESULTADOS")
    results = []
    for article in articles[:10]:
        item = {"title": article.get("title", ""), "url": article.get("url", ""),
                "source": article.get("domain", ""), "published": article.get("seendate", ""),
                "language": article.get("language", "")}
        results.append(item)
        print(f"\n{WHITE}{item['title']}{RESET}")
        field("Fecha/hora GDELT", item["published"])
        field("Fuente", item["source"])
        field("URL", item["url"])
    save_report("news_monitoring", {"query": term, "articles": results,
                                    "retrieved_at_utc": datetime.now(timezone.utc).isoformat()})


def translate_module():
    source = ask("Texto a traducir (máx. 500 caracteres): ")
    if not source:
        return
    if len(source.encode("utf-8")) > 500:
        warn("El límite de esta consulta es 500 bytes UTF-8.")
        return
    pair = ask("Par de idiomas (ej. es|en, fr|es): ").strip().lower()
    if not re.fullmatch(r"[a-z]{2,3}\|[a-z]{2,3}", pair):
        warn("Formato inválido. Ejemplo: es|en")
        return
    url = "https://api.mymemory.translated.net/get?" + urllib.parse.urlencode({"q": source, "langpair": pair})
    try:
        data = request_json(url, timeout=20)
        translated = data.get("responseData", {}).get("translatedText", "")
        if data.get("responseStatus") not in (None, 200) or not translated:
            raise ValueError(data.get("responseDetails") or "La API no devolvió una traducción válida.")
    except Exception as exc:
        warn(f"Traducción no disponible: {exc}")
        return
    section("TRANSLATION")
    field("Idiomas", pair)
    print(f"{WHITE}{translated}{RESET}")


def virustotal_lookup(resource_type, resource):
    """Consulta un indicador/hash existente en VirusTotal; nunca sube muestras."""
    api_key = os.environ.get("VT_API_KEY", "").strip()
    if not api_key:
        return None
    if resource_type not in ("files", "domains", "ip_addresses"):
        raise ValueError("Tipo de recurso VirusTotal no permitido.")
    url = f"https://www.virustotal.com/api/v3/{resource_type}/{urllib.parse.quote(resource, safe='.:_-')}"
    req = urllib.request.Request(url, headers={"x-apikey": api_key, "User-Agent": UA})
    with urllib.request.urlopen(req, timeout=25) as response:
        return json.loads(response.read().decode("utf-8", "replace"))


def _confirm_vt_disclosure():
    print(f"{DIM}Aviso: VirusTotal indica que los indicadores consultados pueden incorporarse a su conjunto de datos.\n"
          f"No consultes dominios/IP internos, archivos confidenciales ni información personal.{RESET}")
    answer = ask("¿Aceptas enviar únicamente este indicador/hash a VirusTotal? (s/N): ").lower()
    return answer in ("s", "si", "sí", "y", "yes")


def threat_intel_module(indicator):
    """Consulta reputación de IP/dominio en VT con clave y consentimiento explícito."""
    try:
        ipaddress.ip_address(indicator)
        kind = "ip_addresses"
    except ValueError:
        if not valid_domain(indicator):
            warn("Introduce una IP pública o un dominio válido; no se aceptan URLs completas.")
            return
        kind = "domains"
    if not _confirm_authorized("el indicador del activo propio/autorizado"):
        return
    if not os.environ.get("VT_API_KEY", "").strip():
        warn("Falta VT_API_KEY. Configura tu clave de VirusTotal para usar este módulo; no se enviará el indicador a buscadores alternativos.")
        return
    if not _confirm_vt_disclosure():
        warn("Consulta externa cancelada; no se envió el indicador.")
        return
    try:
        data = virustotal_lookup(kind, indicator)
    except urllib.error.HTTPError as exc:
        warn(f"VirusTotal devolvió HTTP {exc.code}; revisa la clave o el límite de la API.")
        return
    except Exception as exc:
        warn(f"No se pudo consultar VirusTotal: {exc}")
        return
    if data is not None:
        attrs = data.get("data", {}).get("attributes", {})
        stats = attrs.get("last_analysis_stats", {})
        section("THREAT INTELLIGENCE — VIRUSTOTAL")
        for key in ("malicious", "suspicious", "harmless", "undetected", "timeout"):
            field(key, stats.get(key, 0))
        field("reputation", attrs.get("reputation", "N/D"))
        save_report("threat_intel", {"indicator_sha256": hashlib.sha256(indicator.encode()).hexdigest(),
                                      "indicator_type": kind, "analysis_stats": stats,
                                      "reputation": attrs.get("reputation")})
        return
    warn("VirusTotal no devolvió datos. No se consultarán buscadores alternativos con este indicador.")


def bitcoin_address_module():
    address = ask("Dirección Bitcoin pública de tu cartera (solo consulta, sin claves privadas): ").strip()
    if not address:
        return
    if not _confirm_authorized("la dirección de cartera"):
        return
    try:
        data = request_json("https://mempool.space/api/address/" + urllib.parse.quote(address, safe=""), timeout=20)
        chain, pending = data.get("chain_stats", {}), data.get("mempool_stats", {})
        sat = (chain.get("funded_txo_sum", 0) - chain.get("spent_txo_sum", 0) +
               pending.get("funded_txo_sum", 0) - pending.get("spent_txo_sum", 0))
        result = {"address_sha256": hashlib.sha256(address.encode()).hexdigest(),
                  "balance_btc": sat / 100_000_000,
                  "confirmed_tx_count": chain.get("tx_count", 0),
                  "mempool_tx_count": pending.get("tx_count", 0)}
    except Exception as exc:
        warn(f"No se pudo consultar la API pública: {exc}")
        return
    section("BITCOIN ADDRESS SUMMARY")
    for key, value in result.items():
        field(key, value)
    print(f"{DIM}No se intenta identificar al titular ni enlazar la cartera con una persona.{RESET}")
    save_report("bitcoin_wallet_summary", result)


def rdap_module():
    value = ask("Dominio o IP de un activo propio/autorizado: ").strip()
    if not value or not _confirm_authorized("el activo de red"):
        return
    try:
        ipaddress.ip_address(value)
        kind = "ip"
    except ValueError:
        kind = "domain"
        if not valid_domain(value):
            warn("Introduce un dominio válido o una IP.")
            return
    try:
        data = request_json(f"https://rdap.org/{kind}/{urllib.parse.quote(value, safe='')}", timeout=20)
    except Exception as exc:
        warn(f"RDAP no disponible: {exc}")
        return
    section(f"RDAP / REGISTRATION — {value}")
    field("Tipo", kind)
    field("Handle", data.get("handle", "No disponible"))
    field("Nombre", data.get("name", "No disponible"))
    field("Port 43 / servidor", data.get("port43", "No disponible"))
    events = data.get("events", [])
    for event in events[:8]:
        field(event.get("eventAction", "Evento"), event.get("eventDate", ""))
    save_report("rdap_lookup", {"query_sha256": hashlib.sha256(value.encode()).hexdigest(),
                                "kind": kind, "handle": data.get("handle"), "name": data.get("name"),
                                "events": events[:8]})


def incident_log_module(path=None):
    path = (path or ask("Ruta a log propio/autorizado: ")).strip().strip('"').strip("'")
    if not os.path.isfile(path):
        warn("Archivo de log no encontrado.")
        return
    if not _confirm_authorized("el registro del sistema"):
        return
    try:
        content = Path(path).read_text(encoding="utf-8", errors="replace")[:5_000_000]
    except OSError as exc:
        warn(f"No se pudo leer el log: {exc}")
        return
    ips = sorted(set(re.findall(r"(?<![\w.])(?:\d{1,3}\.){3}\d{1,3}(?![\w.])", content)))
    domains = sorted(set(re.findall(r"(?i)\b(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}\b", content)))
    hashes = sorted(set(re.findall(r"(?i)\b[a-f0-9]{64}\b", content)))
    result = {"file_name": os.path.basename(path), "bytes_analyzed": len(content.encode("utf-8", "replace")),
              "unique_ipv4_candidates": len(ips), "unique_domains": len(domains), "sha256_iocs": len(hashes),
              "ip_sample": ips[:20], "domain_sample": domains[:20], "sha256_sample": hashes[:20]}
    section("LOCAL INCIDENT RESPONSE — LOG TRIAGE")
    for key, value in result.items():
        field(key, value)
    print(f"{DIM}Los indicadores extraídos son candidatos; valida falsos positivos antes de bloquearlos.{RESET}")
    save_report("incident_log_triage", result)


def mobile_emulation_module():
    section("MOBILE / EMULATOR STATUS")
    for command in ("adb", "emulator"):
        path = shutil.which(command)
        field(command, path or "No instalado")
    adb = shutil.which("adb")
    if adb:
        try:
            proc = subprocess.run([adb, "devices", "-l"], capture_output=True, text=True, timeout=15, check=False)
            print(proc.stdout[:4000] or proc.stderr[:1000])
        except (OSError, subprocess.TimeoutExpired) as exc:
            warn(f"No se pudo consultar ADB: {exc}")
    getprop = shutil.which("getprop")
    if getprop:
        try:
            proc = subprocess.run([getprop, "ro.build.version.release"], capture_output=True, text=True, timeout=5)
            field("Android release", proc.stdout.strip() or "No disponible")
        except (OSError, subprocess.TimeoutExpired):
            pass


def opsec_checklist_module():
    section("OPSEC — LOCAL SELF-CHECK")
    checks = [
        "Activa MFA o passkeys en tus cuentas principales.",
        "No reutilices contraseñas; usa un gestor confiable.",
        "Revisa sesiones activas y revoca dispositivos desconocidos.",
        "Evita publicar capturas con correos, teléfonos, códigos o ubicaciones.",
        "Desactiva geolocalización de cámara cuando no sea necesaria.",
        "Actualiza Android, Termux y paquetes instalados.",
        "No pegues tokens, claves API ni contraseñas en chats o informes.",
        "Mantén copias cifradas y un plan de recuperación.",
    ]
    for n, item in enumerate(checks, 1):
        print(f"{BLUE}[{n:02d}]{RESET} {item}")


def identity_safety_module(title):
    section(title.upper())
    print("Este módulo no busca ni perfila a una persona particular.")
    print("Para verificar una identidad con seguridad, comprueba el canal oficial del servicio,")
    print("no compartas documentos completos, no envíes códigos de acceso y solicita una")
    print("prueba de vida/posesión dentro de la plataforma legítima cuando corresponda.")
    print("Para autoauditoría, revisa tus propias cuentas y elimina datos expuestos innecesarios.")


def public_records_module():
    """Busca fuentes oficiales sobre datos administrativos agregados, no personas."""
    topics = {
        "1": ("Datos abiertos y catálogos de datasets", "open government data portal datasets"),
        "2": ("Leyes y reglamentos", "official legislation laws regulations gazette"),
        "3": ("Presupuestos y gasto público", "government budget public spending open data"),
        "4": ("Contratación pública institucional", "public procurement contracts open data agencies"),
        "5": ("Estadísticas oficiales agregadas", "official statistics census aggregated datasets"),
        "6": ("Medio ambiente y transporte", "environment transport open government datasets"),
        "7": ("Archivos históricos", "national archives historical public records collection"),
    }
    section("PUBLIC RECORDS — FUENTES PÚBLICAS NO PERSONALES")
    for key, (label, _) in topics.items():
        print(menu_row(int(key), label))
    choice = ask("Tema (1-7, ENTER = volver): ").strip()
    if not choice:
        return
    selected = topics.get(choice)
    if not selected:
        warn("Tema no válido.")
        return
    label, query = selected
    query = f"{query} (site:gov OR site:gov.co OR site:edu)"
    print(f"{DIM}Buscando catálogos, normas y estadísticas agregadas; no se buscan expedientes de personas.{RESET}")
    try:
        results = public_web_search(query, max_results=8)
    except Exception as exc:
        warn(f"Consulta no disponible: {exc}")
        return
    _print_search_results(results)
    if results:
        save_report("public_records_sources", {
            "topic": label, "query": query, "results": results,
            "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        })


def functional_osint_module(number=None, name=None, query_hint=None):
    """Despacha cada categoría a una tarea específica ejecutada desde la terminal."""
    if number is None:
        number = ask("Número de categoría (19-58): ")
    try:
        number = int(number)
    except (ValueError, TypeError):
        warn("Número de categoría inválido.")
        return
    item = next((x for x in OSINT_FUNCTIONAL_CATEGORIES if x[0] == number), None)
    if not item:
        warn("Categoría no encontrada.")
        return
    _, name, _hint = item
    section(f"{number:02d} — {name.upper()}")
    print(f"{DIM}Ejecución integrada: resultados en Termux; no se abre el navegador.{RESET}")

    if number == 19:  # Username
        username_module()
    elif number == 20:  # People search
        identity_safety_module("People Search — protección de privacidad")
    elif number == 21:  # Public records
        public_records_module()
    elif number == 22:  # Business records
        _topic_search(name, "company registry filings", official_only=True)
    elif number == 23:  # Dating / anti-catfish
        identity_safety_module("Dating — anti-catfishing")
        print("Señales de alerta: presión por dinero, urgencia, negativa a videollamada, enlaces de pago y fotos reutilizadas.")
    elif number == 24:  # Genealogy
        gedcom_module()
    elif number == 25:  # Professional
        username_module(site_group="professional")
    elif number == 26:  # Identity
        identity_safety_module("Identity verification")
    elif number == 27:
        email_module()
    elif number == 28:
        phone_module()
    elif number == 29:
        _topic_search(name, "public channel community documentation")
    elif number == 30:
        identity_safety_module("Contact enrichment — privacidad")
        print("No se realiza enriquecimiento de datos de terceros ni se consultan bases de brokers.")
    elif number == 31:
        domain_module()
    elif number == 32:
        ip_module()
    elif number == 33:
        rdap_module()
    elif number == 34:
        local_network_info()
        wifi_cmd = shutil.which("termux-wifi-connectioninfo")
        if wifi_cmd:
            try:
                proc = subprocess.run([wifi_cmd], capture_output=True, text=True, timeout=10, check=False)
                print(proc.stdout[:3000] or proc.stderr[:500])
            except (OSError, subprocess.TimeoutExpired) as exc:
                warn(f"Termux:API no respondió: {exc}")
        else:
            print(f"{DIM}Para detalles Wi-Fi instala Termux:API y el paquete termux-api.{RESET}")
    elif number == 35:
        nmap_module()
    elif number == 36:
        if _confirm_authorized("el dominio propio/autorizado"):
            domain_module()
            subdomains_module()
    elif number in (37, 38):
        path = ask("Ruta a archivo propio/autorizado: ").strip().strip('"').strip("'")
        if path and os.path.isfile(path):
            if _confirm_authorized("el archivo"):
                file_audit_module(path)
                if number == 38 and Path(path).suffix.lower() in (".jpg", ".jpeg", ".tif", ".tiff", ".png"):
                    exif_module(path, authorized=True)
        else:
            warn("Archivo no encontrado.")
    elif number == 39:
        path = ask("Ruta a imagen/video propio o autorizado: ").strip().strip('"').strip("'")
        if path and os.path.isfile(path) and _confirm_authorized("el archivo multimedia"):
            file_audit_module(path)
            print("No existe una prueba universal por metadatos que determine si un archivo es deepfake.")
            print("Este módulo solo muestra procedencia/metadatos disponibles y hash; no emite veredictos de autenticidad.")
    elif number == 40:
        audio_analysis_module()
    elif number == 41:
        ocr_module()
    elif number == 42:
        username_module(site_group="social")
    elif number == 43:
        _topic_search(name, "forum discussion community")
    elif number == 44:
        username_module(site_group="gaming")
    elif number == 45:
        news_module()
    elif number == 46:
        translate_module()
    elif number == 47:
        bitcoin_address_module()
    elif number == 48:
        _topic_search(name, "fraud warning official consumer protection company domain", official_only=True)
    elif number == 49:
        _topic_search(name, "product marketplace reviews price listing")
    elif number == 50:
        indicator = ask("IP o dominio de un activo propio/autorizado: ").strip()
        if indicator:
            threat_intel_module(indicator)
    elif number == 51:
        path = ask("Ruta a archivo sospechoso (solo se calculará el hash; no se ejecuta/sube): ").strip().strip('"').strip("'")
        if not os.path.isfile(path):
            warn("Archivo no encontrado.")
        elif _confirm_authorized("el archivo sospechoso"):
            digest = file_hash(path)
            section("MALICIOUS FILE — STATIC HASH / REPUTATION")
            field("SHA-256", digest)
            print("El archivo nunca se ejecuta ni se sube; solo se consulta el hash si hay VT_API_KEY.")
            try:
                if os.environ.get("VT_API_KEY", "").strip() and not _confirm_vt_disclosure():
                    print("Consulta externa cancelada; se conserva únicamente el hash local.")
                    return
                data = virustotal_lookup("files", digest)
                if data is None:
                    print("Configura VT_API_KEY para consultar reputación de hash; por ahora solo se calculó SHA-256.")
                else:
                    stats = data.get("data", {}).get("attributes", {}).get("last_analysis_stats", {})
                    for key, value in stats.items():
                        field(key, value)
                    save_report("malware_hash", {"sha256": digest, "analysis_stats": stats,
                                                  "file_name": os.path.basename(path)})
            except urllib.error.HTTPError as exc:
                warn(f"VirusTotal HTTP {exc.code}; revisa tu clave/límite.")
            except Exception as exc:
                warn(f"No se pudo consultar reputación: {exc}")
    elif number == 52:
        cve_module()
    elif number == 53:
        _topic_search(name, "passive academic research public reports")
        print("No se conecta a servicios .onion ni se buscan datos filtrados/personales.")
    elif number == 54:
        _topic_search(name, "academic research public reports", official_only=True)
    elif number == 55:
        incident_log_module()
    elif number == 56:
        opsec_checklist_module()
    elif number == 57:
        mobile_emulation_module()
    elif number == 58:
        section("TRAINING & DOCUMENTATION — LOCAL GUIDE")
        for line in (
            "1. Practica DNS/TLS únicamente con dominios propios o laboratorios.",
            "2. Usa OWASP Juice Shop o Web Security Academy en entornos autorizados.",
            "3. Aprende análisis de logs, hash, metadatos y respuesta a incidentes.",
            "4. Documenta alcance, autorización, fecha, método y limitaciones.",
            "5. No ejecutes código de terceros sin revisar repositorio, dependencias y licencia.",
        ):
            print(f"{BLUE}•{RESET} {line}")




# Correlación conservadora de informes técnicos de dominios (sin datos personales).
def correlate_domain_reports():
    REPORT_DIR.mkdir(mode=0o700, parents=True, exist_ok=True)
    grouped = {}
    examined = 0
    for path in sorted(REPORT_DIR.glob("*.json")):
        try:
            if path.stat().st_size > 2_000_000:
                continue
            doc = json.loads(path.read_text(encoding="utf-8"))
            data = doc.get("data", doc) if isinstance(doc, dict) else {}
            if not isinstance(data, dict):
                continue
            domain = valid_domain(str(data.get("domain", "")))
            if not domain:
                continue
            examined += 1
            entry = grouped.setdefault(domain, {"reports": [], "ips": set(), "subdomains": set(), "tls_dates": set(), "report_types": set()})
            entry["reports"].append(path.name)
            entry["report_types"].add(path.stem.split("_")[0])
            entry["ips"].update(str(x) for x in data.get("resolved_ips", []) if isinstance(x, str))
            entry["subdomains"].update(str(x) for x in data.get("subdomains", []) if isinstance(x, str))
            tls = data.get("tls")
            if isinstance(tls, dict) and tls.get("not_after"):
                entry["tls_dates"].add(str(tls["not_after"]))
        except (OSError, ValueError, json.JSONDecodeError):
            continue
    section("CORRELACIÓN TÉCNICA DE INFORMES DE DOMINIOS")
    print(f"{DIM}Cruza únicamente informes técnicos que comparten dominio exacto. No prueba propiedad ni vulnerabilidad.{RESET}")
    if not grouped:
        print("No hay informes compatibles para correlacionar.")
        return
    results = []
    for domain, entry in sorted(grouped.items()):
        summary = {"domain": domain, "reports": entry["reports"], "report_types": sorted(entry["report_types"]),
                   "resolved_ips": sorted(entry["ips"]), "subdomains": sorted(entry["subdomains"]),
                   "tls_expiry_dates": sorted(entry["tls_dates"]),
                   "confidence": "HIGH for exact domain match; findings still require manual validation"}
        results.append(summary)
        section(domain)
        field("Informes vinculados", len(entry["reports"]))
        field("Tipos", ", ".join(summary["report_types"]) or "—")
        field("IPs DNS vistas", ", ".join(summary["resolved_ips"]) or "—")
        field("Subdominios", str(len(summary["subdomains"])))
        field("Vencimiento TLS", ", ".join(summary["tls_expiry_dates"]) or "—")
    save_report("domain_correlation", {"reports_examined": examined, "domains": results})


# Informes guardados
def view_reports():
    os.makedirs("reports", exist_ok=True)
    files = sorted(p.name for p in REPORT_DIR.iterdir() if p.is_file() and p.suffix.lower() == ".json")
    section("INFORMES GUARDADOS")
    if files:
        for index, filename in enumerate(files, 1):
            print(f"{BLUE}[{index:02d}]{RESET} {WHITE}{filename}{RESET}")
        selection = ask("Número para ver (ENTER = volver): ")
        if selection.isdigit() and 1 <= int(selection) <= len(files):
            selected = files[int(selection) - 1]
            report_path = REPORT_DIR / selected
            if report_path.parent.resolve() != REPORT_DIR.resolve() or not report_path.is_file():
                warn("Ruta de informe no válida.")
                return
            try:
                if os.path.getsize(report_path) > 1_000_000:
                    warn("El informe supera 1 MB; no se mostrará completo.")
                    return
                with open(report_path, "r", encoding="utf-8", errors="replace") as stream:
                    content = stream.read()
                section(f"REPORT — {selected}")
                print(content[:20000])
                if len(content) > 20000:
                    print(f"{DIM}... contenido truncado en pantalla; el archivo original permanece intacto.{RESET}")
            except OSError as exc:
                warn(f"No se pudo leer el informe: {exc}")
    else:
        print(f"{DIM}Todavia no hay informes.{RESET}")



def update_script():
    """Actualiza FSOCIETY desde el repositorio oficial, con respaldo y sin pisar cambios locales."""
    repo = Path(__file__).resolve().parent
    script = Path(__file__).resolve()
    expected_remote = "https://github.com/fsociety40444-dot/FSOCIETY-LEGI-N.git"

    section("UPDATE SCRIPT")
    if script.name != "fsociety.py":
        warn("Esta opción debe ejecutarse desde el archivo oficial fsociety.py.")
        print(f"{DIM}Coloca esta versión como fsociety.py dentro de la carpeta clonada del proyecto.{RESET}")
        return
    if not (repo / ".git").is_dir():
        warn("No se detectó una copia Git del proyecto.")
        print(f"{DIM}Clona el repositorio una sola vez y ejecuta FSOCIETY desde esa carpeta.{RESET}")
        return

    try:
        remote = subprocess.run(
            ["git", "-C", str(repo), "remote", "get-url", "origin"],
            check=True, capture_output=True, text=True, timeout=15
        ).stdout.strip()
        normalized = remote.removesuffix("/")
        if normalized.endswith(".git"):
            normalized = normalized[:-4]
        if normalized not in (expected_remote[:-4], "git@github.com:fsociety40444-dot/FSOCIETY-LEGI-N"):
            warn("El repositorio origin no coincide con el repositorio oficial esperado.")
            return

        status = subprocess.run(
            ["git", "-C", str(repo), "status", "--porcelain"],
            check=True, capture_output=True, text=True, timeout=15
        ).stdout.strip()
        if status:
            warn("Hay cambios locales sin guardar. No se actualizará para evitar perder tu trabajo.")
            print(f"{DIM}Guarda o respalda tus cambios y vuelve a intentarlo.{RESET}")
            return

        subprocess.run(
            ["git", "-C", str(repo), "fetch", "origin", "main"],
            check=True, capture_output=True, text=True, timeout=60
        )
        local = subprocess.run(
            ["git", "-C", str(repo), "rev-parse", "HEAD"],
            check=True, capture_output=True, text=True, timeout=15
        ).stdout.strip()
        remote_head = subprocess.run(
            ["git", "-C", str(repo), "rev-parse", "origin/main"],
            check=True, capture_output=True, text=True, timeout=15
        ).stdout.strip()

        if local == remote_head:
            ok("FSOCIETY ya está actualizado.")
            return

        backup_dir = repo.parent / "FSOCIETY-backups"
        backup_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
        try:
            backup_dir.chmod(0o700)
        except OSError:
            pass
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup = backup_dir / f"fsociety_{stamp}.py.bak"
        shutil.copy2(script, backup)
        print(f"{DIM}Respaldo creado: {backup}{RESET}")

        subprocess.run(
            ["git", "-C", str(repo), "pull", "--ff-only", "origin", "main"],
            check=True, timeout=90
        )
        check = subprocess.run(
            [sys.executable, "-m", "py_compile", str(script)],
            capture_output=True, text=True, timeout=30
        )
        if check.returncode != 0:
            shutil.copy2(backup, script)
            warn("La versión descargada no superó la comprobación de sintaxis; se restauró el respaldo.")
            if check.stderr:
                print(check.stderr.strip())
            return
        ok("Actualización instalada y comprobada correctamente.")
        print(f"{DIM}Cierra FSOCIETY y vuelve a ejecutar fsociety para cargar la versión nueva.{RESET}")
    except FileNotFoundError:
        warn("Git no está instalado o no se encuentra en PATH.")
    except subprocess.TimeoutExpired:
        warn("La conexión o la operación Git tardó demasiado. Inténtalo más tarde.")
    except subprocess.CalledProcessError as exc:
        detail = (exc.stderr or exc.stdout or str(exc)).strip()
        warn(f"No se pudo completar la actualización: {detail[:500]}")
    except OSError as exc:
        warn(f"Error de archivos durante la actualización: {exc}")


# Main
def main():
    parser = argparse.ArgumentParser(description="FSOCIETY — Cyber OSINT & Security Toolkit")
    parser.add_argument("--phone", help="Analizar metadatos de numeracion de un numero")
    parser.add_argument("--phone-footprint", help="Buscar menciones web públicas exactas de tu propio número")
    parser.add_argument("--ip", help="Consultar metadatos publicos de una IP (IPv4/IPv6)")
    parser.add_argument("--domain", help="Consultar DNS y certificado TLS de un dominio")
    parser.add_argument("--whois", help="Consultar WHOIS de un dominio")
    parser.add_argument("--subdomains", help="Enumerar subdominios via Certificate Transparency")
    parser.add_argument("--headers", help="Analizar cabeceras HTTP de seguridad de una URL/dominio")
    parser.add_argument("--nmap", help="Analisis Nmap de una IP local/privada propia")
    parser.add_argument("--combo", help="Recon combinado (DNS+TLS, WHOIS, subdominios, cabeceras) de un dominio")
    parser.add_argument("--username", help="Buscar un username en redes sociales")
    parser.add_argument("--email", help="Analizar una direccion de email")
    parser.add_argument("--exif", help="Leer metadatos EXIF/GPS de una imagen (ruta al archivo)")
    parser.add_argument("--vin", help="Decodificar un VIN de vehiculo (NHTSA)")
    parser.add_argument("--cve", help="Buscar un CVE o palabra clave en la NVD")
    parser.add_argument("--smtp", help="Leer el banner SMTP de un servidor")
    parser.add_argument("--osint", nargs="?", const="*", help="Módulos OSINT internos por categoría (número o texto, ej. --osint dns)")
    parser.add_argument("--category", type=int, choices=range(19, 59), help="Ejecutar directamente una categoría OSINT (19-58)")
    args = parser.parse_args()

    if args.category is not None:
        run_module_with_logo(functional_osint_module, args.category)
        return

    dispatch = {
        "phone": (args.phone, phone_module),
        "phone-footprint": (args.phone_footprint, phone_digital_footprint_module),
        "ip": (args.ip, ip_module),
        "domain": (args.domain, domain_module),
        "whois": (args.whois, whois_module),
        "subdomains": (args.subdomains, subdomains_module),
        "headers": (args.headers, headers_module),
        "nmap": (args.nmap, nmap_module),
        "combo": (args.combo, combo_recon_module),
        "username": (args.username, username_module),
        "email": (args.email, email_module),
        "exif": (args.exif, exif_module),
        "vin": (args.vin, vin_module),
        "cve": (args.cve, cve_module),
        "smtp": (args.smtp, smtp_module),
        "osint": (args.osint, osint_directory_module),
    }
    for value, fn in dispatch.values():
        if value:
            run_module_with_logo(fn, value)
            return

    menu_options = [
        ("01", "PHONE NUMBER INTELLIGENCE", phone_module),
        ("02", "PUBLIC IP INTELLIGENCE (IPv4/IPv6 + geo aproximada)", ip_module),
        ("03", "DOMAIN / DNS / TLS AUDIT", domain_module),
        ("04", "WHOIS LOOKUP", whois_module),
        ("05", "SUBDOMAIN ENUMERATION (crt.sh)", subdomains_module),
        ("06", "HTTP SECURITY HEADERS", headers_module),
        ("07", "NMAP — RED LOCAL / PRIVADA", nmap_module),
        ("08", "LOCAL DEVICE NETWORK INFO", local_network_info),
        ("09", "AUDITORIA DE CONTRASENAS / HASHES", password_audit_module),
        ("10", "RECON COMBINADO (combo)", combo_recon_module),
        ("11", "USERNAME ENUMERATION (redes sociales)", username_module),
        ("12", "EMAIL INTELLIGENCE", email_module),
        ("13", "EXIF / GPS METADATA DE IMAGENES", exif_module),
        ("14", "VIN LOOKUP (vehiculos)", vin_module),
        ("15", "CVE LOOKUP (NVD, solo informativo)", cve_module),
        ("16", "SMTP BANNER CHECK", smtp_module),
        ("17", "OSINT FRAMEWORK (módulos internos por categoría)", osint_directory_module),
        ("18", "VER / LEER INFORMES LOCALES", view_reports),
    ]
    # Las 40 categorías aparecen directamente en el menú principal: 19-58.
    for category_number, category_name, _ in OSINT_FUNCTIONAL_CATEGORIES:
        menu_options.append((
            f"{category_number:02d}", category_name.upper(),
            lambda n=category_number: functional_osint_module(n),
        ))

    # Repositorios solicitados: entradas individuales al mismo nivel del menú.
    menu_options.extend([
        ("59", "REPOSITORIO EXTERNO — MANISSO/FSOCIETY (LEGACY)",
         lambda: external_repository_module("manisso")),
        ("60", "REPOSITORIO EXTERNO — STIA TOOLKIT",
         lambda: external_repository_module("stia")),
        ("61", "REPOSITORIO EXTERNO — FSOCIETY-TEAM (PYTHON 3)",
         lambda: external_repository_module("team")),
        ("62", "CORRELACIONAR INFORMES TÉCNICOS DE DOMINIOS", correlate_domain_reports),
        ("63", "UPDATE SCRIPT — ACTUALIZAR DESDE GITHUB", update_script),
        ("64", "PHONE DIGITAL FOOTPRINT — MENCIONES PÚBLICAS", phone_digital_footprint_module),
    ])
    lookup = {}
    for num, label, fn in menu_options:
        lookup[str(int(num))] = (num, label, fn)
        lookup[num] = (num, label, fn)

    while True:
        banner()
        indent = center_pad(52)
        for num, label, _ in menu_options:
            print(indent + menu_row(num, label))
        print(indent + menu_row("00", "SALIR"))
        print()
        choice = ask("Selecciona una opcion: ", indent).strip()

        if choice in ("0", "00"):
            print(f"{BOLD}{RED}fsociety cerrado.{RESET}")
            break

        match = lookup.get(choice)
        if not match:
            warn("Opcion no valida.")
            time.sleep(0.8)
            continue

        _, label, fn = match
        # Pantalla limpia: mientras un modulo corre, solo se ve ese modulo.
        clear()
        top = DEEPRED + "\u2554" + "\u2550" * WIDTH + "\u2557" + RESET
        bot = DEEPRED + "\u255a" + "\u2550" * WIDTH + "\u255d" + RESET
        print(top)
        print(box_line(f"{BOLD}{RED}fsociety{RESET} {DIM}>{RESET} {BLUE}{label}{RESET}"))
        print(bot)
        run_module_with_logo(fn)
        pause()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{DIM}Interrumpido por el usuario.{RESET}")
    except Exception as e:
        print(f"\n{RED}Ocurrio un error inesperado: {e}{RESET}")
        print(f"{DIM}Si el error persiste, escribe a {CONTACT_EMAIL} describiendo que estabas haciendo.{RESET}")
