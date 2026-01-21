$(function () {
  const $form    = $('#contact-form');
  const $btn     = $('#send-btn');
  const url      = $form.data('url') || $form.attr('action');
  const siteKey  = $form.data('sitekey');
  const csrftoken = document.querySelector('[name=csrfmiddlewaretoken]')?.value || '';
  let submitting = false;

  // Ensure both inputs exist
  let $idCaptcha = $('#id_captcha'); // rendered by django_recaptcha
  if ($idCaptcha.length === 0) {
    $idCaptcha = $('<input>', { type:'hidden', id:'id_captcha', name:'captcha' }).appendTo($form);
  }
  let $grecap = $form.find('input[name="g-recaptcha-response"]');
  if ($grecap.length === 0) {
    $grecap = $('<input>', { type:'hidden', name:'g-recaptcha-response' }).appendTo($form);
  }

  $(document).off('submit.contact');
  $(document).on('submit.contact', '#contact-form', function (e) {
    e.preventDefault();
    if (submitting) return;
    submitting = true;

    $('#error-message,#success-message').addClass('hidden').text('');
    $btn.prop('disabled', true);

    $.ajax({
      url: url,
      type: 'POST',
      data: $form.serialize(),  // includes captcha & g-recaptcha-response
      beforeSend: function (xhr) { if (csrftoken) xhr.setRequestHeader('X-CSRFToken', csrftoken); },
      success: function (resp) {
        $('#success-message').text(resp.message || 'Message sent!').removeClass('hidden');
        $form[0].reset();
        $idCaptcha.val('');
        $grecap.val('');
      },
      error: function (xhr) {
        let msg = 'There was an error sending your message. Please try again.';
        try {
          const j = JSON.parse(xhr.responseText);
          if (j.errors && j.errors.captcha) {
            msg = j.errors.captcha.join(' ');
          } else {
            msg = j.error || j.message || msg;
          }
        } catch (_) {
          if (xhr.status === 403) msg = 'reCAPTCHA validation failed.';
        }
        $('#error-message').text(msg).removeClass('hidden');
      },
      complete: function () {
        submitting = false;
        $btn.prop('disabled', false);
      }
    });
  });

  $btn.on('click', function (e) {
    e.preventDefault();
    if (!window.grecaptcha || !siteKey) {
      return $form.trigger('submit'); // dev fallback
    }
    grecaptcha.ready(function () {
      grecaptcha.execute(siteKey, { action: 'contact' }).then(function (token) {
        // Set BOTH where the form/field expects them
        $idCaptcha.val(token);          // django_recaptcha field value
        $grecap.val(token);             // standard g-recaptcha-response
        $form.trigger('submit');        // AJAX submit
      }).catch(function () {
        $('#error-message').text('reCAPTCHA error — please try again.').removeClass('hidden');
      });
    });
  });
});



