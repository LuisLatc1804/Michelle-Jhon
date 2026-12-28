# Carta digital de cumpleaños · Guía rápida

Carta web con sobre que se abre, pastel para soplar las velas, carta, galería
de fotos, línea del tiempo, tarjetas de «razones», próximos capítulos (a
futuro), cupón de regalo («Válido para una escapada») y música de fondo. Estilo
cálido minimal (crema y terracota), pensada primero para celular. Hecha para
Michelle.

La tarjeta con el código QR va **aparte**, como imagen **`tarjeta-qr.jpg`**
(alta resolución, lista para compartir o imprimir), y ya no aparece dentro de
la página de la carta.

**Publicada en:** https://michelle-and-jhon.luist140503.workers.dev ·
**Repositorio:** https://github.com/LuisLatc1804/Michelle-Jhon ·
**GitHub Pages:** https://luislatc1804.github.io/Michelle-Jhon/

---

## 1. Estructura del proyecto (archivos separados)

```
carta-digital/
├── index.html              ← La carta (aquí se editan textos, fotos y razones)
├── tarjeta-qr.jpg          ← Tarjeta con QR aparte (1240 × 1748 px, A6 a 300 ppp)
├── qr.html                 ← Fuente editable de la tarjeta (para imprimir o exportar)
├── css/
│   ├── estilos.css         ← Todos los estilos de la carta
│   └── qr.css              ← Estilos de la tarjeta con QR (incluye impresión A6)
├── js/
│   ├── config.js           ← Nombre, firma, enlace público y volumen (edita aquí)
│   ├── app.js              ← Sobre, música, visor de fotos, animaciones…
│   └── qr.js               ← Rellena y escala la tarjeta con QR
├── assets/
│   ├── fonts.css + fonts/  ← Tipografías locales (no depende de internet)
│   ├── fotos/encabezado.jpg ← Foto de encabezado de la carta (3:4, 1200 × 1600 px)
│   ├── fotos/foto1.jpg … foto6.jpg   ← Tus fotos de la galería (4:5, 900 × 1125 px)
│   ├── musica.mp3          ← Música de fondo: «Luna de Miel» — Elena Rose, Rawayana
│   ├── qr.svg / qr.png     ← QR generado (lo usa qr.html y la tarjeta)
├── tools/                  ← Scripts opcionales de apoyo (no se publican)
│   ├── generar_tarjeta.py  ← Regenera el QR y exporta tarjeta-qr.jpg
│   ├── generar_qr.py       ← Solo regenera assets/qr.svg y assets/qr.png
│   ├── preparar_fotos.py   ← Recorta tus fotos: galería 4:5 y encabezado 3:4
│   ├── make_music.py       ← Recrea la melodía original de fondo
│   └── make_fotos.py       ← Recrea las ilustraciones de ejemplo
└── GUIA.md
```

No hay que compilar nada: el sitio son estos archivos tal cual.

---

## 2. Verla ahora

Abre `index.html` con doble clic en el navegador (Chrome, Brave, Firefox, Edge).
Para probarla en el celular antes de publicar:

```bash
cd carta-digital
python3 -m http.server 8000
# luego abre http://IP-DE-TU-PC:8000 en el celular (misma red WiFi)
```

Atajos útiles para probar:

- `index.html?abierta=1` → entra directo a la carta, sin el sobre.
- `index.html?still=1` → sin animaciones (para capturas).

---

## 3. Personalizarla

### 3.1 Nombre, firma, enlace y volumen → `js/config.js`

```js
window.CARTA_CONFIG = {
  nombre: "Michelle",    // "Para Michelle" (vacío = "Para ti")
  firma: "Jhonjairo",    // aparece en la carta, el pie y la tarjeta QR
  urlPublica: "https://michelle-and-jhon.luist140503.workers.dev",  // solo para el QR
  cancion: "Luna de Miel — Elena Rose, Rawayana",
  volumen: 0.55          // 0 a 1
};
```

Con `nombre` se personaliza automáticamente el «Para Michelle» de la portada,
la cartita que sale del sobre y la barra superior (atributo `data-para`), el
título de la pestaña y la tarjeta con QR. El saludo de la carta («Para mi negra
Hermosa») es texto libre y se edita directamente en `index.html`.
`urlPublica` solo se usa para generar el QR y la tarjeta (`tarjeta-qr.jpg` /
`qr.html`).

### 3.2 Texto de la carta → `index.html`

Busca el comentario `<!-- ---------- CARTA (foto de encabezado + escrito) ---------- -->`.
La carta empieza con la foto `assets/fotos/encabezado.jpg` como encabezado:
se degrada hacia el color del papel y ahí empieza el escrito. La carta está
personalizada para Michelle:

