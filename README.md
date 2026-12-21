<div align="center">

```text
███████╗███████╗ ██████╗  ██████╗ ██╗███████╗████████╗██╗   ██╗
██╔════╝██╔════╝██╔═══██╗/██████╔╝██║██╔════╝╚══██╔══╝╚██╗ ██╔╝
█████╗  ███████╗██║   ██║██╔════╝ ██║█████╗     ██║    ╚████╔╝
██╔══╝  ╚════██║██║   ██║██║      ██║██╔══╝     ██║     ╚██╔╝
██║     ███████║╚██████╔╝╚██████╗ ██║██║        ██║      ██║
╚═╝     ╚══════╝ ╚═════╝  ╚═════╝ ╚═╝╚═╝        ╚═╝      ╚═╝
```

# `fsociety` — OSINT & Security Toolkit

**Terminal-based information gathering and security utilities for Termux and Kali Linux.**

[![Platform](https://img.shields.io/badge/platform-Termux%20%7C%20Kali%20Linux-111111?style=for-the-badge)](https://termux.dev/)
[![Python](https://img.shields.io/badge/Python-3.10%2B-00ff99?style=for-the-badge)](https://python.org/)
[![License](https://img.shields.io/badge/license-MIT-00ff99?style=for-the-badge)](LICENSE)

> `[ SYSTEM STATUS: ONLINE ]` — Reconocimiento, análisis y utilidades OSINT desde una interfaz CLI.

</div>

## Características

El proyecto reúne módulos de consulta y análisis como:

- **Teléfono:** metadatos de numeración, país/región, tipo de línea y datos públicos disponibles.
- **IP y red:** información pública de IP, resolución DNS y datos básicos de red.
- **Dominio:** WHOIS, certificados públicos, subdominios y cabeceras HTTP.
- **Reconocimiento:** consultas combinadas y búsqueda de usernames en plataformas.
- **Email:** análisis de formato y metadatos técnicos disponibles; no revela automáticamente al titular.
- **Archivos:** extracción de EXIF y análisis de metadatos en archivos compatibles.
- **Auditoría local:** comprobaciones de contraseñas y análisis de hashes con wordlists locales.
- **Herramientas auxiliares:** utilidades de red, diagnóstico y reportes locales.

La disponibilidad de cada función depende de la conexión, las APIs/servicios consultados y las herramientas opcionales instaladas. Los resultados pueden ser incompletos o aproximados.

## Requisitos

- Python **3.10 o superior**
- Git
- Conexión a Internet para consultas OSINT remotas
- Termux actualizado o Kali Linux/Debian/Ubuntu
- Algunas funciones avanzadas requieren utilidades opcionales como `nmap`, `whois`, `exiftool`, `ffprobe`, `tesseract` o `pdftotext`

El script principal utiliza módulos de la biblioteca estándar de Python; `requirements.txt` se mantiene para dependencias futuras.

## Instalación rápida

### Termux

```bash
git clone https://github.com/fsociety40444-dot/FSOCIETY-LEGI-N.git
cd FSOCIETY-LEGI-N
chmod +x install.sh
./install.sh
```

### Kali Linux

```bash
sudo apt update
sudo apt install -y git python3 python3-pip
git clone https://github.com/YOUR_USERNAME/fsociety-osint.git
cd fsociety-osint
chmod +x install.sh
./install.sh
python3 fsociety.py
```

> Cambia `YOUR_USERNAME` por el nombre de tu usuario de GitHub y confirma el nombre del repositorio antes de publicar.

## Instalador automático

El instalador `install.sh` detecta Termux o sistemas Debian/Kali/Ubuntu, instala Python y Git si faltan, instala herramientas opcionales disponibles y prepara el proyecto. No necesita root en Termux; en Linux puede solicitar `sudo` para instalar paquetes del sistema.

También puedes ejecutar el script directamente:

```bash
python fsociety.py
```

## Actualizar

Desde la carpeta del proyecto:

```bash
git pull --ff-only
```

Si aparecen cambios en dependencias:

```bash
python -m pip install -r requirements.txt
```

## Estructura

```text
fsociety-osint/
├── fsociety.py       # Aplicación principal
├── install.sh        # Instalador para Termux y Kali/Debian/Ubuntu
├── requirements.txt  # Dependencias Python
├── README.md         # Documentación
├── LICENSE           # Licencia MIT
├── .gitignore        # Archivos locales y datos sensibles excluidos
└── reports/          # Reportes locales (no versionados)
```

## Preparación para futuras versiones

Recomendaciones para mantener el proyecto:

1. Usa etiquetas de versión (`v3.0.0`, `v3.1.0`, `v3.1.1`) y un registro `CHANGELOG.md`.
2. Mantén `main` estable y desarrolla cambios en ramas (`feature/...`).
3. Antes de publicar, ejecuta `python -m py_compile fsociety.py` y prueba en Termux y Kali.
4. No subas reportes, capturas con datos personales, wordlists, tokens, claves API ni credenciales.
5. Añade pruebas automáticas cuando los módulos se separen en funciones importables.
6. Documenta módulos nuevos con descripción, requisitos externos, límites y ejemplos.
7. Revisa los permisos, límites de uso y términos de cada servicio consultado.

### Flujo de publicación recomendado

```bash
git status
git add README.md install.sh requirements.txt LICENSE .gitignore fsociety.py
git commit -m "Prepare v3.0.0 project release"
git tag -a v3.0.0 -m "fsociety OSINT Toolkit v3.0.0"
git push origin main
git push origin v3.0.0
```

## Uso responsable

Utiliza esta herramienta para investigación legítima, auditorías propias, aprendizaje y sistemas donde tengas autorización. Respeta la privacidad, las leyes locales, los términos de los servicios y los límites de consulta. No uses sus resultados como prueba definitiva de identidad, ubicación o titularidad.

**Limitaciones:** OSINT no garantiza datos exactos ni actuales. La geolocalización de IP suele ser aproximada; los metadatos de un número no identifican por sí solos a su propietario ni su ubicación física.

## Contribuciones

Issues y pull requests son bienvenidos. Describe el problema, los pasos para reproducirlo, el entorno (Termux/Kali) y el resultado esperado. Evita adjuntar información privada.

Comando global (Termux)

Ejecuta los siguientes comandos para instalar el acceso global:

mkdir -p ~/.local/bin

cat > ~/.local/bin/fsoecity404 <<'EOF'
#!/data/data/com.termux/files/usr/bin/bash
cd "$HOME/FSOCIETY-LEGI-N" || exit 1
exec python3 fsociety.py "$@"
EOF

chmod +x ~/.local/bin/fsoecity404

echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc

Ejecutar desde cualquier carpeta

fsoecity404

Actualizar herramienta

cd ~/FSOCIETY-LEGI-N
git pull

---

<div align="center">

`[ fsociety // KNOWLEDGE IS POWER // v3.x ]`

</div>
