/* Karyasthar Property Care: Contact page enquiry form.
   Client-side checks for quick feedback. The server (core/forms.py) repeats every
   check, so the form still works safely without JavaScript. */
(function () {
  'use strict';

  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // After a successful submission, bring the confirmation into view and announce it
  var success = document.querySelector('[data-form-success]');
  if (success) {
    // Wait for the browser's own jump to #enquiry-form, which resets focus, then focus the message
    var focusSuccess = function () { setTimeout(function () { success.focus({ preventScroll: true }); }, 60); };
    if (document.readyState === 'complete') focusSuccess();
    else window.addEventListener('load', focusSuccess);
    return;
  }

  var form = document.querySelector('[data-contact-form]');
  if (!form) return;

  // Static preview (GitHub Pages): there is no server, so fill in ?service= and ?location= here instead.
  var isPreview = form.hasAttribute('data-preview');
  if (isPreview) {
    var params = new URLSearchParams(window.location.search);
    params.getAll('service').slice(0, 3).forEach(function (value) {
      form.querySelectorAll('input[name="services"]').forEach(function (box) { if (box.value === value) box.checked = true; });
    });
    var place = (params.get('location') || '').trim().replace(/\s+/g, ' ').slice(0, 160);
    var placeField = document.getElementById('f-location');
    if (place && placeField && !placeField.value) placeField.value = place;
  }

  var submitBtn = form.querySelector('[data-submit]');
  var submitLabel = form.querySelector('[data-submit-label]');
  var statusBox = form.querySelector('[data-form-status]');
  var serverStatus = form.querySelector('[data-server-status]');
  var emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;
  var byId = function (id) { return document.getElementById(id); };

  var rules = {
    'f-name': function () {
      var v = byId('f-name').value.trim();
      if (v.length < 2) return 'Please enter your full name.';
    },
    'f-email': function () {
      var v = byId('f-email').value.trim();
      if (!v) return 'Please enter your email address.';
      if (!emailPattern.test(v)) return 'Please enter a valid email address, e.g. name@example.com.';
    },
    'f-phone-group': function () {
      var code = byId('f-code').value;
      var v = byId('f-phone').value.trim();
      if (!code) return 'Please choose a country code.';
      if (!v) return 'Please enter your phone or WhatsApp number.';
      if (!/^\+?[\d\s()-]+$/.test(v)) return 'Please use digits only, e.g. 50 123 4567.';
      var digits = v.replace(/\D/g, '').length;
      if (digits < 6 || digits > 15) return 'Please enter a valid phone number.';
      if (code === 'other' && v.charAt(0) !== '+') return 'Please start the number with your country code, e.g. +32 470 12 34 56.';
    },
    'f-country': function () { if (!byId('f-country').value.trim()) return 'Please tell us which country you live in.'; },
    'f-location': function () { if (!byId('f-location').value.trim()) return 'Please enter the area or address of the property.'; },
    'f-type': function () { if (!byId('f-type').value) return 'Please select the property type.'; },
    'f-services': function () { if (!byId('f-services').querySelector('input:checked')) return 'Please select at least one service.'; },
    'f-frequency': function () { if (!byId('f-frequency').querySelector('input:checked')) return 'Please choose how often you need the service.'; },
    'f-method': function () { if (!byId('f-method').querySelector('input:checked')) return 'Please choose how we should contact you.'; },
    'f-consent': function () { if (!byId('f-consent').checked) return 'Please agree to the Privacy Policy so we can contact you.'; }
  };

  function showError(id, message) {
    var el = byId(id);
    var errorEl = form.querySelector('[data-error-for="' + id + '"]');
    if (!el) return;
    if (message) el.setAttribute('aria-invalid', 'true');
    else el.removeAttribute('aria-invalid');
    if (id === 'f-phone-group') {
      ['f-code', 'f-phone'].forEach(function (inner) {
        if (message) byId(inner).setAttribute('aria-invalid', 'true');
        else byId(inner).removeAttribute('aria-invalid');
      });
    }
    if (errorEl) errorEl.textContent = message || '';
  }

  function validate(id) {
    var message = rules[id]();
    showError(id, message);
    return !message;
  }

  // Validate a field once the visitor has finished with it, then live while they fix it
  Object.keys(rules).forEach(function (id) {
    var el = byId(id);
    if (!el) return;
    var isGroup = el.tagName === 'FIELDSET';
    var isToggle = el.type === 'checkbox' || el.tagName === 'SELECT';
    if (isGroup || isToggle) {
      el.addEventListener('change', function () {
        if (id === 'f-phone-group' && !byId('f-phone').value.trim() && !el.hasAttribute('aria-invalid')) return;
        validate(id);
      });
    }
    if (!isToggle) {
      el.addEventListener(isGroup ? 'focusout' : 'blur', function (e) {
        if (isGroup && el.contains(e.relatedTarget)) return;    // still inside the group
        if (id === 'f-phone-group' || !isGroup) {
          var input = isGroup ? byId('f-phone') : el;
          if (!input.value && !el.hasAttribute('aria-invalid')) return;
          validate(id);
        }
      });
      el.addEventListener('input', function () { if (el.hasAttribute('aria-invalid')) validate(id); });
    }
  });

  // Character counter for the message
  var message = byId('f-message');
  var counter = form.querySelector('[data-count-for="f-message"]');
  if (message && counter) {
    var max = parseInt(message.getAttribute('maxlength'), 10);
    var updateCount = function () {
      var left = max - message.value.length;
      counter.textContent = message.value.length ? left.toLocaleString() + ' characters left' : 'Up to ' + max.toLocaleString() + ' characters';
      counter.classList.toggle('is-near-limit', left < 100);
    };
    message.addEventListener('input', updateCount);
    updateCount();
  }

  function setLoading(on) {
    submitBtn.classList.toggle('is-loading', on);
    submitBtn.disabled = on;
    submitBtn.setAttribute('aria-busy', String(on));
    submitLabel.textContent = on ? 'Submitting…' : 'Submit Enquiry';
  }

  form.addEventListener('submit', function (e) {
    if (form.getAttribute('data-submitting') === 'true') { e.preventDefault(); return; } // no double submits

    var firstInvalid = null;
    Object.keys(rules).forEach(function (id) {
      if (!validate(id) && !firstInvalid) firstInvalid = byId(id);
    });

    if (firstInvalid) {
      e.preventDefault();
      if (serverStatus) serverStatus.hidden = true;
      statusBox.className = 'form-status form-status--error';
      statusBox.innerHTML = '<svg class="icon" aria-hidden="true"><use href="#i-alert"></use></svg><p>Please check the highlighted fields and try again.</p>';
      statusBox.hidden = false;
      var target = firstInvalid.tagName === 'FIELDSET'
        ? (firstInvalid.querySelector('select:invalid, input:not([type="hidden"])') || firstInvalid)
        : firstInvalid;
      if (firstInvalid.id === 'f-phone-group' && byId('f-code').value) target = byId('f-phone');
      target.focus({ preventScroll: true });
      firstInvalid.scrollIntoView({ behavior: reduceMotion ? 'auto' : 'smooth', block: 'center' });
      return;
    }

    if (isPreview) {
      e.preventDefault();
      statusBox.className = 'form-status form-status--info';
      statusBox.innerHTML = '<svg class="icon" aria-hidden="true"><use href="#i-info"></use></svg>' +
        '<p><strong>This is a preview of the website, so enquiries are not sent from here.</strong> ' +
        'Your details look complete. On the live website this form sends your enquiry to our team.</p>';
      statusBox.hidden = false;
      return;
    }

    statusBox.hidden = true;
    form.setAttribute('data-submitting', 'true');
    setLoading(true);
  });

  // Coming back with the browser's Back button: re-enable the button
  window.addEventListener('pageshow', function (e) {
    if (e.persisted) { form.removeAttribute('data-submitting'); setLoading(false); }
  });

  // Server-side errors: move focus to the first problem so it is announced
  if (serverStatus) {
    var firstServerError = form.querySelector('[aria-invalid="true"]');
    var focusEl = firstServerError && firstServerError.tagName === 'FIELDSET'
      ? firstServerError.querySelector('input, select') : firstServerError;
    (focusEl || serverStatus).focus({ preventScroll: true });
    (firstServerError || serverStatus).scrollIntoView({ behavior: 'auto', block: 'center' });
  }
})();
