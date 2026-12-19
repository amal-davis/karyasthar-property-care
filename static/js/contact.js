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

  // Phone country code: a searchable list with flags, built from the server's <select> (which stays in the form,
  // hidden, and is what gets sent). Without JavaScript the plain dropdown is used.
  var countryPicker = (function () {
    var wrap = form.querySelector('[data-country-picker]');
    var select = byId('f-code');
    if (!wrap || !select) return null;
    var group = wrap.parentNode;
    var flagBase = wrap.getAttribute('data-flag-base');
    var fold = function (s) { return s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase(); };

    // One entry per option: {value, name, dial, group, search}
    var items = [];
    Array.prototype.forEach.call(select.options, function (o) {
      if (!o.value) return;
      var dial = o.getAttribute('data-dial') || '';
      var name = dial ? o.text.replace(/\s*\([^)]*\)\s*$/, '') : o.text;
      var label = o.parentNode.tagName === 'OPTGROUP' ? o.parentNode.label : '';
      items.push({ value: o.value, name: name, dial: dial, group: label, search: fold(name) + ' ' + o.value.toLowerCase() });
    });

    function flag(item) {
      var box = document.createElement('span');
      box.className = 'cp-flag';
      box.setAttribute('aria-hidden', 'true');
      if (item && item.dial) {
        var img = document.createElement('img');
        img.src = flagBase + item.value.toLowerCase() + '.svg';
        img.alt = '';
        img.loading = 'lazy';
        img.width = 24; img.height = 18;
        box.appendChild(img);
      } else if (item) {
        box.classList.add('cp-flag--other');
        box.textContent = '+';
      }
      return box;
    }

    var button = document.createElement('button');
    button.type = 'button';
    button.className = 'cp-button';
    button.id = 'f-code-button';
    button.setAttribute('aria-haspopup', 'listbox');
    button.setAttribute('aria-expanded', 'false');
    button.setAttribute('aria-controls', 'cp-panel');

    var panel = document.createElement('div');
    panel.className = 'cp-panel';
    panel.id = 'cp-panel';
    // The site's smooth scrolling (Lenis, main.js) takes the mouse wheel for the page; this lets the list scroll itself
    panel.setAttribute('data-lenis-prevent', '');
    panel.hidden = true;
    var search = document.createElement('input');
    search.type = 'text';
    search.className = 'cp-search';
    search.placeholder = 'Search country or code';
    search.autocomplete = 'off';
    search.setAttribute('role', 'combobox');
    search.setAttribute('aria-label', 'Search countries by name or code');
    search.setAttribute('aria-autocomplete', 'list');
    search.setAttribute('aria-expanded', 'true');
    search.setAttribute('aria-controls', 'cp-list');
    var list = document.createElement('ul');
    list.className = 'cp-list';
    list.id = 'cp-list';
    list.setAttribute('role', 'listbox');
    list.setAttribute('aria-label', 'Country codes');
    var empty = document.createElement('p');
    empty.className = 'cp-empty';
    empty.textContent = 'No country found. Choose “Other” at the end of the list and type the full number with its code.';
    empty.hidden = true;
    panel.appendChild(search);
    panel.appendChild(list);
    panel.appendChild(empty);

    select.hidden = true;
    select.tabIndex = -1;
    wrap.classList.add('is-enhanced');
    wrap.insertBefore(button, select);
    group.classList.add('has-picker');
    group.appendChild(panel);

    var shown = [];   // items in the list right now, in order
    var active = -1;

    function current() {
      for (var i = 0; i < items.length; i++) if (items[i].value === select.value) return items[i];
      return null;
    }

    function renderButton() {
      var item = current();
      button.innerHTML = '';
      if (item) button.appendChild(flag(item));   // no empty flag box before a choice, so "Code" fits
      var text = document.createElement('span');
      text.className = 'cp-dial';
      text.textContent = item ? (item.dial || 'Other') : 'Code';
      button.appendChild(text);
      button.setAttribute('aria-label', 'Country code: ' + (item ? item.name + (item.dial ? ' ' + item.dial : '') : 'not chosen'));
      if (item) button.title = item.name + (item.dial ? ' (' + item.dial + ')' : '');
      else button.removeAttribute('title');
    }

    function renderList() {
      var q = fold(search.value.trim());
      var digits = q.replace(/[^\d]/g, '');
      var byDial = /^\+?\d[\d\s]*$/.test(q);
      if (!q) shown = items.slice();
      else if (byDial) {
        shown = items.filter(function (it) { return it.dial && it.dial.slice(1).indexOf(digits) === 0; });
        shown.sort(function (a, b) { return a.dial.length - b.dial.length; });
      } else {
        var starts = [], contains = [];
        items.forEach(function (it) {
          var i = it.search.indexOf(q);
          if (i === 0) starts.push(it);
          else if (i > 0 && (it.search.charAt(i - 1) === ' ' || q.length > 2)) contains.push(it);
        });
        shown = starts.concat(contains);
      }

      list.innerHTML = '';
      var lastGroup = null;
      shown.forEach(function (it, index) {
        if (!q && it.group && it.group !== lastGroup) {
          var head = document.createElement('li');
          head.className = 'cp-group';
          head.setAttribute('role', 'presentation');
          head.textContent = it.group;
          list.appendChild(head);
          lastGroup = it.group;
        }
        var li = document.createElement('li');
        li.className = 'cp-option';
        li.id = 'cp-opt-' + it.value;
        li.setAttribute('role', 'option');
        li.setAttribute('aria-selected', String(it.value === select.value));
        li.setAttribute('data-index', index);
        li.appendChild(flag(it));
        var name = document.createElement('span');
        name.className = 'cp-name';
        name.textContent = it.name;
        li.appendChild(name);
        if (it.dial) {
          var dial = document.createElement('span');
          dial.className = 'cp-code';
          dial.textContent = it.dial;
          li.appendChild(dial);
        }
        list.appendChild(li);
      });
      empty.hidden = shown.length > 0;
      var selectedIndex = -1;
      shown.forEach(function (it, i) { if (it.value === select.value) selectedIndex = i; });
      setActive(q ? 0 : Math.max(selectedIndex, 0), !q);
    }

    function setActive(index, center) {
      var old = list.querySelector('.is-active');
      if (old) old.classList.remove('is-active');
      active = shown.length ? Math.max(0, Math.min(index, shown.length - 1)) : -1;
      if (active < 0) { search.removeAttribute('aria-activedescendant'); return; }
      var li = byId('cp-opt-' + shown[active].value);
      li.classList.add('is-active');
      search.setAttribute('aria-activedescendant', li.id);
      if (center) list.scrollTop = li.offsetTop - list.clientHeight / 2 + li.offsetHeight / 2;
      else if (li.offsetTop < list.scrollTop) list.scrollTop = li.offsetTop;
      else if (li.offsetTop + li.offsetHeight > list.scrollTop + list.clientHeight) list.scrollTop = li.offsetTop + li.offsetHeight - list.clientHeight;
    }

    function open(text) {
      if (!panel.hidden) return;
      panel.hidden = false;
      button.setAttribute('aria-expanded', 'true');
      search.value = text || '';
      renderList();
      search.focus();
      document.addEventListener('pointerdown', outside, true);
    }

    function close(focusButton) {
      if (panel.hidden) return;
      panel.hidden = true;
      button.setAttribute('aria-expanded', 'false');
      document.removeEventListener('pointerdown', outside, true);
      if (focusButton) button.focus();
    }

    function outside(e) { if (!group.contains(e.target)) close(false); }

    function choose(item) {
      var changed = select.value !== item.value;
      select.value = item.value;
      renderButton();
      close(false);
      if (changed) select.dispatchEvent(new Event('change', { bubbles: true }));
      var phone = byId('f-phone');
      if (phone) phone.focus();
    }

    button.addEventListener('click', function () { if (panel.hidden) open(); else close(true); });
    button.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); open(); }
      else if (e.key.length === 1 && /[\w+]/.test(e.key) && !e.ctrlKey && !e.metaKey && !e.altKey) { e.preventDefault(); open(e.key); }
    });
    search.addEventListener('input', renderList);
    search.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowDown') { e.preventDefault(); setActive(active + 1); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); setActive(active - 1); }
      else if (e.key === 'PageDown') { e.preventDefault(); setActive(active + 8); }
      else if (e.key === 'PageUp') { e.preventDefault(); setActive(active - 8); }
      else if (e.key === 'Enter') { e.preventDefault(); if (active >= 0) choose(shown[active]); }
      else if (e.key === 'Escape') { e.preventDefault(); close(true); }
      else if (e.key === 'Tab') close(false);
    });
    list.addEventListener('mousedown', function (e) { e.preventDefault(); });   // keep focus in the search box
    list.addEventListener('click', function (e) {
      var li = e.target.closest('.cp-option');
      if (li) choose(shown[+li.getAttribute('data-index')]);
    });
    panel.addEventListener('focusout', function (e) { if (!group.contains(e.relatedTarget)) close(false); });

    // Keep aria-invalid on the button in step with the hidden select (set by showError below)
    new MutationObserver(function () {
      if (select.hasAttribute('aria-invalid')) button.setAttribute('aria-invalid', 'true');
      else button.removeAttribute('aria-invalid');
    }).observe(select, { attributes: true, attributeFilter: ['aria-invalid'] });
    if (select.hasAttribute('aria-invalid')) button.setAttribute('aria-invalid', 'true');

    renderButton();
    return { button: button };
  })();

  // The element to focus for a field: the flag picker's button stands in for its hidden dropdown
  function focusable(el) {
    return countryPicker && el === byId('f-code') ? countryPicker.button : el;
  }

  function phoneError(v) {
    if (!/^\+?[\d\s()-]+$/.test(v)) return 'Please use digits only, e.g. 50 123 4567.';
    var digits = v.replace(/\D/g, '').length;
    if (digits < 6 || digits > 15) return 'Please enter a valid phone number.';
  }

  // A dependent dropdown is required only while it has options to choose from
  function dependentError(id, message) {
    var el = byId(id);
    if (el && !el.disabled && el.required && !el.value) return message;
  }

  // Bill Payments: its bill choices show only while the service is ticked, "Other bills" asks for details
  var billService = form.querySelector('input[name="services"][value="bill-payments"]');
  var billOptions = form.querySelector('[data-bill-options]');
  var billOther = form.querySelector('[data-bill-other-toggle]');
  var billOtherField = form.querySelector('[data-bill-other]');
  function updateBills() {
    if (billOptions) billOptions.hidden = !(billService && billService.checked);
    if (billOtherField) billOtherField.hidden = !(billOther && billOther.checked);
    if (billOptions && billOptions.hidden) { showError('f-bills', ''); showError('f-bill-other', ''); }
  }
  if (billService) billService.addEventListener('change', updateBills);
  if (billOther) billOther.addEventListener('change', updateBills);

  // Keys are checked in this order, so the first problem on the page is the one focused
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
      var problem = phoneError(v);
      if (problem) return problem;
      if (code === 'other' && v.charAt(0) !== '+') return 'Please start the number with your country code, e.g. +32 470 12 34 56.';
    },
    'f-country': function () { if (!byId('f-country').value.trim()) return 'Please tell us which country you live in.'; },
    'f-type': function () { if (!byId('f-type').value) return 'Please select the property type.'; },
    'f-district': function () { if (!byId('f-district').value) return 'Please select the district.'; },
    'f-taluk': function () { return dependentError('f-taluk', 'Please select the taluk.'); },
    'f-village': function () { return dependentError('f-village', 'Please select the village.'); },
    'f-body-type': function () { if (!byId('f-body-type').value) return 'Please select the local body type.'; },
    'f-body-name': function () { return dependentError('f-body-name', 'Please select the local body name.'); },
    'f-ward': function () { if (!byId('f-ward').value.trim()) return 'Please enter the ward number.'; },
    'f-house': function () { if (!byId('f-house').value.trim()) return 'Please enter the house number.'; },
    'f-location': function () { if (!byId('f-location').value.trim()) return 'Please enter the area or address of the property.'; },
    'f-local-phone': function () {
      var v = byId('f-local-phone').value.trim();
      if (v) return phoneError(v);
    },
    'f-services': function () { if (!byId('f-services').querySelector('input:checked')) return 'Please select at least one service.'; },
    'f-bills': function () {
      if (billService && billService.checked && !byId('f-bills').querySelector('input:checked')) return 'Please select the bills you would like us to pay.';
    },
    'f-bill-other': function () {
      if (billService && billService.checked && billOther && billOther.checked && !byId('f-bill-other').value.trim()) return 'Please tell us which other bills you would like us to pay.';
    },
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

  // Property location and local body: dependent dropdowns.
  // The server renders every option in <optgroup data-parent="..."> groups (so the form works without JavaScript);
  // here each dropdown keeps only the group that matches its parent choice. Data source: core/locations.py.
  function DependentSelect(id) {
    var select = byId(id);
    this.id = id;
    this.select = select;
    this.hint = form.querySelector('[data-hint-for="' + id + '"]');
    this.reqMark = select.closest('.field').querySelector('[data-req-mark]');
    this.groups = {};
    var groups = this.groups;
    select.querySelectorAll('optgroup').forEach(function (group) {
      groups[group.getAttribute('data-parent')] = Array.prototype.map.call(group.querySelectorAll('option'), function (o) {
        return o.value;
      });
    });
  }

  // key: the parent choice ("District" or "District|Taluk"); null while the parent is not chosen.
  // unavailable: the parent is chosen but has no list yet (data supplied for Thiruvananthapuram district so far).
  DependentSelect.prototype.update = function (key, unavailable, notListedText) {
    var select = this.select;
    var keep = select.value;
    var values = key ? this.groups[key] : null;
    var placeholder = new Option(select.getAttribute('data-placeholder'), '');
    select.innerHTML = '';
    select.appendChild(placeholder);

    if (values && values.length) {
      values.forEach(function (v) { select.appendChild(new Option(v, v)); });
      select.value = values.indexOf(keep) !== -1 ? keep : '';
      select.disabled = false;
      select.required = true;
      this.setHint('');
    } else {
      select.value = '';
      select.disabled = true;
      select.required = false;
      if (key || unavailable) {
        placeholder.text = 'Not listed yet';
        this.setHint(key ? notListedText : '');   // when the parent itself is not listed, its hint already says so
      } else {
        placeholder.text = select.getAttribute('data-wait-text');
        this.setHint('');
      }
    }
    if (this.reqMark) this.reqMark.hidden = select.disabled && Boolean(key || unavailable);
    if (select.value !== keep || select.disabled) showError(this.id, '');
    return select.disabled ? null : select.value;
  };

  DependentSelect.prototype.setHint = function (text) {
    if (!this.hint) return;
    this.hint.textContent = text;
    this.hint.hidden = !text;
  };

  var district = byId('f-district');
  var bodyType = byId('f-body-type');
  var taluk = new DependentSelect('f-taluk');
  var village = new DependentSelect('f-village');
  var bodyName = new DependentSelect('f-body-name');
  var notListed = 'The list for this area is not available on the form yet. Please include it under Address / Locality and our team will confirm the details.';

  function updateLocation() {
    var d = district.value;
    var t = taluk.update(d || null, false, notListed);
    village.update(d && t ? d + '|' + t : null, Boolean(d) && taluk.select.disabled, notListed);
    var type = bodyType.value;
    bodyName.update(d && type ? d + '|' + type : null, false, notListed);
  }

  district.addEventListener('change', updateLocation);
  taluk.select.addEventListener('change', updateLocation);
  bodyType.addEventListener('change', function () {
    bodyName.select.value = '';   // a new local body type always starts with no local body name chosen
    updateLocation();
  });
  updateLocation();   // keeps choices returned by the server after a validation error
  updateBills();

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
      focusable(target).focus({ preventScroll: true });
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

    syncCsrfToken();
    statusBox.hidden = true;
    form.setAttribute('data-submitting', 'true');
    setLoading(true);
  });

  // Django gives the browser a new CSRF cookie at every login (e.g. into the admin in another tab), which makes
  // the token printed in a page that was already open stale: Django then refuses the enquiry with a 403.
  // Just before sending, copy the browser's current CSRF cookie into the form (Django's documented way to
  // read the token in JavaScript). The server still checks the token, so CSRF protection is unchanged.
  function syncCsrfToken() {
    var field = form.querySelector('input[name="csrfmiddlewaretoken"]');
    var name = form.getAttribute('data-csrf-cookie') || 'csrftoken';
    if (!field) return;
    document.cookie.split(';').forEach(function (part) {
      var pair = part.trim().split('=');
      if (pair[0] === name && pair[1]) field.value = decodeURIComponent(pair.slice(1).join('='));
    });
  }

  // Coming back with the browser's Back button: re-enable the button
  window.addEventListener('pageshow', function (e) {
    if (e.persisted) { form.removeAttribute('data-submitting'); setLoading(false); }
  });

  // Server-side errors: move focus to the first problem so it is announced
  if (serverStatus) {
    var firstServerError = form.querySelector('[aria-invalid="true"]');
    var focusEl = firstServerError && firstServerError.tagName === 'FIELDSET'
      ? firstServerError.querySelector('input, select') : firstServerError;
    (focusable(focusEl) || serverStatus).focus({ preventScroll: true });
    (firstServerError || serverStatus).scrollIntoView({ behavior: 'auto', block: 'center' });
  }
})();
