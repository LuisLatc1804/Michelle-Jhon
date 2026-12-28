/* =====================================================================
   TARJETA CON QR · rellena los datos desde js/config.js y la escala en pantalla
   ===================================================================== */
(function () {
  'use strict';

  var cfg = Object.assign({
    nombre: '',
    firma: 'Tu nombre',
    urlPublica: ''
  }, window.CARTA_CONFIG || {});

  function $(sel) { return document.querySelector(sel); }

  var nombre = String(cfg.nombre || '').trim();
  var firma = String(cfg.firma || '').trim() || 'Tu nombre';
  var url = String(cfg.urlPublica || '').trim();

  $('#qrPara').textContent = nombre ? 'Para ' + nombre : 'Para ti';
  $('#qrFirma').textContent = firma;
  if (url) $('#qrUrl').textContent = url.replace(/^https?:\/\//i, '').replace(/\/+$/, '');
  document.title = nombre ? 'Tarjeta con QR · Para ' + nombre : 'Tarjeta con QR · Para imprimir';

  var btn = $('#btnImprimir');
  if (btn) btn.addEventListener('click', function () { window.print(); });

  /* escala la tarjeta (105 mm de ancho) para que quepa en pantallas pequeñas */
  var escenario = $('#escenario');
  var tarjeta = $('#tarjeta');
  function ajustar() {
    if (!escenario || !tarjeta) return;
    var disponible = escenario.clientWidth - 24;
    var anchoTarjeta = tarjeta.offsetWidth; /* 105 mm en px */
    var s = Math.min(1, disponible / anchoTarjeta);
    tarjeta.style.setProperty('--escala', s.toFixed(4));
    /* como la tarjeta está escalada desde arriba, ajustamos el alto del escenario */
    escenario.style.height = Math.ceil(tarjeta.offsetHeight * s) + 'px';
  }
  window.addEventListener('resize', ajustar);
  window.addEventListener('beforeprint', function () {
    tarjeta.style.removeProperty('--escala');
    escenario.style.height = 'auto';
  });
  window.addEventListener('afterprint', ajustar);
  ajustar();
})();
