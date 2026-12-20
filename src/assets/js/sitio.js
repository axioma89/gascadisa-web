/* Gas Cadisa — comportamiento del sitio (sin dependencias). */
(function () {
  'use strict';

  /* ---- Menu en pantallas pequenas ---- */
  var boton = document.querySelector('.btn-menu');
  var menu = document.getElementById('menu-principal');

  if (boton && menu) {
    var cerrarMenu = function () {
      boton.setAttribute('aria-expanded', 'false');
      menu.removeAttribute('data-abierto');
    };

    boton.addEventListener('click', function () {
      if (boton.getAttribute('aria-expanded') === 'true') {
        cerrarMenu();
      } else {
        boton.setAttribute('aria-expanded', 'true');
        menu.setAttribute('data-abierto', '');
      }
    });

    document.addEventListener('keydown', function (evento) {
      if (evento.key === 'Escape' && boton.getAttribute('aria-expanded') === 'true') {
        cerrarMenu();
        boton.focus();
      }
    });

    menu.addEventListener('click', function (evento) {
      if (evento.target.closest('a')) cerrarMenu();
    });

    window.matchMedia('(min-width: 1100px)').addEventListener('change', cerrarMenu);
  }

  /* ---- Formularios: arman el mensaje y abren el correo o WhatsApp del usuario ----
     El sitio no envia ni guarda nada: el usuario confirma el envio en su propia aplicacion. */
  document.querySelectorAll('form[data-formulario]').forEach(function (formulario) {
    var estado = formulario.querySelector('[data-estado]');

    formulario.addEventListener('submit', function (evento) {
      evento.preventDefault();

      var lineas = [formulario.dataset.titulo || 'Mensaje desde el sitio web', ''];
      var asunto = formulario.dataset.asunto || 'Mensaje desde el sitio web';

      formulario.querySelectorAll('[data-etiqueta]').forEach(function (campo) {
        var valor = (campo.value || '').trim();
        if (!valor) return;
        lineas.push(campo.dataset.etiqueta + ': ' + valor);
        if (campo.hasAttribute('data-asunto-extra')) asunto += ' - ' + valor;
      });

      var nombre = formulario.querySelector('[data-etiqueta="Nombre"]');
      if (nombre && nombre.value.trim()) asunto += ' - ' + nombre.value.trim();

      var texto = lineas.join('\n');
      var canal = evento.submitter && evento.submitter.value === 'whatsapp' ? 'whatsapp' : 'correo';

      if (canal === 'whatsapp') {
        window.open('https://wa.me/' + formulario.dataset.whatsapp + '?text=' + encodeURIComponent(texto), '_blank', 'noopener');
      } else {
        window.location.href = 'mailto:' + formulario.dataset.correo +
          '?subject=' + encodeURIComponent(asunto) + '&body=' + encodeURIComponent(texto);
      }

      if (estado) {
        estado.textContent = canal === 'whatsapp'
          ? 'Abrimos WhatsApp con tu mensaje listo. Revísalo y pulsa enviar.'
          : 'Abrimos tu aplicación de correo con el mensaje listo. Revísalo y pulsa enviar.';
      }
    });
  });
})();
