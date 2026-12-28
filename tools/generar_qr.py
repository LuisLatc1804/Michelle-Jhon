#!/usr/bin/env python3
"""Genera el código QR de la carta a partir de la URL de js/config.js.

Salidas:
  assets/qr.svg  -> se usa en qr.html (y en tarjeta-qr.jpg al generar la tarjeta)
  assets/qr.png  -> copia en PNG (por si quieres compartirlo suelto)

Para regenerar el QR y además exportar la tarjeta a JPG usa:
  python3 tools/generar_tarjeta.py

Uso:
  1) Edita "urlPublica" en js/config.js con tu enlace real.
  2) python3 tools/generar_qr.py
"""
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG = os.path.join(ROOT, 'js', 'config.js')
SVG = os.path.join(ROOT, 'assets', 'qr.svg')
PNG = os.path.join(ROOT, 'assets', 'qr.png')

COLOR_OSCURO = '3F2A20'   # cacao
COLOR_CLARO = 'FFFDF8'    # papel


def leer_url():
    texto = open(CONFIG, encoding='utf-8').read()
    # quita comentarios de bloque y de línea para no confundir ejemplos
    texto_limpio = re.sub(r'/\*.*?\*/', '', texto, flags=re.S)
    texto_limpio = re.sub(r'^\s*//.*$', '', texto_limpio, flags=re.M)
    m = re.search(r'urlPublica\s*:\s*["\']([^"\']+)["\']', texto_limpio)
    if not m or not m.group(1).strip():
        sys.exit('No se encontró "urlPublica" en js/config.js')
    return m.group(1).strip()


def main():
    if not shutil.which('qrencode'):
        sys.exit('Falta el programa "qrencode". Instálalo con: sudo dnf install qrencode  '
                 '(o sudo apt install qrencode)')

    url = leer_url()
    print(f'URL para el QR: {url}')

    subprocess.run([
        'qrencode', '-l', 'M', '-m', '4', '-s', '12', '--svg-path',
        f'--foreground={COLOR_OSCURO}', f'--background={COLOR_CLARO}',
        '-t', 'SVG', '-o', SVG, url
    ], check=True)
    subprocess.run([
        'qrencode', '-l', 'M', '-m', '4', '-s', '16',
        f'--foreground={COLOR_OSCURO}', f'--background={COLOR_CLARO}',
        '-t', 'PNG', '-o', PNG, url
    ], check=True)

    print(f'OK -> {os.path.relpath(SVG, ROOT)} ({os.path.getsize(SVG) / 1024:.1f} KB)')
    print(f'OK -> {os.path.relpath(PNG, ROOT)} ({os.path.getsize(PNG) / 1024:.1f} KB)')
    print('Prueba el QR con la cámara del celular antes de imprimirlo.')


if __name__ == '__main__':
    main()
