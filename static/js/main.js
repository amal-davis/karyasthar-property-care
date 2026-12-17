/* Karyasthar Property Care: site interactions (no dependencies) */
(function () {
  'use strict';

  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var desktopQuery = window.matchMedia('(min-width: 992px)');
  var lenisSrc = document.currentScript && document.currentScript.getAttribute('data-lenis-src');
  var lenis = null;  // the single smooth-scrolling instance, see "Smooth scrolling" below

  /* ---------- Header: scrolled state ---------- */
  var header = document.querySelector('[data-header]');
  function updateHeader() {
    if (header) header.classList.toggle('is-scrolled', window.scrollY > 24);
  }
  updateHeader();
  window.addEventListener('scroll', updateHeader, { passive: true });

  /* ---------- Hero carousel ---------- */
  function initHeroSlider(root) {
    if (!root || root.hasAttribute('data-slider-ready')) return; // never bind twice
    root.setAttribute('data-slider-ready', '');

    var slides = Array.prototype.slice.call(root.querySelectorAll('[data-hero-slide]'));
    var dots = Array.prototype.slice.call(root.querySelectorAll('[data-hero-dot]'));
    var track = root.querySelector('[data-hero-track]');
    var prevBtn = root.querySelector('[data-hero-prev]');
    var nextBtn = root.querySelector('[data-hero-next]');
    var pauseBtn = root.querySelector('[data-hero-pause]');
    if (slides.length < 2) return;

    var interval = parseInt(root.getAttribute('data-interval'), 10) || 6000;
    root.style.setProperty('--hero-interval', interval + 'ms');

    var current = 0;
    var cleanupTimer = null;
    var switchToken = 0;
    var stopped = reduceMotion;  // no automatic movement when reduced motion is requested
    var holds = {};              // temporary pauses: hover, focus, hidden tab, off-screen

    // Deferred images: slide 1 loads with the page, the rest after it
    function loadSlide(i) {
      var img = slides[i].querySelector('img[data-src]');
      if (!img) return;
      img.srcset = img.getAttribute('data-srcset');
      img.src = img.getAttribute('data-src');
      img.removeAttribute('data-srcset');
      img.removeAttribute('data-src');
    }
    function loadAll() { slides.forEach(function (_, i) { loadSlide(i); }); }

    function restartProgress() {
      // Re-adding the class restarts the progress-bar animation, i.e. resets the autoplay timer
      root.classList.remove('is-playing');
      void root.offsetWidth;
      if (!stopped) root.classList.add('is-playing');
    }

    function updateHeld() {
      var held = Object.keys(holds).some(function (k) { return holds[k]; });
      root.classList.toggle('is-held', held);
    }

    function show(index) {
      var outgoing = slides[current];
      var incoming = slides[index];
      slides.forEach(function (s) { if (s !== outgoing) s.classList.remove('is-prev'); });
      clearTimeout(cleanupTimer);

      outgoing.classList.remove('is-active');
      outgoing.classList.add('is-prev');
      outgoing.setAttribute('aria-hidden', 'true');
      outgoing.inert = true;

      incoming.classList.add('is-active');
      incoming.removeAttribute('aria-hidden');
      incoming.inert = false;

      cleanupTimer = setTimeout(function () { outgoing.classList.remove('is-prev'); }, 1300);

      dots.forEach(function (dot, i) {
        dot.classList.toggle('is-active', i === index);
        if (i === index) dot.setAttribute('aria-current', 'true');
        else dot.removeAttribute('aria-current');
      });
      current = index;
      restartProgress();
    }

    function goTo(index) {
      index = (index + slides.length) % slides.length;
      if (index === current) { restartProgress(); return; }
      loadSlide(index);
      var token = ++switchToken;
      var img = slides[index].querySelector('.hero-slide-media');
      var proceed = function () { if (token === switchToken) show(index); };
      // Wait (briefly) for the next image so the crossfade never reveals an empty frame
      if (img.complete && img.naturalWidth > 1) proceed();
      else {
        var decoded = img.decode ? img.decode().catch(function () {}) : Promise.resolve();
        Promise.race([decoded, new Promise(function (r) { setTimeout(r, 1500); })]).then(proceed);
      }
    }

    function setStopped(value) {
      stopped = value;
      root.classList.toggle('is-stopped', stopped);
      if (pauseBtn) pauseBtn.setAttribute('aria-label', stopped ? 'Play slideshow' : 'Pause slideshow');
      // Announce slide changes to screen readers only when they are user-driven
      if (track) track.setAttribute('aria-live', stopped ? 'polite' : 'off');
      restartProgress();
    }

    // Autoplay: the active indicator's progress animation finishing advances the slide
    dots.forEach(function (dot) {
      var fill = dot.querySelector('.hero-indicator-fill');
      if (!fill) return;
      fill.addEventListener('animationend', function (e) {
        if (e.animationName === 'hero-progress' && !stopped && dot.classList.contains('is-active')) goTo(current + 1);
      });
    });

    // Manual controls: every manual change resets the timer
    if (prevBtn) prevBtn.addEventListener('click', function () { goTo(current - 1); });
    if (nextBtn) nextBtn.addEventListener('click', function () { goTo(current + 1); });
    dots.forEach(function (dot) {
      dot.addEventListener('click', function () { goTo(parseInt(dot.getAttribute('data-hero-dot'), 10)); });
    });
    if (pauseBtn) {
      if (reduceMotion) pauseBtn.hidden = true;
      else pauseBtn.addEventListener('click', function () { setStopped(!stopped); });
    }

    root.addEventListener('keydown', function (e) {
      if (e.target.closest('a')) return;
      if (e.key === 'ArrowLeft') { e.preventDefault(); goTo(current - 1); }
      if (e.key === 'ArrowRight') { e.preventDefault(); goTo(current + 1); }
    });

    // Drag / swipe (mouse, touch and pen). Dragging scrubs the crossfade towards the
    // neighbouring slide; releasing past the threshold (or with a quick flick) changes slide.
    var drag = null;
    var suppressClick = false;

    function dragTarget(dx) { return dx < 0 ? (current + 1) % slides.length : (current - 1 + slides.length) % slides.length; }

    function clearDragStyles() {
      slides.forEach(function (s) {
        s.style.removeProperty('opacity');
        s.style.removeProperty('visibility');
        s.style.removeProperty('z-index');
        var content = s.querySelector('.hero-content');
        if (content) { content.style.removeProperty('transform'); content.style.removeProperty('opacity'); }
      });
    }

    function renderDrag(dx) {
      var width = track.offsetWidth || 1;
      var progress = Math.min(Math.abs(dx) / (width * 0.55), 1);
      var target = dragTarget(dx);
      slides.forEach(function (s, i) {
        if (i === current) return;
        if (i === target) {
          loadSlide(i);
          s.style.visibility = 'visible';
          s.style.zIndex = '3';
          s.style.opacity = String(progress * 0.92);
        } else {
          s.style.removeProperty('visibility');
          s.style.removeProperty('z-index');
          s.style.opacity = '0';
        }
      });
      var content = slides[current].querySelector('.hero-content');
      if (content) {
        content.style.transform = 'translateX(' + (dx * 0.35).toFixed(1) + 'px)';
        content.style.opacity = String(1 - progress * 0.85);
      }
    }

    function endDrag(e, cancelled) {
      if (!drag) return;
      var d = drag;
      drag = null;
      root.classList.remove('is-dragging');
      holds.drag = false;
      updateHeld();
      if (!d.active) return;              // it was a click or a vertical scroll, not a drag
      suppressClick = true;
      setTimeout(function () { suppressClick = false; }, 0);
      var dx = cancelled ? 0 : d.lastX - d.startX;
      var velocity = Math.abs(dx) / Math.max(performance.now() - d.startTime, 1);  // px per ms
      var width = track.offsetWidth || 1;
      var commit = !cancelled && (Math.abs(dx) > width * 0.18 || (Math.abs(dx) > 40 && velocity > 0.5));
      if (commit) {
        var target = dragTarget(dx);
        clearDragStyles();                // the crossfade continues from the dragged opacity
        goTo(target);
      } else {
        clearDragStyles();                // snaps back (CSS transitions)
        restartProgress();
      }
    }

    track.addEventListener('pointerdown', function (e) {
      if (e.pointerType === 'mouse' && e.button !== 0) return;
      if (drag) return;
      drag = { id: e.pointerId, startX: e.clientX, startY: e.clientY, lastX: e.clientX, startTime: performance.now(), active: false };
    });
    track.addEventListener('pointermove', function (e) {
      if (!drag || e.pointerId !== drag.id) return;
      var dx = e.clientX - drag.startX;
      var dy = e.clientY - drag.startY;
      drag.lastX = e.clientX;
      if (!drag.active) {
        if (Math.abs(dy) > 10 && Math.abs(dy) > Math.abs(dx)) { drag = null; return; } // vertical scroll wins
        if (Math.abs(dx) < 8) return;
        drag.active = true;               // keep the original start: a fast flick may arrive as one big move
        root.classList.add('is-dragging');
        holds.drag = true;
        updateHeld();
        try { track.setPointerCapture(e.pointerId); } catch (err) { /* ignore */ }
      }
      e.preventDefault();
      renderDrag(dx);
    });
    track.addEventListener('pointerup', function (e) { if (drag && e.pointerId === drag.id) endDrag(e, false); });
    track.addEventListener('pointercancel', function (e) { if (drag && e.pointerId === drag.id) endDrag(e, true); });
    // Only the track losing capture ends a drag. On touch, the child under the finger also fires
    // lostpointercapture (when capture moves to the track), and that must be ignored.
    track.addEventListener('lostpointercapture', function (e) {
      if (e.target === track && drag && drag.active && e.pointerId === drag.id) endDrag(e, false);
    });
    // A drag that ends over a button or link must not also "click" it
    track.addEventListener('click', function (e) {
      if (suppressClick) { e.preventDefault(); e.stopPropagation(); suppressClick = false; }
    }, true);
    // Stop the browser's native image/link dragging from hijacking the gesture
    track.addEventListener('dragstart', function (e) { e.preventDefault(); });

    // Temporary pauses
    root.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') { holds.hover = true; updateHeld(); } });
    root.addEventListener('pointerleave', function (e) { if (e.pointerType === 'mouse') { holds.hover = false; updateHeld(); } });
    // Pause for keyboard focus only; a mouse click on an arrow should just reset the timer
    root.addEventListener('focusin', function (e) {
      var keyboard = true;
      try { keyboard = e.target.matches(':focus-visible'); } catch (err) { /* older browsers: keep pausing */ }
      holds.focus = keyboard;
      updateHeld();
    });
    root.addEventListener('focusout', function (e) {
      if (!root.contains(e.relatedTarget)) { holds.focus = false; updateHeld(); }
    });
    document.addEventListener('visibilitychange', function () { holds.hidden = document.hidden; updateHeld(); });
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (entries) {
        holds.offscreen = !entries[0].isIntersecting;
        updateHeld();
      }, { threshold: 0.15 }).observe(root);
    }

    // Start
    setStopped(stopped);
    requestAnimationFrame(function () { root.classList.add('is-ready'); });
    if (document.readyState === 'complete') setTimeout(loadAll, 200);
    else window.addEventListener('load', function () { setTimeout(loadAll, 200); }, { once: true });
  }

  document.querySelectorAll('[data-hero-slider]').forEach(initHeroSlider);

  /* ---------- Card slider (testimonials) ----------
     The track is a native scroll container with snap points, so touch swiping is native.
     This adds Prev/Next buttons, keyboard arrows, mouse dragging and a progress bar.
     Cards per view come from CSS (--per-view: 3 desktop, 2 tablet, 1 phone). */
  function initCardSlider(root) {
    var track = root.querySelector('[data-slider-track]');
    var prevBtn = root.querySelector('[data-slider-prev]');
    var nextBtn = root.querySelector('[data-slider-next]');
    var bar = root.querySelector('[data-slider-bar]');
    var status = root.querySelector('[data-slider-status]');
    var slides = Array.prototype.slice.call(track.children);
    if (!slides.length) return;

    function step() { return slides.length > 1 ? slides[1].offsetLeft - slides[0].offsetLeft : track.clientWidth; }
    function perView() { return Math.max(1, Math.round((track.clientWidth + step() - slides[0].offsetWidth) / step())); }
    function maxIndex() { return Math.max(0, slides.length - perView()); }
    function currentIndex() { return Math.min(maxIndex(), Math.round(track.scrollLeft / step())); }

    function goTo(index, smooth) {
      index = Math.max(0, Math.min(maxIndex(), index));
      track.scrollTo({ left: index * step(), behavior: smooth && !reduceMotion ? 'smooth' : 'auto' });
      return index;
    }

    var lastStatus = '';
    function update() {
      var max = track.scrollWidth - track.clientWidth;
      prevBtn.disabled = track.scrollLeft <= 2;
      nextBtn.disabled = track.scrollLeft >= max - 2;
      var visible = perView();
      if (bar) {
        bar.style.width = (Math.min(1, visible / slides.length) * 100) + '%';
        var ratio = max > 0 ? track.scrollLeft / max : 0;
        bar.style.transform = 'translateX(' + (ratio * (slides.length / visible - 1) * 100) + '%)';
      }
      var first = currentIndex() + 1;
      var last = Math.min(slides.length, first + visible - 1);
      var text = (first === last ? first : first + '–' + last) + ' / ' + slides.length;
      if (status && text !== lastStatus) { status.textContent = text; lastStatus = text; }
      root.classList.toggle('is-static', max <= 2);
    }

    var ticking = false;
    track.addEventListener('scroll', function () {
      if (ticking) return;
      ticking = true;
      requestAnimationFrame(function () { ticking = false; update(); });
    }, { passive: true });

    prevBtn.addEventListener('click', function () { goTo(currentIndex() - 1, true); });
    nextBtn.addEventListener('click', function () { goTo(currentIndex() + 1, true); });
    track.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowLeft') { e.preventDefault(); goTo(currentIndex() - 1, true); }
      if (e.key === 'ArrowRight') { e.preventDefault(); goTo(currentIndex() + 1, true); }
    });

    // Mouse dragging (touch and pen already scroll natively)
    var drag = null;
    var suppressClick = false;
    var settleTimer = null;
    function settle(index) {
      root.classList.add('is-settling');            // keep snapping off until the glide finishes
      goTo(index, true);
      clearTimeout(settleTimer);
      settleTimer = setTimeout(function () { root.classList.remove('is-settling'); }, reduceMotion ? 50 : 650);
    }
    track.addEventListener('pointerdown', function (e) {
      if (e.pointerType !== 'mouse' || e.button !== 0) return;
      drag = { id: e.pointerId, x: e.clientX, left: track.scrollLeft, start: currentIndex(), time: performance.now(), moved: false };
    });
    track.addEventListener('pointermove', function (e) {
      if (!drag || e.pointerId !== drag.id) return;
      var dx = e.clientX - drag.x;
      if (!drag.moved) {
        if (Math.abs(dx) < 6) return;
        drag.moved = true;
        clearTimeout(settleTimer);
        root.classList.remove('is-settling');
        root.classList.add('is-dragging');
        try { track.setPointerCapture(e.pointerId); } catch (err) { /* ignore */ }
      }
      e.preventDefault();
      track.scrollLeft = drag.left - dx;
    });
    function endDrag(e) {
      if (!drag || e.pointerId !== drag.id) return;
      var d = drag;
      drag = null;
      if (!d.moved) return;
      root.classList.remove('is-dragging');
      suppressClick = true;
      setTimeout(function () { suppressClick = false; }, 0);
      var dx = e.clientX - d.x;
      var size = step();
      var fast = Math.abs(dx) / Math.max(performance.now() - d.time, 1) > 0.5;
      var cards = Math.abs(dx) > size * 0.15 || (fast && Math.abs(dx) > 30)
        ? Math.max(1, Math.round(Math.abs(dx) / size)) : 0;
      settle(d.start + (dx < 0 ? cards : -cards));
    }
    track.addEventListener('pointerup', endDrag);
    track.addEventListener('pointercancel', endDrag);
    track.addEventListener('click', function (e) {
      if (suppressClick) { e.preventDefault(); e.stopPropagation(); }
    }, true);
    track.addEventListener('dragstart', function (e) { e.preventDefault(); });

    // Keep a whole card aligned when the layout changes (e.g. rotating a phone)
    var resizeTimer = null;
    window.addEventListener('resize', function () {
      clearTimeout(resizeTimer);
      resizeTimer = setTimeout(function () { goTo(currentIndex(), false); update(); }, 150);
    });

    update();
  }

  document.querySelectorAll('[data-card-slider]').forEach(initCardSlider);

  /* ---------- Mobile navigation ---------- */
  var nav = document.querySelector('[data-nav]');
  var toggle = document.querySelector('[data-nav-toggle]');
  var toggleLabel = document.querySelector('[data-nav-toggle-label]');

  function setNav(open) {
    if (!nav || !toggle) return;
    nav.classList.toggle('is-open', open);
    toggle.setAttribute('aria-expanded', String(open));
    if (toggleLabel) toggleLabel.textContent = open ? 'Close menu' : 'Open menu';
    document.body.classList.toggle('nav-open', open);
    if (lenis) { if (open) lenis.stop(); else lenis.start(); }
    if (open) {
      var first = nav.querySelector('a');
      if (first) first.focus({ preventScroll: true });
    }
  }

  if (nav && toggle) {
    toggle.addEventListener('click', function () {
      setNav(toggle.getAttribute('aria-expanded') !== 'true');
    });
    nav.addEventListener('click', function (e) {
      if (e.target.closest('a')) setNav(false);
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && nav.classList.contains('is-open')) {
        setNav(false);
        toggle.focus();
      }
      // Keep keyboard focus inside the open menu
      if (e.key === 'Tab' && nav.classList.contains('is-open')) {
        var items = [toggle].concat(Array.prototype.slice.call(nav.querySelectorAll('a')));
        var firstEl = items[0];
        var lastEl = items[items.length - 1];
        if (e.shiftKey && document.activeElement === firstEl) { e.preventDefault(); lastEl.focus(); }
        else if (!e.shiftKey && document.activeElement === lastEl) { e.preventDefault(); firstEl.focus(); }
      }
    });
    desktopQuery.addEventListener('change', function (e) {
      if (e.matches) setNav(false);
    });
  }

  /* ---------- Smooth scrolling ----------
     Lenis with the same settings as the Softverses CPL site (lerp 0.1). It only runs for a mouse or trackpad
     without a reduced-motion preference: touch scrolling stays native, and so does everything else if the
     script fails to load (the CSS smooth anchor scrolling then still applies). Lenis drives the real window
     scroll, so the header, reveal and scroll-spy code above and below keep working unchanged. */
  var smoothQuery = window.matchMedia('(any-pointer: fine) and (prefers-reduced-motion: no-preference)');
  var lenisLoad = null;
  var smoothRequest = 0;

  function loadLenis() {
    if (window.Lenis) return Promise.resolve(window.Lenis);
    if (!lenisLoad) {
      lenisLoad = new Promise(function (resolve, reject) {
        var script = document.createElement('script');
        script.src = lenisSrc;
        script.async = true;
        script.onload = function () { if (window.Lenis) resolve(window.Lenis); else reject(new Error('Lenis missing')); };
        script.onerror = reject;
        document.head.appendChild(script);
      }).catch(function (err) { lenisLoad = null; throw err; });
    }
    return lenisLoad;
  }

  function updateSmoothScroll() {
    var request = ++smoothRequest;
    if (!lenisSrc || !smoothQuery.matches) {
      if (lenis) { lenis.destroy(); lenis = null; }
      return;
    }
    loadLenis().then(function (Lenis) {
      if (request !== smoothRequest || lenis) return;  // a newer check won, or it is already running
      lenis = new Lenis({
        autoRaf: true,
        lerp: 0.1,
        // A textarea with its own scrollbar keeps native wheel scrolling
        prevent: function (node) { return node.tagName === 'TEXTAREA' && node.scrollHeight > node.clientHeight; }
      });
      if (document.body.classList.contains('nav-open')) lenis.stop();
    }).catch(function () { /* stay on native scrolling */ });
  }

  updateSmoothScroll();
  smoothQuery.addEventListener('change', updateSmoothScroll);

  // Same-page anchor links: glide to the section (the header offset comes from scroll-padding-top and
  // scroll-margin-top in the CSS), keep the URL and history entry, and move keyboard focus there.
  document.addEventListener('click', function (e) {
    if (!lenis || e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    var link = e.target.closest ? e.target.closest('a[href*="#"]') : null;
    if (!link || (link.target && link.target !== '_self') || link.hasAttribute('download')) return;
    if (link.origin !== location.origin || link.pathname !== location.pathname || link.search !== location.search) return;
    var id;
    try { id = decodeURIComponent(link.hash.slice(1)); } catch (err) { return; }
    var target = id && document.getElementById(id);
    if (!target || !target.getClientRects().length) return;
    e.preventDefault();
    if (link.hash !== location.hash) history.pushState(null, '', link.hash);
    if (!target.hasAttribute('tabindex') && target.tabIndex < 0) {
      target.setAttribute('tabindex', '-1');
      target.addEventListener('blur', function () { target.removeAttribute('tabindex'); }, { once: true });
    }
    target.focus({ preventScroll: true });
    lenis.scrollTo(target);
  }, true);

  // Back/forward: the browser restores the position itself; stop any glide still in progress
  window.addEventListener('popstate', function () { if (lenis) lenis.reset(); });

  /* ---------- Legal pages: table of contents ---------- */
  var legalToc = document.querySelector('[data-legal-toc]');
  if (legalToc) {
    var tocPanel = legalToc.querySelector('[data-legal-toc-panel]');
    var tocLinks = Array.prototype.slice.call(legalToc.querySelectorAll('a[href^="#"]'));

    // Always open beside the article on desktop; a collapsed "On this page" panel on smaller screens
    var syncTocPanel = function () { tocPanel.open = desktopQuery.matches; };
    syncTocPanel();
    desktopQuery.addEventListener('change', syncTocPanel);

    // Small screens: close the panel when a section is chosen. Capture on window so it closes before the
    // smooth-scroll handler measures where the section is.
    window.addEventListener('click', function (e) {
      if (!desktopQuery.matches && e.target.closest && e.target.closest('[data-legal-toc] a')) tocPanel.open = false;
    }, true);

    // A list taller than the window scrolls by itself, natively, instead of moving the page
    var syncTocScroll = function () {
      legalToc.toggleAttribute('data-lenis-prevent', desktopQuery.matches && legalToc.scrollHeight > legalToc.clientHeight + 1);
    };
    syncTocScroll();
    window.addEventListener('resize', syncTocScroll, { passive: true });

    // Highlight the section being read
    if ('IntersectionObserver' in window) {
      var tocTargets = tocLinks.map(function (link) {
        return { link: link, section: document.getElementById(link.getAttribute('href').slice(1)) };
      }).filter(function (t) { return t.section; });
      var setActiveToc = function (section) {
        tocTargets.forEach(function (t) {
          var on = t.section === section;
          t.link.classList.toggle('is-active', on);
          if (on) t.link.setAttribute('aria-current', 'location'); else t.link.removeAttribute('aria-current');
          // Keep the active entry visible when the list scrolls by itself (it never scrolls the page)
          if (on && legalToc.scrollHeight > legalToc.clientHeight) {
            var top = t.link.offsetTop, view = legalToc.clientHeight;
            if (top < legalToc.scrollTop + 40 || top > legalToc.scrollTop + view - 60) legalToc.scrollTop = top - view / 2;
          }
        });
      };
      var tocSpy = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) { if (entry.isIntersecting) setActiveToc(entry.target); });
      }, { rootMargin: '-25% 0px -65% 0px' });
      tocTargets.forEach(function (t) { tocSpy.observe(t.section); });
    }
  }

  /* ---------- Scroll spy for nav links ---------- */
  var navLinks = Array.prototype.slice.call(document.querySelectorAll('.nav-link[href*="#"]'));
  var spyTargets = navLinks
    .map(function (link) {
      var id = link.getAttribute('href').split('#')[1];
      var section = id && document.getElementById(id);
      return section ? { link: link, section: section } : null;
    })
    .filter(Boolean);

  if (spyTargets.length && 'IntersectionObserver' in window) {
    // Watch every top-level section so the highlight clears in sections without a nav link
    var spy = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        navLinks.forEach(function (l) { l.classList.remove('is-active'); l.removeAttribute('aria-current'); });
        var match = spyTargets.find(function (t) { return t.section === entry.target; });
        if (match) { match.link.classList.add('is-active'); match.link.setAttribute('aria-current', 'location'); }
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    document.querySelectorAll('main > section').forEach(function (s) { spy.observe(s); });
  }

  /* ---------- Scroll reveal ---------- */
  var revealEls = document.querySelectorAll('[data-reveal]');
  if (reduceMotion || !('IntersectionObserver' in window)) {
    revealEls.forEach(function (el) { el.classList.add('is-visible'); });
  } else {
    // Stagger siblings that enter together
    var revealer = new IntersectionObserver(function (entries) {
      var batch = entries.filter(function (e) { return e.isIntersecting; });
      batch.forEach(function (entry, index) {
        entry.target.style.setProperty('--reveal-delay', Math.min(index * 0.08, 0.4) + 's');
        entry.target.classList.add('is-visible');
        revealer.unobserve(entry.target);
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.12 });
    revealEls.forEach(function (el) { revealer.observe(el); });
  }

  /* ---------- Tabs (homepage map switch) ---------- */
  document.querySelectorAll('[data-tabs]').forEach(function (group) {
    var tabs = Array.prototype.slice.call(group.querySelectorAll('[role="tab"]'));
    function select(tab, moveFocus) {
      tabs.forEach(function (t) {
        var on = t === tab;
        t.setAttribute('aria-selected', String(on));
        t.tabIndex = on ? 0 : -1;
        document.getElementById(t.getAttribute('aria-controls')).hidden = !on;
      });
      if (moveFocus) tab.focus();
    }
    tabs.forEach(function (tab, i) {
      tab.addEventListener('click', function () { select(tab, false); });
      tab.addEventListener('keydown', function (e) {
        var next = null;
        if (e.key === 'ArrowRight') next = tabs[(i + 1) % tabs.length];
        if (e.key === 'ArrowLeft') next = tabs[(i - 1 + tabs.length) % tabs.length];
        if (e.key === 'Home') next = tabs[0];
        if (e.key === 'End') next = tabs[tabs.length - 1];
        if (next) { e.preventDefault(); select(next, true); }
      });
    });
  });

  /* ---------- Service card "Learn more" disclosure ---------- */
  document.querySelectorAll('[data-service-toggle]').forEach(function (btn) {
    var panel = document.getElementById(btn.getAttribute('aria-controls'));
    if (!panel) return;
    btn.addEventListener('click', function () {
      var open = btn.getAttribute('aria-expanded') === 'true';
      btn.setAttribute('aria-expanded', String(!open));
      panel.hidden = open;
      btn.firstChild.textContent = open ? 'Learn more ' : 'Show less ';
    });
  });

  /* ---------- Preselect a service in the enquiry form ---------- */
  document.querySelectorAll('[data-preselect-service]').forEach(function (link) {
    link.addEventListener('click', function () {
      var box = document.querySelector('[data-enquiry-form] input[name="services"][value="' + link.getAttribute('data-preselect-service') + '"]');
      if (box) {
        box.checked = true;
        box.dispatchEvent(new Event('change', { bubbles: true }));
      }
    });
  });

  /* ---------- FAQ accordion (one open at a time) ---------- */
  document.querySelectorAll('[data-accordion]').forEach(function (accordion) {
    var triggers = accordion.querySelectorAll('.accordion-trigger');
    triggers.forEach(function (trigger) {
      trigger.addEventListener('click', function () {
        var willOpen = trigger.getAttribute('aria-expanded') !== 'true';
        triggers.forEach(function (t) {
          t.setAttribute('aria-expanded', 'false');
          document.getElementById(t.getAttribute('aria-controls')).hidden = true;
        });
        if (willOpen) {
          trigger.setAttribute('aria-expanded', 'true');
          document.getElementById(trigger.getAttribute('aria-controls')).hidden = false;
        }
      });
    });
  });

  /* ---------- Mobile sticky CTA ---------- */
  var mobileCta = document.querySelector('[data-mobile-cta]');
  var hero = document.querySelector('.hero-slider');
  var enquiry = document.getElementById('contact');
  var footer = document.querySelector('.site-footer');
  if (mobileCta && hero && 'IntersectionObserver' in window) {
    var state = { pastHero: false, nearForm: false, nearFooter: false };
    var ctaLinks = mobileCta.querySelectorAll('a');
    var renderCta = function () {
      var show = state.pastHero && !state.nearForm && !state.nearFooter;
      mobileCta.classList.toggle('is-visible', show);
      mobileCta.setAttribute('aria-hidden', String(!show));
      ctaLinks.forEach(function (a) { a.tabIndex = show ? 0 : -1; });
    };
    var watch = function (el, key, invert) {
      if (!el) return;
      new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          state[key] = invert ? !entry.isIntersecting && entry.boundingClientRect.top < 0 : entry.isIntersecting;
        });
        renderCta();
      }).observe(el);
    };
    watch(hero, 'pastHero', true);
    watch(enquiry, 'nearForm', false);
    watch(footer, 'nearFooter', false);
  }

  /* ---------- Enquiry form: client-side validation ---------- */
  var form = document.querySelector('[data-enquiry-form]');
  if (form) {
    var statusBox = form.querySelector('[data-form-status]');
    var emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

    var rules = {
      'f-name': function (el) {
        if (!el.value.trim()) return 'Please enter your full name.';
        if (el.value.trim().length < 2) return 'Please enter your full name.';
      },
      'f-email': function (el) {
        if (!el.value.trim()) return 'Please enter your email address.';
        if (!emailPattern.test(el.value.trim())) return 'Please enter a valid email address, e.g. name@example.com.';
      },
      'f-phone': function (el) {
        var v = el.value.trim();
        if (!v) return 'Please enter a WhatsApp or phone number.';
        var digits = v.replace(/\D/g, '');
        if (!/^[+\d][\d\s()-]*$/.test(v) || digits.length < 8 || digits.length > 15) return 'Please enter a valid number, including the country code.';
      },
      'f-country': function (el) { if (!el.value.trim()) return 'Please tell us which country you live in.'; },
      'f-location': function (el) { if (!el.value.trim()) return 'Please enter the area or address of the property.'; },
      'f-type': function (el) { if (!el.value) return 'Please select the property type.'; },
      'f-services': function (el) { if (!el.querySelector('input:checked')) return 'Please select at least one service.'; },
      'f-frequency': function (el) { if (!el.querySelector('input:checked')) return 'Please choose how often you need the service.'; },
      'f-consent': function (el) { if (!el.checked) return 'Please confirm that we may contact you about this enquiry.'; }
    };

    var showError = function (id, message) {
      var el = document.getElementById(id);
      var errorEl = form.querySelector('[data-error-for="' + id + '"]');
      if (!el) return;
      if (message) el.setAttribute('aria-invalid', 'true');
      else el.removeAttribute('aria-invalid');
      if (errorEl) errorEl.textContent = message || '';
    };

    var validateField = function (id) {
      var el = document.getElementById(id);
      var message = el ? rules[id](el) : '';
      showError(id, message);
      return !message;
    };

    // Re-validate a field once the user has interacted with it
    Object.keys(rules).forEach(function (id) {
      var el = document.getElementById(id);
      if (!el) return;
      var evt = el.tagName === 'FIELDSET' || el.type === 'checkbox' || el.tagName === 'SELECT' ? 'change' : 'blur';
      el.addEventListener(evt, function () {
        if (evt === 'blur' && !el.value && !el.hasAttribute('aria-invalid')) return;
        validateField(id);
      });
      if (evt === 'blur') {
        el.addEventListener('input', function () { if (el.hasAttribute('aria-invalid')) validateField(id); });
      }
    });

    form.addEventListener('submit', function (e) {
      var firstInvalid = null;
      Object.keys(rules).forEach(function (id) {
        if (!validateField(id) && !firstInvalid) firstInvalid = document.getElementById(id);
      });

      if (firstInvalid) {
        e.preventDefault();
        statusBox.className = 'form-status form-status--error';
        statusBox.innerHTML = '<svg class="icon" aria-hidden="true"><use href="#i-alert"></use></svg><p>Please check the highlighted fields and try again.</p>';
        statusBox.hidden = false;
        var focusTarget = firstInvalid.tagName === 'FIELDSET' ? firstInvalid.querySelector('input') : firstInvalid;
        focusTarget.focus({ preventScroll: true });
        firstInvalid.scrollIntoView({ behavior: reduceMotion ? 'auto' : 'smooth', block: 'center' });
        return;
      }

      // No backend yet: be honest and never claim the enquiry was sent.
      if (form.getAttribute('data-backend') !== 'connected') {
        e.preventDefault();
        var name = document.getElementById('f-name').value.trim().split(/\s+/)[0];
        statusBox.className = 'form-status form-status--info';
        statusBox.innerHTML = '<svg class="icon" aria-hidden="true"><use href="#i-info"></use></svg>' +
          '<p><strong>Thank you, ' + escapeHtml(name) + '. Your details are complete, but online enquiries are not connected yet, so nothing has been sent.</strong> ' +
          'Please contact us directly using the details on this page.</p>';
        statusBox.hidden = false;
      }
    });
  }

  function escapeHtml(str) {
    return str.replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
})();