- Línea inicial con emojis: `<p class="hoja-fecha">…</p>` (los emojis van dentro
  de `<span class="emojis">` para que se vean juntos).
- Saludo: `<h2 class="hoja-saludo">Para mi negra Hermosa</h2>`.
- Párrafos: cada uno es un `<p class="hoja-texto">…</p>`; edítalos, agrega o
  quita los que quieras. Los emojis dentro del texto se ven solos con la fuente
  de emojis del celular.
- La firma («Con todo mi amor,» + nombre) se cambia en `js/config.js`
  (`firma`) y aparece igual en la carta y el pie.

Si quieres ajustar el degradado de la foto, edita `.hoja-foto::after` en
`css/estilos.css` (los porcentajes marcan dónde empieza y termina el fundido);
el texto se monta sobre el final del degradado con `.hoja-cuerpo` (`margin-top`).

### 3.3 Fotos: encabezado, galería y pies de foto → `assets/fotos/` e `index.html`

**Foto de encabezado (la que va arriba de la carta):**

- Reemplaza `assets/fotos/encabezado.jpg` por tu foto (vertical, proporción
  3:4; ideal 1200 × 1600 px) y cambia el texto `alt` en `index.html`.
- O usa el script, que la recorta a 3:4 y la optimiza sola:

  ```bash
  python3 tools/preparar_fotos.py --encabezado ~/Pictures/nuestra-foto.jpg
  ```

- En `css/estilos.css`, `.hoja-foto img` tiene `object-position: 50% 30%`:
  cámbialo (por ejemplo `50% 20%` o `50% 40%`) si quieres mover el encuadre
  vertical de la foto dentro del encabezado.

**Galería de fotos:**

1. Reemplaza `foto1.jpg` … `foto6.jpg` por tus fotos (mismo nombre), o usa:

   ```bash
   python3 tools/preparar_fotos.py ~/Pictures/mis-fotos --max 6
   ```

   El script las recorta en vertical (4:5) a 900 × 1125 px y guarda un respaldo
   de las anteriores en `assets/fotos/_respaldo/`. Lo ideal es que las fotos ya
   sean verticales u horizontales centradas; el recorte es centrado.
2. En `index.html`, sección `GALERÍA`, cambia el pie de cada foto (dentro de
   `<span class="polaroid-pie">…</span>`) y el `alt` de la imagen.
3. Si quieres más o menos de 6 fotos: copia/pega un bloque `<button class="polaroid">…</button>`
   completo (o borra los sobrantes). El visor y el contador se adaptan solos.
   Para fotos grandes, cambia también `width="900" height="1125"` en el `<img>`.

### 3.4 Línea del tiempo → `index.html`

Sección `LÍNEA DEL TIEMPO`. Cada momento es un `<li class="linea-item">…</li>`.
Edita el título (`linea-titulo`) y el texto (`linea-texto`). El número del
círculo (`linea-punto`) es texto: cámbialo si agregas o quitas momentos.
El último momento lleva el corazón; si mueves cuál es el último, pasa la clase
`linea-punto-final` y el `<svg>` del corazón a ese elemento.

### 3.5 Razones → `index.html`

Sección `RAZONES`. Cada tarjeta es un `<button class="razon">` con dos caras:

- `razon-frente`: el número (`razon-num`) y el texto «Toca para ver».
- `razon-reverso`: número, título (`razon-titulo`) y detalle (`razon-detalle`).

Para agregar una razón, duplica un bloque `<button class="razon">…</button>`
completo y cambia los dos números y el texto. Se acomodan solas en 2 columnas
(celular) o 4 (escritorio).

### 3.6 Música → `assets/musica.mp3`

- La carta suena con **«Luna de Miel» — Elena Rose, Rawayana** (3:35, en bucle),
  que es el archivo `assets/musica.mp3`. El nombre que aparece al pasar el
  cursor por el botón de música se configura en `cancion` (`js/config.js`).
- Para cambiarla: reemplaza `assets/musica.mp3` por tu archivo (mismo nombre,
  MP3) y actualiza `cancion` en `js/config.js`. Si usas otro nombre de archivo,
  cambia la ruta en el `<audio id="musica" src="…">` al final de `index.html`.
- El navegador no permite reproducir sonido sin interacción: la música arranca
  al tocar el sobre. Si aun así no suena, aparece abajo «Toca para activar la
  música» y el botón de nota arriba a la derecha sirve para activar/pausar.
- `tools/make_music.py` sigue disponible por si algún día quieres volver a la
  melodía original de caja de música que venía de ejemplo (ojo: sobrescribe
  `assets/musica.mp3`).

