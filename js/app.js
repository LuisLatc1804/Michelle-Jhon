/* =====================================================================
   CARTA DIGITAL · lógica de la página
   (sobre que se abre, música, visor de fotos, tarjetas y animaciones)
   ===================================================================== */
(function () {
  'use strict';

  var cfg = Object.assign({
    nombre: '',
    firma: 'Tu nombre',
    cancion: '',
    volumen: 0.55
  }, window.CARTA_CONFIG || {});

  function $(sel, ctx) { return (ctx || document).querySelector(sel); }
  function $$(sel, ctx) { return Array.prototype.slice.call((ctx || document).querySelectorAll(sel)); }

  var params = new URLSearchParams(location.search);
  var QUIETO = params.has('still');    /* ?still=1 -> sin animaciones (capturas / pruebas) */
  var SALTAR = params.has('abierta') || QUIETO; /* ?abierta=1 -> entra directo a la carta */
  var reduce = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  var animar = !QUIETO && !reduce;

  if (QUIETO) document.documentElement.classList.add('quieto');

  /* ------------------------------------------------------------------
     SCROLL: al abrir el sobre siempre empezamos por el inicio de la carta
     (evita que el navegador restaure el scroll de una visita anterior)
     ------------------------------------------------------------------ */
  if ('scrollRestoration' in history) history.scrollRestoration = 'manual';

  function irAlInicio() {
    var raiz = document.documentElement;
    var anterior = raiz.style.scrollBehavior;
    raiz.style.scrollBehavior = 'auto';
    window.scrollTo(0, 0);
    raiz.scrollTop = 0;
    if (document.body) document.body.scrollTop = 0;
    raiz.style.scrollBehavior = anterior;
  }

  /* si quedó un #seccion de una visita anterior, lo quitamos de la URL */
  function quitarHash() {
    if (!location.hash) return;
    try { history.replaceState(null, '', location.pathname + location.search); } catch (e) { /* file:// */ }
  }

  /* con ?abierta=1#seccion se respeta el ancla; en el resto, siempre arriba */
  if (!SALTAR || !location.hash) irAlInicio();
  window.addEventListener('load', function () { if (!abierta) irAlInicio(); });
  window.addEventListener('pageshow', function () { if (!abierta) irAlInicio(); });

  /* ------------------------------------------------------------------
     CONFIGURACIÓN -> PÁGINA
     ------------------------------------------------------------------ */
  var nombre = String(cfg.nombre || '').trim();
  var firma = String(cfg.firma || '').trim() || 'Tu nombre';
  var cancion = String(cfg.cancion || '').trim();

  if (nombre) {
    $('#portadaPara').textContent = 'Para ' + nombre;
    /* portada del sobre, cartita interior, barra superior y saludo de la carta */
    $$('[data-para]').forEach(function (el) { el.textContent = 'Para ' + nombre; });
    $$('[data-para-saludo]').forEach(function (el) { el.textContent = 'Para ' + nombre + ','; });
    document.title = 'Feliz cumpleaños, ' + nombre + ' · Una carta para ti';
    var og = document.querySelector('meta[property="og:title"]');
    if (og) og.setAttribute('content', 'Feliz cumpleaños, ' + nombre + ' · Una carta para ti');
  }
  $$('[data-firma]').forEach(function (el) { el.textContent = firma; });

  var anioEl = $('#anio');
  if (anioEl) anioEl.textContent = String(new Date().getFullYear());

  /* ------------------------------------------------------------------
     PORTADA: SOBRE QUE SE ABRE
     ------------------------------------------------------------------ */
  var portada = $('#portada');
  var btnAbrir = $('#btnAbrir');
  var contenido = $('#contenido');
  var audio = $('#musica');
  var abierta = false;

  /* mientras el sobre está cerrado, el contenido de detrás no debe poder enfocarse */
  if (contenido && !(SALTAR || QUIETO)) contenido.setAttribute('inert', '');

  function liberarCarta() {
    document.body.classList.remove('bloqueado');
    document.body.classList.add('carta-abierta');
    if (contenido) contenido.removeAttribute('inert');
    if (!SALTAR) {
      /* la carta abre siempre desde el inicio, pase lo que pase con el scroll previo */
      quitarHash();
      irAlInicio();
      window.requestAnimationFrame(irAlInicio);
      setTimeout(irAlInicio, 60);
    }
  }

  function terminarApertura() {
    if (portada) {
      portada.classList.add('saliendo');
      portada.hidden = true;
      portada.setAttribute('aria-hidden', 'true');
    }
    liberarCarta();
  }

  function abrirPortada() {
    if (abierta) return;
    abierta = true;
    if (!SALTAR) irAlInicio();
    intentarMusica();

    if (!animar) {
      terminarApertura();
      return;
    }

    portada.classList.add('abierta');
    btnAbrir.setAttribute('aria-disabled', 'true');
    lanzarConfeti();

    /* cuando el sobre ya se abrió y la cartita está saliendo, se desvela el contenido */
    setTimeout(function () {
      liberarCarta();
    }, 1100);
    setTimeout(function () {
      portada.classList.add('saliendo');
    }, 1500);
    setTimeout(function () {
      portada.hidden = true;
      portada.setAttribute('aria-hidden', 'true');
    }, 2200);
  }

  if (btnAbrir) {
    btnAbrir.addEventListener('click', function (ev) {
      ev.preventDefault();
      abrirPortada();
    });
  }

  if (SALTAR) {
    abierta = true;
    terminarApertura();
    if (!QUIETO) intentarMusica();
  }

  /* ------------------------------------------------------------------
     MÚSICA
     ------------------------------------------------------------------ */
  var btnMusica = $('#btnMusica');
  var pistaMusica = $('#pistaMusica');
  var sonando = false;
  var intentando = false;

  function pintarMusica() {
    if (btnMusica) {
      btnMusica.classList.toggle('sonando', sonando);
      btnMusica.setAttribute('aria-pressed', sonando ? 'true' : 'false');
      var etiqueta = sonando ? 'Pausar la música' : 'Activar la música';
      btnMusica.setAttribute('aria-label', etiqueta);
      btnMusica.title = cancion ? etiqueta + ' · ' + cancion : etiqueta;
    }
    if (pistaMusica) {
      var mostrarPista = abierta && !sonando && !QUIETO;
      pistaMusica.classList.toggle('visible', mostrarPista);
    }
  }

  function intentarMusica() {
    if (!audio || intentando) return;
    if (!audio.paused) { sonando = true; pintarMusica(); return; }
    intentando = true;
    var p;
    try { p = audio.play(); } catch (e) { p = null; }
    if (p && typeof p.then === 'function') {
      p.then(function () {
        intentando = false;
        sonando = true;
        pintarMusica();
        quitarGestoMusica();
      }).catch(function () {
        intentando = false;
        sonando = false;
        pintarMusica();
      });
    } else {
      intentando = false;
      sonando = !audio.paused;
      pintarMusica();
    }
  }

  function pausarMusica() {
    if (!audio) return;
    audio.pause();
    sonando = false;
    pintarMusica();
  }

  /* si el navegador bloqueó el autoplay, arranca con el primer toque o tecla */
  function gestoMusica(ev) {
    if (ev && ev.target && ev.target.closest && ev.target.closest('#btnMusica, #pistaMusica')) return;
    if (abierta) intentarMusica();
  }
  function quitarGestoMusica() {
    ['pointerdown', 'keydown'].forEach(function (ev) {
      window.removeEventListener(ev, gestoMusica, true);
    });
  }

  if (audio) {
    audio.volume = Math.min(1, Math.max(0, Number(cfg.volumen) || 0.55));
    audio.addEventListener('play', function () { sonando = true; pintarMusica(); });
    audio.addEventListener('pause', function () { sonando = false; pintarMusica(); });
    ['pointerdown', 'keydown'].forEach(function (ev) {
      window.addEventListener(ev, gestoMusica, true);
    });
  }

  if (btnMusica) {
    btnMusica.addEventListener('click', function (ev) {
      ev.stopPropagation();
      if (!audio) return;
      if (audio.paused) intentarMusica();
      else pausarMusica();
    });
  }
  if (pistaMusica) {
    pistaMusica.addEventListener('click', function (ev) {
      ev.stopPropagation();
      intentarMusica();
    });
  }
  pintarMusica();

  /* ------------------------------------------------------------------
     CONFETI DE PÉTALOS AL ABRIR EL SOBRE
     ------------------------------------------------------------------ */
  var CORAZON_PATH = 'M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z';
  var COLORES_CONFETI = ['#c2603f', '#d98e6a', '#e9c9a3', '#e7b3a2', '#c2603f', '#f3dcc1', '#8c8a5f'];

  function lanzarConfeti() {
    var cont = $('#confeti');
    if (!cont) return;
    var total = 36;
    for (var i = 0; i < total; i++) {
      var p = document.createElement('i');
      var color = COLORES_CONFETI[i % COLORES_CONFETI.length];
      var corazon = Math.random() < 0.22;
      var tam = 8 + Math.random() * 8;
      p.style.left = (6 + Math.random() * 88) + '%';
      p.style.width = tam.toFixed(1) + 'px';
      p.style.height = (corazon ? tam : tam * 1.55).toFixed(1) + 'px';
      p.style.setProperty('--deriva', (Math.random() * 240 - 120).toFixed(0) + 'px');
      p.style.setProperty('--giro', (Math.random() * 900 - 450).toFixed(0) + 'deg');
      p.style.setProperty('--dur', (3.3 + Math.random() * 2.2).toFixed(2) + 's');
      p.style.setProperty('--retraso', (Math.random() * 0.55).toFixed(2) + 's');
      if (corazon) {
        p.className = 'confeti-corazon';
        p.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="' + color + '" d="' + CORAZON_PATH + '"/></svg>';
      } else {
        p.className = 'confeti-petalo';
        p.style.background = color;
      }
      cont.appendChild(p);
      (function (el) {
        setTimeout(function () { if (el.parentNode) el.parentNode.removeChild(el); }, 7000);
      })(p);
    }
  }

  /* ------------------------------------------------------------------
     SOPLAR LAS VELAS DEL PASTEL (hero)
     ------------------------------------------------------------------ */
  var btnVelas = $('#btnVelas');
  var pistaVelas = $('#pistaVelas');
  var velasSopladas = false;

  function estallidoPastel() {
    if (!btnVelas || reduce || QUIETO) return;
    var cont = $('.estallido', btnVelas);
    if (!cont) return;
    var total = 18;
    for (var i = 0; i < total; i++) {
      var p = document.createElement('i');
      var color = COLORES_CONFETI[i % COLORES_CONFETI.length];
      var corazon = Math.random() < 0.3;
      var tam = 6 + Math.random() * 6;
      p.style.setProperty('--w', tam.toFixed(1) + 'px');
      p.style.setProperty('--h', (corazon ? tam : tam * 1.5).toFixed(1) + 'px');
      p.style.setProperty('--dx', (Math.random() * 260 - 130).toFixed(0) + 'px');
      p.style.setProperty('--dy', (-40 - Math.random() * 95).toFixed(0) + 'px');
      p.style.setProperty('--rot', (Math.random() * 900 - 450).toFixed(0) + 'deg');
      p.style.animationDelay = (Math.random() * 0.12).toFixed(2) + 's';
      if (corazon) {
        p.className = 'corazon';
        p.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="' + color + '" d="' + CORAZON_PATH + '"/></svg>';
      } else {
        p.style.setProperty('--c', color);
      }
      cont.appendChild(p);
      (function (el) {
        setTimeout(function () { if (el.parentNode) el.parentNode.removeChild(el); }, 2300);
      })(p);
    }
  }

  function pintarVelas() {
    if (!btnVelas) return;
    btnVelas.classList.toggle('soplada', velasSopladas);
    btnVelas.setAttribute('aria-pressed', velasSopladas ? 'true' : 'false');
    btnVelas.setAttribute('aria-label', velasSopladas ? 'Volver a encender las velas' : 'Soplar las velas del pastel');
    btnVelas.title = velasSopladas ? 'Toca para volver a encenderlas' : 'Toca para soplar las velas';
    if (pistaVelas) pistaVelas.textContent = velasSopladas ? '¡Deseo pedido!' : 'Sopla las velas';
  }

  if (btnVelas) {
    btnVelas.addEventListener('click', function () {
      velasSopladas = !velasSopladas;
      pintarVelas();
      if (velasSopladas) estallidoPastel();
    });
  }

  /* ------------------------------------------------------------------
     CUPÓN DE REGALO: canjear / deshacer
     ------------------------------------------------------------------ */
  var cuponTicket = $('#cuponTicket');
  var btnCupon = $('#btnCupon');
  var cuponAviso = $('#cuponAviso');
  var cuponCanjeado = false;

  function pintarCupon() {
    if (!cuponTicket || !btnCupon) return;
    cuponTicket.classList.toggle('canjeado', cuponCanjeado);
    btnCupon.setAttribute('aria-pressed', cuponCanjeado ? 'true' : 'false');
    btnCupon.textContent = cuponCanjeado ? 'Cupón canjeado ✓' : 'Canjear cupón';
    if (cuponAviso) {
      cuponAviso.textContent = cuponCanjeado ? '¡Cupón canjeado! Ahora solo falta que elijas el destino.' : '';
      cuponAviso.classList.toggle('visible', cuponCanjeado);
    }
  }

  if (btnCupon) {
    btnCupon.addEventListener('click', function () {
      cuponCanjeado = !cuponCanjeado;
      pintarCupon();
      if (cuponCanjeado && !QUIETO && !reduce) lanzarConfeti();
    });
  }

  /* ------------------------------------------------------------------
     APARICIÓN AL DESPLAZAR (reveal)
     ------------------------------------------------------------------ */
  var revelables = $$('.revelar');
  if (!animar || !('IntersectionObserver' in window)) {
    revelables.forEach(function (el) { el.classList.add('visible'); });
  } else {
    var io = new IntersectionObserver(function (entradas) {
      entradas.forEach(function (ent) {
        if (!ent.isIntersecting) return;
        var el = ent.target;
        var retraso = parseInt(el.getAttribute('data-retraso') || '0', 10);
        if (retraso) el.style.transitionDelay = retraso + 'ms';
        el.classList.add('visible');
        io.unobserve(el);
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -7% 0px' });
    revelables.forEach(function (el) { io.observe(el); });
  }

  /* ------------------------------------------------------------------
     BARRA, PROGRESO DE LECTURA Y BOTÓN VOLVER ARRIBA
     ------------------------------------------------------------------ */
  var barra = $('#barra');
  var progreso = $('#progreso');
  var ticking = false;

  function actualizarScroll() {
    ticking = false;
    var y = window.scrollY || window.pageYOffset || 0;
    var alto = document.documentElement.scrollHeight - window.innerHeight;
    var avance = alto > 0 ? Math.min(1, Math.max(0, y / alto)) : 0;
    if (progreso) progreso.style.transform = 'scaleX(' + avance.toFixed(4) + ')';
    if (barra) barra.classList.toggle('visible', y > 42);
  }
  function pedirScroll() {
    if (ticking) return;
    ticking = true;
    window.requestAnimationFrame(actualizarScroll);
  }
  window.addEventListener('scroll', pedirScroll, { passive: true });
  window.addEventListener('resize', pedirScroll);
  actualizarScroll();

  /* ------------------------------------------------------------------
     GALERÍA: VISOR DE FOTOS (LIGHTBOX)
     ------------------------------------------------------------------ */
  var polaroids = $$('.polaroid');
  var lightbox = $('#lightbox');
  var lbImg = $('#lbImg');
  var lbPie = $('#lbPie');
  var lbContador = $('#lbContador');
  var lbCerrar = $('#lbCerrar');
  var lbPrev = $('#lbPrev');
  var lbNext = $('#lbNext');
  var fotos = polaroids.map(function (b) {
    var img = $('img', b);
    var pie = $('.polaroid-pie', b);
    return {
      src: img ? img.getAttribute('src') : '',
      alt: img ? img.getAttribute('alt') : '',
      pie: pie ? pie.textContent.trim() : ''
    };
  });
  var fotoActual = 0;
  var ultimoFoco = null;
  var lbAbierto = false;

  function pintarFoto(i) {
    if (!fotos.length) return;
    fotoActual = (i + fotos.length) % fotos.length;
    var f = fotos[fotoActual];
    lbImg.src = f.src;
    lbImg.alt = f.alt;
    lbPie.textContent = f.pie;
    lbContador.textContent = (fotoActual + 1) + ' / ' + fotos.length;
  }

  function abrirVisor(i, origen) {
    if (!lightbox || !fotos.length) return;
    ultimoFoco = origen || document.activeElement;
    pintarFoto(i);
    lightbox.removeAttribute('inert');
    lightbox.setAttribute('aria-hidden', 'false');
    lightbox.classList.add('abierto');
    document.body.classList.add('bloqueado');
    if (contenido) contenido.setAttribute('inert', '');
    if (barra) barra.setAttribute('inert', '');
    lbAbierto = true;
    if (lbCerrar) lbCerrar.focus({ preventScroll: true });
  }

  function cerrarVisor() {
    if (!lightbox || !lbAbierto) return;
    lbAbierto = false;
    lightbox.classList.remove('abierto');
    lightbox.setAttribute('aria-hidden', 'true');
    lightbox.setAttribute('inert', '');
    document.body.classList.remove('bloqueado');
    if (contenido) contenido.removeAttribute('inert');
    if (barra) barra.removeAttribute('inert');
    if (ultimoFoco && ultimoFoco.focus) ultimoFoco.focus({ preventScroll: true });
  }

  polaroids.forEach(function (b, i) {
    b.addEventListener('click', function () { abrirVisor(i, b); });
  });
  if (lightbox) {
    if (lbCerrar) lbCerrar.addEventListener('click', cerrarVisor);
    if (lbPrev) lbPrev.addEventListener('click', function () { pintarFoto(fotoActual - 1); });
    if (lbNext) lbNext.addEventListener('click', function () { pintarFoto(fotoActual + 1); });
    lightbox.addEventListener('click', function (ev) {
      if (ev.target === lightbox) cerrarVisor();
    });

    /* deslizar con el dedo */
    var tocaX = null, tocaY = null;
    lightbox.addEventListener('touchstart', function (ev) {
      if (ev.touches.length !== 1) return;
      tocaX = ev.touches[0].clientX;
      tocaY = ev.touches[0].clientY;
    }, { passive: true });
    lightbox.addEventListener('touchend', function (ev) {
      if (tocaX === null) return;
      var dx = ev.changedTouches[0].clientX - tocaX;
      var dy = ev.changedTouches[0].clientY - tocaY;
      tocaX = null; tocaY = null;
      if (Math.abs(dx) > 44 && Math.abs(dx) > Math.abs(dy) * 1.4) {
        pintarFoto(fotoActual + (dx < 0 ? 1 : -1));
      }
    }, { passive: true });
  }

  document.addEventListener('keydown', function (ev) {
    if (!lbAbierto) return;
    if (ev.key === 'Escape') { ev.preventDefault(); cerrarVisor(); }
    else if (ev.key === 'ArrowLeft') { ev.preventDefault(); pintarFoto(fotoActual - 1); }
    else if (ev.key === 'ArrowRight') { ev.preventDefault(); pintarFoto(fotoActual + 1); }
  });

  /* ------------------------------------------------------------------
     RAZONES: VOLTEAR TARJETAS
     ------------------------------------------------------------------ */
  $$('.razon').forEach(function (tarjeta) {
    tarjeta.addEventListener('click', function () {
      var abiertaAhora = tarjeta.classList.toggle('abierta');
      tarjeta.setAttribute('aria-expanded', abiertaAhora ? 'true' : 'false');
    });
  });
})();
