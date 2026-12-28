#!/usr/bin/env python3
"""Genera la tarjeta con QR aparte, como imagen JPG lista para compartir o imprimir.

Hace todo el proceso:
  1) Lee "urlPublica" de js/config.js y regenera el QR (assets/qr.svg y assets/qr.png).
  2) Renderiza qr.html a PDF tamaño A6 con Chrome/Chromium/Brave en modo headless.
  3) Convierte el PDF a JPG de alta resolución (1240 x 1748 px, ≈300 ppp) en
     tarjeta-qr.jpg (en la raíz del proyecto).

Requisitos: qrencode, Google Chrome / Chromium / Brave y pdftoppm (poppler-utils).
Uso: python3 tools/generar_tarjeta.py
"""
import glob
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import generar_qr  # noqa: E402

QR_HTML = os.path.join(ROOT, 'qr.html')
SALIDA = os.path.join(ROOT, 'tarjeta-qr.jpg')
ANCHO, ALTO = 1240, 1748  # 105 x 148 mm a 300 ppp


def buscar_navegador():
    candidatos = [os.environ.get('CHROME_BIN')]
    for nombre in ('google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser',
                   'brave-browser', 'brave', 'microsoft-edge'):
        candidatos.append(shutil.which(nombre))
    patrones = [
        os.path.expanduser('~/.cache/puppeteer/chrome/*/chrome-linux64/chrome'),
        os.path.expanduser('~/.cache/ms-playwright/chromium-*/chrome-linux/chrome'),
        os.path.expanduser('~/.cache/ms-playwright/chromium-*/chrome-linux64/chrome'),
    ]
    for patron in patrones:
        candidatos.extend(sorted(glob.glob(patron), reverse=True))
    for c in candidatos:
        if c and os.path.isfile(c) and os.access(c, os.X_OK):
            return c
    return None


def main():
    # 1) QR actualizado según js/config.js
    generar_qr.main()

    # 2) comprobar herramientas
    chrome = buscar_navegador()
    if not chrome:
        sys.exit('No encontré Chrome, Chromium ni Brave. Instálalo o define CHROME_BIN=/ruta/al/navegador')
    pdftoppm = shutil.which('pdftoppm')
    if not pdftoppm:
        sys.exit('Falta "pdftoppm" (paquete poppler-utils). Instálalo con: '
                 'sudo dnf install poppler-utils  /  sudo apt install poppler-utils')

    tmp = tempfile.mkdtemp(prefix='tarjeta-qr-')
    try:
        pdf = os.path.join(tmp, 'tarjeta.pdf')
        url_local = 'file://' + QR_HTML
        subprocess.run([
            chrome, '--headless=new', '--no-sandbox', '--disable-gpu',
            '--no-pdf-header-footer', '--virtual-time-budget=4000',
            f'--print-to-pdf={pdf}', url_local
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if not os.path.isfile(pdf):
            sys.exit('Chrome no generó el PDF de la tarjeta.')

        # 3) PDF -> JPG a 300 ppp (A6 ≈ 1240 x 1748 px)
        prefijo = os.path.join(tmp, 'tarjeta')
        subprocess.run([
            pdftoppm, '-jpeg', '-jpegopt', 'quality=92', '-r', '300',
            '-singlefile', pdf, prefijo
        ], check=True)
        jpg_tmp = prefijo + '.jpg'

        # ajuste fino al tamaño exacto (por el redondeo de puntos del PDF)
        try:
            from PIL import Image
            with Image.open(jpg_tmp) as im:
                im = im.convert('RGB')
                if im.size != (ANCHO, ALTO):
                    im = im.resize((ANCHO, ALTO), Image.LANCZOS)
                im.save(SALIDA, 'JPEG', quality=92, optimize=True, progressive=True)
        except ImportError:
            shutil.copy2(jpg_tmp, SALIDA)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print(f'OK -> tarjeta-qr.jpg ({os.path.getsize(SALIDA) / 1024:.0f} KB, {ANCHO} x {ALTO} px)')


if __name__ == '__main__':
    main()