### 3.7 Pastel: soplar las velas → `index.html`, `css/estilos.css`, `js/app.js`

En el inicio (hero), el pastel es un botón: al tocarlo se apaga la vela, sale
una bocanada de humo, saltan pétalos y corazones y la pista cambia de «Sopla
las velas» a «¡Deseo pedido!». Si lo tocas otra vez, las velas se vuelven a
encender.

- Textos de la pista y etiquetas accesibles: función `pintarVelas` en `js/app.js`.
- Llama, humo y pétalos: `.llama`, `.humo` y `.estallido` en `css/estilos.css`.
- El pastel está dibujado en línea dentro del `<button id="btnVelas">` en
  `index.html`, por si quieres cambiarle el color o la forma.

### 3.8 Próximos capítulos (a futuro) → `index.html`

Después de las razones está la sección `PRÓXIMOS CAPÍTULOS` con los tres
planes a futuro: **Más viajes juntos**, **Un hogar propio** y **Nuestro propio
negocio**. Cada uno es un `<li class="futuro-item">` con su número, icono
(`#i-viaje`, `#i-hogar`, `#i-negocio`), título y texto: edítalos, agrega o
quita items libremente (en celular se apilan y en escritorio van en 3 columnas).
Los iconos están en el bloque de símbolos SVG al inicio de `index.html`.

### 3.9 Cupón de regalo → `index.html`, `css/estilos.css`, `js/app.js`

Después de los próximos capítulos está la sección `CUPÓN DE REGALO`: un
ticket con talón («Escapada para dos») cuyo título es **«Válido para una
escapada»**, con los datos «Para: Michelle», «De parte de: Jhonjairo» y
«Válido para: 1 escapada».

- Al tocar **«Canjear cupón»** se estampa «¡Canjeado!» sobre el ticket, cae
  confeti y aparece el mensaje «¡Cupón canjeado! Ahora solo falta que elijas
  el destino.». Si se vuelve a tocar, se deshace (por si quieres probarlo).
- Para cambiar textos o datos: edita el bloque `<!-- ---------- CUPÓN DE REGALO ---------- -->`
  en `index.html` (título, descripción y `<dl class="cupon-datos">`).
- Estilos: sección `.cupon` en `css/estilos.css`. Lógica: sección «CUPÓN DE
  REGALO» en `js/app.js`.

---

## 4. Tarjeta con QR aparte → `tarjeta-qr.jpg`

La tarjeta («Para Michelle · escanea y abre tu carta») vive fuera de la página, como
imagen JPG de **1240 × 1748 px** (tamaño A6, 10,5 × 14,8 cm a 300 ppp).
Puedes enviarla por WhatsApp, ponerla de portada o imprimirla como regalo.

1. Edita `urlPublica` en `js/config.js` con tu enlace real (el mismo donde
   publiques la carta; ver punto 5).
2. Ejecuta:

   ```bash
   python3 tools/generar_tarjeta.py
   ```

   El script lee la URL, regenera el QR (`assets/qr.svg` y `assets/qr.png`),
   renderiza `qr.html` y guarda **`tarjeta-qr.jpg`** en la raíz.
   Requiere: `qrencode`, Chrome/Chromium/Brave y `pdftoppm` (poppler-utils).
   Si quieres cambiar el diseño de la tarjeta, edita `qr.html` y `css/qr.css`
   (textos, firma y nombre salen de `js/config.js`).
3. Para imprimir puedes:
   - imprimir directamente `tarjeta-qr.jpg` en tamaño **10 × 15 cm (o A6) sin bordes**, o
   - abrir `qr.html` → botón **Imprimir tarjeta** (Ctrl/⌘ + P) → papel **A6, sin márgenes**,
     activando **«Gráficos de fondo»**.
4. Antes de imprimir o enviar, pruébalo con la cámara del celular.

> También existe `tools/generar_qr.py` si solo quieres regenerar el QR
> (`assets/qr.svg` / `assets/qr.png`), sin exportar el JPG.

---

## 5. Publicarla y compartir el enlace

Para que la carta funcione solo hace falta subir:

```
index.html · css/ · js/ · assets/
```

(`qr.html`, `tarjeta-qr.jpg`, `tools/` y `GUIA.md` no son necesarios para la
carta; súbelos solo si quieres que la tarjeta también esté en línea.)

### Opción A · GitHub Pages (la que ya usas)

1. Crea un repositorio, por ejemplo `carta-digital`.
2. Sube `index.html`, las carpetas `css/`, `js/` y `assets/` (puedes
   arrastrarlas en la web de GitHub: *Add file → Upload files*).
