/* =====================================================================
   CONFIGURACIÓN DE LA CARTA
   Edita solo este archivo para cambiar el nombre, la firma y el enlace.
   El texto de la carta, las fotos, la línea del tiempo y las razones
   están en index.html (cada bloque tiene un comentario que lo indica).
   ===================================================================== */
window.CARTA_CONFIG = {
  /* Nombre de quien cumple: se muestra en "Para Michelle" (portada, cartita,
     barra superior, saludo de la carta y tarjeta QR). Vacío ("") = "Para ti". */
  nombre: "Michelle",

  /* Cómo firmas la carta (aparece en la carta, el pie y la tarjeta QR). */
  firma: "Jhonjairo",

  /* Enlace público donde publicarás la carta (se usa para el código QR
     de la tarjeta aparte, tarjeta-qr.jpg, y de qr.html).
     Cuando publiques, cámbialo por tu URL real y ejecuta:
         python3 tools/generar_tarjeta.py                                 */
  urlPublica: "https://michelle-and-jhon.luist140503.workers.dev",

  /* Canción de fondo (solo es el nombre que se muestra al pasar el cursor
     sobre el botón de música). El archivo está en assets/musica.mp3. */
  cancion: "Luna de Miel — Elena Rose, Rawayana",

  /* Volumen de la música de fondo, de 0 a 1. */
  volumen: 0.55
};
