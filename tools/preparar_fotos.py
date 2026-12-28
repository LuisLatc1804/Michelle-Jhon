#!/usr/bin/env python3
"""Prepara tus fotos para la carta.

1) Galería: toma las imágenes de una carpeta, las recorta en vertical (4:5),
   las redimensiona a 900x1125 y las guarda como assets/fotos/foto1.jpg, ...
2) Encabezado de la carta (opcional): recorta una foto a 3:4, la redimensiona
   a 1200x1600 y la guarda como assets/fotos/encabezado.jpg.

Uso:
  python3 tools/preparar_fotos.py ~/Pictures/mis-fotos
  python3 tools/preparar_fotos.py ~/Pictures/mis-fotos --max 6
  python3 tools/preparar_fotos.py --encabezado ~/Pictures/nuestra-foto.jpg
  python3 tools/preparar_fotos.py ~/Pictures/mis-fotos --encabezado ~/Pictures/nuestra-foto.jpg
  python3 tools/preparar_fotos.py ~/Pictures/mis-fotos --salida .tmp/prueba

Formatos admitidos: .jpg .jpeg .png .webp .heic (HEIC requiere pillow-heif).
Las fotos de la galería se ordenan por nombre de archivo. Antes de reemplazar
fotos existentes se guarda una copia en assets/fotos/_respaldo/.
"""
import argparse
import os
import shutil
import sys
import time

from PIL import Image, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DESTINO = os.path.join(ROOT, 'assets', 'fotos')
EXTENSIONES = ('.jpg', '.jpeg', '.png', '.webp', '.bmp', '.tif', '.tiff')
ANCHO, ALTO = 900, 1125            # galería: proporción 4:5
ENC_ANCHO, ENC_ALTO = 1200, 1600   # encabezado: proporción 3:4


def a_rgb(im):
    """Corrige orientación EXIF y pasa a RGB (rellenando transparencias con crema)."""
    im = ImageOps.exif_transpose(im)
    if im.mode in ('RGBA', 'LA', 'P'):
        fondo = Image.new('RGB', im.size, (251, 245, 236))
        im = im.convert('RGBA')
        fondo.paste(im, mask=im.split()[3])
        return fondo
    return im.convert('RGB')


def recortar_a(im, proporcion):
    """Recorte centrado a la proporción indicada (ancho / alto)."""
    w, h = im.size
    if w / h > proporcion:
        nuevo_w = int(round(h * proporcion))
        x0 = (w - nuevo_w) // 2
        return im.crop((x0, 0, x0 + nuevo_w, h))
    nuevo_h = int(round(w / proporcion))
    y0 = (h - nuevo_h) // 2
    return im.crop((0, y0, w, y0 + nuevo_h))


def respaldar(nombres):
    carpeta = os.path.join(DESTINO, '_respaldo', time.strftime('%Y%m%d-%H%M%S'))
    copiados = 0
    for n in nombres:
        ruta = os.path.join(DESTINO, n)
        if os.path.isfile(ruta):
            os.makedirs(carpeta, exist_ok=True)
            shutil.copy2(ruta, os.path.join(carpeta, n))
            copiados += 1
    if copiados:
        print(f'Respaldo de las fotos anteriores en {os.path.relpath(carpeta, ROOT)}')


def procesar_encabezado(ruta, respaldar_antes=False):
    if not os.path.isfile(ruta):
        sys.exit(f'No existe la foto de encabezado: {ruta}')
    if respaldar_antes:
        respaldar(['encabezado.jpg'])
    with Image.open(ruta) as im:
        im = a_rgb(im)
        im = recortar_a(im, ENC_ANCHO / ENC_ALTO).resize((ENC_ANCHO, ENC_ALTO), Image.LANCZOS)
        destino = os.path.join(DESTINO, 'encabezado.jpg')
        os.makedirs(DESTINO, exist_ok=True)
        im.save(destino, 'JPEG', quality=84, optimize=True, progressive=True)
        print(f'{os.path.basename(ruta)}  ->  encabezado.jpg  ({os.path.getsize(destino) / 1024:.0f} KB)')


def procesar_galeria(origen, maximo, salida, inicio):
    if not os.path.isdir(origen):
        sys.exit(f'No existe la carpeta: {origen}')

    archivos = sorted(
        os.path.join(origen, f) for f in os.listdir(origen)
        if os.path.splitext(f)[1].lower() in EXTENSIONES and not f.startswith('.')
    )

    # soporte opcional de HEIC
    if any(f.lower().endswith('.heic') for f in os.listdir(origen)):
        try:
            import pillow_heif  # noqa: F401
            pillow_heif.register_heif_opener()
            archivos += sorted(os.path.join(origen, f) for f in os.listdir(origen)
                               if f.lower().endswith('.heic'))
        except ImportError:
            print('Aviso: hay fotos .heic (iPhone). Conviértelas a JPG o instala pillow-heif.')

    if not archivos:
        sys.exit('No encontré fotos en esa carpeta (jpg, png, webp...).')

    if len(archivos) > maximo:
        print(f'Encontré {len(archivos)} fotos; usaré las primeras {maximo} (ordena por nombre si quieres otras).')
        archivos = archivos[:maximo]
    if len(archivos) < maximo:
        print(f'Aviso: solo hay {len(archivos)} fotos; la galería tiene {maximo} espacios '
              f'(puedes quitar los sobrantes en index.html).')

    os.makedirs(salida, exist_ok=True)
    if os.path.abspath(salida) == os.path.abspath(DESTINO):
        respaldar([f'foto{inicio + i}.jpg' for i in range(len(archivos))])

    for i, ruta in enumerate(archivos):
        try:
            with Image.open(ruta) as im:
                im = a_rgb(im)
                im = recortar_a(im, ANCHO / ALTO).resize((ANCHO, ALTO), Image.LANCZOS)
                nombre = f'foto{inicio + i}.jpg'
                destino = os.path.join(salida, nombre)
                im.save(destino, 'JPEG', quality=84, optimize=True, progressive=True)
                print(f'{os.path.basename(ruta)}  ->  {nombre}  ({os.path.getsize(destino) / 1024:.0f} KB)')
        except Exception as e:
            print(f'No se pudo procesar {os.path.basename(ruta)}: {e}')


def main():
    ap = argparse.ArgumentParser(description='Prepara tus fotos para la galería (4:5) y/o el encabezado de la carta (3:4).')
    ap.add_argument('origen', nargs='?', help='Carpeta con las fotos de la galería')
    ap.add_argument('--encabezado', metavar='FOTO', help='Foto para el encabezado de la carta (se guarda como encabezado.jpg)')
    ap.add_argument('--max', type=int, default=6, help='Cuántas fotos de galería usar (por defecto 6)')
    ap.add_argument('--salida', default=DESTINO, help='Carpeta de salida de la galería (por defecto assets/fotos)')
    ap.add_argument('--inicio', type=int, default=1, help='Número de la primera foto de galería (por defecto 1)')
    args = ap.parse_args()

    if not args.origen and not args.encabezado:
        ap.error('indica una carpeta de fotos para la galería, --encabezado FOTO, o ambos.')

    if args.encabezado:
        procesar_encabezado(args.encabezado, respaldar_antes=(os.path.abspath(args.salida) == os.path.abspath(DESTINO)))

    if args.origen:
        procesar_galeria(args.origen, args.max, args.salida, args.inicio)

    print('\nListo. Abre index.html y revisa la carta (recarga con Ctrl + F5).')


if __name__ == '__main__':
    main()