3. En el repo: **Settings → Pages → Build and deployment → Source:
   Deploy from a branch → `main` / `(root)` → Save**.
4. En 1–2 minutos estará en
   `https://USUARIO.github.io/carta-digital/` (si el repo se llama
   `USUARIO.github.io`, la URL es `https://USUARIO.github.io/`).
5. Copia esa URL en `urlPublica` (`js/config.js`), ejecuta
   `python3 tools/generar_tarjeta.py` y vuelve a subir `js/config.js`
   (y `assets/qr.svg` si quieres mantener `qr.html` al día). El nuevo
   `tarjeta-qr.jpg` se comparte o imprime aparte.
6. Comparte la carta por WhatsApp (solo el link en su propia línea para que
   salga la vista previa). Recomienda abrirla con volumen.

### Opción B · Cloudflare Pages / Netlify Drop

Arrastra la carpeta del proyecto (o solo `index.html`, `css/`, `js/`,
`assets/`) a Cloudflare Pages o Netlify Drop. Te dan un enlace HTTPS al
instante; úsalo en `urlPublica` y ejecuta `python3 tools/generar_tarjeta.py`
igual que en la opción A.

> La página lleva `noindex, nofollow` para que no aparezca en buscadores.

---

## 6. Detalles que quizá quieras tocar

- **Colores:** variables al inicio de `css/estilos.css` (`--terra`, `--crema`,
  `--cacao`…).
- **Barra de scroll oculta:** al inicio de `css/estilos.css`
  (`html::-webkit-scrollbar` y `scrollbar-width: none`). La página se sigue
  desplazando normal; si algún día quieres volver a mostrar la barra, borra
  esas tres reglas. La barra fina de arriba (`.progreso`) indica el avance de
  la lectura.
- **Texto de la portada:** «Para ti», «Toca el sobre para abrir tu carta»,
  «Con música · sube el volumen» están en `index.html`, dentro de `#portada`.
- **Hero:** «Hoy es tu día», «Feliz cumpleaños», la frase y «Desliza» están en
  `index.html`, sección `HERO`.
- **Duración de la animación del sobre:** tiempos en `js/app.js`
  (`1100`, `1500`, `2200` ms) y en `css/estilos.css` (`.sobre-solapa`,
  `.sobre-carta`, `.sello`).
- **Firma del pie:** el pie usa `data-firma` (se rellena desde `js/config.js`).
- **Nombre («Para Michelle»):** se rellena solo desde `js/config.js`
  (`nombre`); si algún día lo cambias o lo dejas vacío, vuelve a «Para ti».
- **Tarjeta con QR:** diseño en `qr.html` + `css/qr.css`; al terminar ejecuta
  `python3 tools/generar_tarjeta.py` para actualizar `tarjeta-qr.jpg`.

---

## 7. Solución de problemas

| Problema | Causa / solución |
| --- | --- |
| No suena la música | El navegador bloquea el autoplay: toca el sobre, el botón de nota o la píldora «Toca para activar la música». En iPhone revisa que el interruptor de silencio esté desactivado y sube el volumen. |
| Cambié una foto y no se ve | Revisa el nombre exacto (`foto1.jpg`, extensión en minúsculas) y recarga forzado (Ctrl + F5). |
| El QR no abre la carta | Debe apuntar a la URL publicada; edita `urlPublica` en `js/config.js` y ejecuta `python3 tools/generar_tarjeta.py` para regenerar `tarjeta-qr.jpg` (y `assets/qr.svg`). |
| `generar_tarjeta.py` falla | Revisa que estén instalados `qrencode`, Chrome/Chromium/Brave y `pdftoppm` (poppler-utils). Si el navegador está en una ruta rara: `CHROME_BIN=/ruta/al/navegador python3 tools/generar_tarjeta.py`. |
| La tarjeta impresa sale con márgenes blancos | Imprime `tarjeta-qr.jpg` en 10 × 15 cm / A6 «sin bordes», o usa `qr.html` con papel A6, márgenes «Ninguno» y «Gráficos de fondo». |
| Quiero probar sin el sobre | Abre `index.html?abierta=1`. |
| La carta se ve rara en una captura | Usa `index.html?still=1` para desactivar animaciones. |

---

## 8. Créditos

- Tipografías: Playfair Display, Cormorant Garamond, Great Vibes y Jost
  (Google Fonts, licencia SIL Open Font License), incluidas localmente.
- Música de fondo: «Luna de Miel» — Elena Rose, Rawayana (MP3 aportado por el
  autor del proyecto; los derechos son de sus artistas y sello).
- Ilustraciones de ejemplo y melodía alternativa: generadas para este proyecto
  (`tools/make_fotos.py`, `tools/make_music.py`).
