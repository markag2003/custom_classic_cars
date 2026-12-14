// Builds the page content from config.js. Runs without WebGL, so text,
// navigation, photos and the enquiry form work even if the 3D scene fails.
(function () {
  const C = window.SITE;
  const CALM = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const $ = s => document.querySelector(s);
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const lines = a => a.map(esc).join('<br>');
  const B = C.builds, N = B.length;
  const pad = n => String(n).padStart(2, '0');
  const photo = (p, t) => C.photoDir + p + (t ? '-t' : '') + '.webp' + (C.version ? '?v=' + C.version : '');

  $('.nav').innerHTML =
    `<a class="mark" href="#top" aria-label="${esc(C.brand.name)}, back to top">${esc(C.brand.navMark)}</a>` +
    C.nav.map(n => `<a class="ln" href="${esc(n.href)}">${esc(n.label)}</a>`).join('') +
    `<a class="cta" href="${esc(C.navCta.href)}">${esc(C.navCta.label)}</a>`;
  $('.rail').innerHTML = '<i></i>'.repeat(N + 2);

  const sections = B.map((b, i) => `
  <section class="svc${i % 2 ? ' right' : ''}" id="${esc(b.id)}" aria-labelledby="${esc(b.id)}-h" tabindex="-1">
    <div class="card">
      <div class="k fade">${pad(i + 1)} / ${pad(N)} · ${esc(b.name)}</div>
      <h2 id="${esc(b.id)}-h" data-split>${esc(b.title)}</h2>
      <p data-split>${esc(b.body)}</p>
      <ul class="stats fade">${b.specs.map(([l, v]) => `<li><b>${esc(v)}</b><span>${esc(l)}</span></li>`).join('')}</ul>
      <div class="acts fade"><button type="button" class="cta sm" data-view360="${i}">360° view<span class="sr"> of the ${esc(b.name)}</span></button>${b.details ? `<button type="button" class="ghost" data-sheet="${i}">${esc(C.garage.sheetLabel)}<span class="sr"> for the ${esc(b.name)}</span></button>` : ''}${b.photos.length ? `<button type="button" class="ghost" data-photos="${i}">${esc(C.garage.photosLabel)} <span aria-hidden="true">(${b.photos.length})</span><span class="sr"> of the ${esc(b.name)}</span></button>` : ''}${b.link ? `<a class="ghost" href="${esc(b.link.href)}" target="_blank" rel="noopener">${esc(b.link.label)}<span class="sr"> for the ${esc(b.name)} (opens in a new tab)</span></a>` : ''}</div>
    </div>
  </section>`).join('');

  const band = (C.band.map(esc).join(' <span>·</span> ') + ' <span>·</span> ').repeat(3);
  const E = C.enquiry;
  const field = f => {
    const id = 'f-' + f.name, req = f.required ? ' required aria-required="true"' : '';
    const ac = f.autocomplete ? ` autocomplete="${esc(f.autocomplete)}"` : '';
    const desc = ` aria-describedby="${id}-e"`;
    let ctl;
    if (f.type === 'select') {
      const opts = f.options === 'builds' ? B.map(b => b.name).concat(E.otherOption) : (f.options || []);
      ctl = `<select id="${id}" name="${esc(f.name)}"${req}${desc}><option value="">Choose…</option>${opts.map(o => `<option>${esc(o)}</option>`).join('')}</select>`;
    } else if (f.type === 'textarea') ctl = `<textarea id="${id}" name="${esc(f.name)}"${req}${desc}></textarea>`;
    else ctl = `<input id="${id}" name="${esc(f.name)}" type="${esc(f.type)}"${req}${ac}${desc}>`;
    return `<div class="f${f.type === 'textarea' ? ' full' : ''}"><label for="${id}">${esc(f.label)}${f.required ? ' <span class="req" aria-hidden="true">*</span>' : ''}</label>${ctl}<span class="err" id="${id}-e"></span></div>`;
  };

  const SCN = C.scenes || [];
  const scnBtns = SCN.map(s => `<button type="button" role="radio" data-scn="${esc(s.id)}" aria-checked="false" tabindex="-1">${esc(s.label)}</button>`).join('');
  $('#main').innerHTML = `
  <section class="hero" id="top" aria-labelledby="hero-h">
    <div class="side l">${lines(C.hero.sideLeft)}</div>
    <div class="side r">${lines(C.hero.sideRight)}</div>
    <div class="bot">
      <h1 id="hero-h" data-split>${esc(C.hero.headline)}</h1>
      <a class="cta" href="#enquire">${esc(C.hero.cta)} <span aria-hidden="true">→</span></a>
    </div>
    <div class="cue" aria-hidden="true">${esc(C.hero.cue)}</div>
  </section>
  ${sections}
  <div class="band" aria-hidden="true"><div>${band}</div></div>
  <section class="book" id="auction" aria-labelledby="auction-h" tabindex="-1">
    <h2 id="auction-h" data-split>${esc(C.auction.title)}</h2>
    <div class="row">
      <p data-split>${esc(C.auction.body)}</p>
      <a class="cta" href="#enquire">${esc(C.auction.cta)} <span aria-hidden="true">→</span></a>
    </div>
    ${C.film ? `<div class="film" id="film" tabindex="-1" aria-labelledby="film-h">
      <p class="gt">${esc(C.film.kicker)}</p>
      <div class="fhead">
        <h3 id="film-h">${esc(C.film.title)}</h3>
        <p>${esc(C.film.body)}</p>
      </div>
      <figure class="fv">
        <video src="${esc(C.film.src)}?v=${esc(C.version)}" poster="${esc(C.film.poster)}?v=${esc(C.version)}" controls playsinline muted loop preload="none" aria-describedby="film-cap"></video>
        <figcaption id="film-cap">${esc(C.film.caption)}</figcaption>
      </figure>
      <dl class="fspec">${C.film.specs.map(([k, v]) => `<div><dt>${esc(k)}</dt><dd>${esc(v)}</dd></div>`).join('')}</dl>
    </div>` : ''}
    <div class="garage" id="garage" tabindex="-1" aria-labelledby="garage-h">
      <h3 id="garage-h" class="gt">${esc(C.garage.title)}</h3>
      <ul class="pk" role="list">
        ${B.map((b, i) => `<li class="fade"><article>
          ${b.photos.length ? `<button type="button" class="thumb" data-photos="${i}" aria-label="${esc(C.garage.photosLabel)} of the ${esc(b.name)}"><img src="${photo(b.photos[0], true)}" alt="" loading="lazy" decoding="async"></button>`
            : `<a class="thumb" href="#${esc(b.id)}" aria-label="View the ${esc(b.name)} in 3D"><img src="${photo(b.preview, true)}" alt="" loading="lazy" decoding="async"><span class="tag">${esc(b.previewTag || '3D preview')}</span></a>`}
          <h4>${esc(b.name)}</h4>
          <p>${esc(b.specs.map(s => s[1]).join(' · '))}</p>
          <div class="acts"><button type="button" class="cta sm" data-view360="${i}">360° view<span class="sr"> of the ${esc(b.name)}</span></button>${b.details ? `<button type="button" class="ghost" data-sheet="${i}">${esc(C.garage.sheetLabel)}<span class="sr"> for the ${esc(b.name)}</span></button>` : ''}${b.photos.length ? `<button type="button" class="ghost" data-photos="${i}">${esc(C.garage.photosLabel)}<span class="sr"> of the ${esc(b.name)}</span></button>` : ''}${b.link ? `<a class="ghost" href="${esc(b.link.href)}" target="_blank" rel="noopener">${esc(b.link.label)}<span class="sr"> for the ${esc(b.name)} (opens in a new tab)</span></a>` : ''}</div>
        </article></li>`).join('')}
      </ul>
    </div>
    <div class="appt" id="enquire" tabindex="-1" aria-labelledby="enq-h">
      <h3 id="enq-h">${esc(E.title)}</h3>
      <p class="note">Fields marked * are required.</p>
      <form novalidate>
        ${E.fields.map(field).join('')}
        <div class="actions">
          <button class="cta" type="submit">${esc(E.submit)} <span aria-hidden="true">→</span></button>
          <p class="status" role="status" aria-live="polite"></p>
        </div>
      </form>
    </div>
    <footer>
      <span>${esc(C.brand.footer)}</span>
      <span>3D cars are original models made for this site. Barrett-Jackson is a trademark of its owner; no affiliation is implied.</span>
    </footer>
  </section>
  <dialog class="lb" aria-labelledby="lb-t">
    <div class="lbin">
      <img alt="">
      <div class="lbbar">
        <p id="lb-t"></p>
        <div><button type="button" class="ghost" data-lb="-1" aria-label="Previous photo">←</button><button type="button" class="ghost" data-lb="1" aria-label="Next photo">→</button><button type="button" class="ghost" data-lb="x">Close</button></div>
      </div>
    </div>
  </dialog>
  <div class="v360" role="dialog" aria-modal="true" aria-labelledby="v3-t" hidden>
    <div class="xlabs" aria-hidden="true"></div>
    <div class="v3top"><div><p class="k">360° view</p><h3 id="v3-t"></h3></div><div class="v3r"><div class="scn in" role="radiogroup" aria-label="Setting">${scnBtns}</div><button type="button" class="ghost" data-v3="close">Close</button></div></div>
    <p class="v3hint" aria-hidden="true">Drag to spin · scroll or pinch to zoom</p>
    <div class="v3ctl" role="group" aria-label="View controls">
      <button type="button" data-v3="left" aria-label="Rotate left">⟲</button>
      <button type="button" data-v3="right" aria-label="Rotate right">⟳</button>
      <button type="button" data-v3="up" aria-label="Look from higher">↑</button>
      <button type="button" data-v3="down" aria-label="Look from lower">↓</button>
      <button type="button" data-v3="out" aria-label="Zoom out">−</button>
      <button type="button" data-v3="in" aria-label="Zoom in">+</button>
      <button type="button" data-v3="auto" aria-pressed="true" class="wide">Auto-spin</button>
      <button type="button" data-v3="top" aria-pressed="false" class="wide" hidden>Top up</button>
      <button type="button" data-v3="explode" aria-pressed="false" class="wide" hidden>Exploded view</button>
    </div>
  </div>
  <dialog class="sheet" aria-labelledby="sh-t">
    <div class="shhead"><div><p class="k">Build sheet</p><h3 id="sh-t"></h3></div><button type="button" class="ghost" data-sh="x">Close</button></div>
    <p class="shsum"></p>
    <div class="shgrid"></div>
    <div class="acts"><button type="button" class="ghost" data-sh="photos">Photos</button><a class="cta sm" href="#enquire" data-sh="ask">Ask about this car</a></div>
  </dialog>`;

  const fv = document.querySelector('.fv video');
  if (fv && !CALM && 'IntersectionObserver' in window) {
    let user = false;
    fv.addEventListener('pause', () => { if (fv.dataset.auto !== '1') user = true; fv.dataset.auto = ''; });
    new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting && !user) { fv.preload = 'auto'; fv.play().catch(() => {}); }
      else if (!e.isIntersecting && !fv.paused) { fv.dataset.auto = '1'; fv.pause(); }
    }), { threshold: 0.5 }).observe(fv);
  }

  $('.fallback').style.backgroundImage = `url("${C.assets.fallback}")`;

  if (!CALM) {
    document.querySelectorAll('[data-split]').forEach(el => {
      const txt = el.textContent.trim();
      el.setAttribute('aria-label', txt);
      el.innerHTML = txt.split(/\s+/).map((w, i) => `<span class="w" aria-hidden="true"><span style="--i:${i}">${esc(w)}</span></span>`).join(' ');
    });
    const io = new IntersectionObserver(es => es.forEach(e => e.isIntersecting && e.target.classList.add('in')), { threshold: 0.15 });
    document.querySelectorAll('.card, .book, .pk li').forEach(el => io.observe(el));
  } else document.querySelectorAll('.card, .book, .pk li, .hero').forEach(el => el.classList.add('in'));

  /* photo viewer */
  const lb = $('.lb'), img = lb.querySelector('img'), cap = $('#lb-t');
  let cur = 0, idx = 0, opener = null;
  function show() {
    const b = B[cur], p = b.photos[idx];
    img.src = photo(p); img.alt = `${b.name}, photo ${idx + 1} of ${b.photos.length}`;
    cap.textContent = `${b.name} · ${idx + 1} / ${b.photos.length}`;
    lb.querySelectorAll('[data-lb="-1"],[data-lb="1"]').forEach(x => x.hidden = b.photos.length < 2);
  }
  document.addEventListener('click', e => {
    const t = e.target.closest('[data-photos]');
    if (t) { opener = t; cur = +t.dataset.photos; idx = 0; show(); lb.showModal(); return; }
    const c = e.target.closest('[data-lb]');
    if (c) { const v = c.dataset.lb; if (v === 'x') lb.close(); else { const n = B[cur].photos.length; idx = (idx + +v + n) % n; show(); } }
  });
  lb.addEventListener('click', e => { if (e.target === lb) lb.close(); });
  lb.addEventListener('keydown', e => { if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { const n = B[cur].photos.length; idx = (idx + (e.key === 'ArrowRight' ? 1 : -1) + n) % n; show(); } });
  lb.addEventListener('close', () => opener && opener.focus());

  /* 360° view overlay (the 3D scene listens for ccc:360 events) */
  document.body.append($('.v360'));   // outside <main>, which is hidden while the view is open
  const v3 = $('.v360'), v3auto = v3.querySelector('[data-v3="auto"]');
  let v3opener = null, v3cur = 0; const topState = {};
  const setAuto = on => v3auto.setAttribute('aria-pressed', String(on));
  function open360(i, from) {
    v3opener = from || null;
    $('#v3-t').textContent = B[i].name;
    const tb = v3.querySelector('[data-v3="top"]'); tb.hidden = !(B[i].car && B[i].car.top);
    const up = !!topState[i]; tb.setAttribute('aria-pressed', String(up)); tb.textContent = up ? 'Top down' : 'Top up'; v3cur = i;
    const xb = v3.querySelector('[data-v3="explode"]'); xb.hidden = !(B[i].car && B[i].car.explode); xb.setAttribute('aria-pressed', 'false'); xb.textContent = 'Exploded view';
    v3.hidden = false; document.body.classList.add('in360'); document.documentElement.classList.add('lock');
    setAuto(!CALM);
    dispatchEvent(new CustomEvent('ccc:360', { detail: i }));
    if (CALM) dispatchEvent(new CustomEvent('ccc:360ctl', { detail: 'auto' }));
    v3.querySelector('[data-v3="close"]').focus();
  }
  function close360() {
    if (v3.hidden) return;
    v3.hidden = true; document.body.classList.remove('in360'); document.documentElement.classList.remove('lock');
    dispatchEvent(new CustomEvent('ccc:360', { detail: null }));
    v3opener && v3opener.focus({ preventScroll: true });
  }
  addEventListener('ccc:360auto', e => setAuto(e.detail));
  document.addEventListener('click', e => {
    const t = e.target.closest('[data-view360]');
    if (t) { open360(+t.dataset.view360, t); return; }
    const c = e.target.closest('[data-v3]');
    if (!c) return;
    const a = c.dataset.v3;
    if (a === 'close') return close360();
    if (a === 'explode') {
      const on = c.getAttribute('aria-pressed') !== 'true';
      c.setAttribute('aria-pressed', String(on)); c.textContent = on ? 'Put together' : 'Exploded view';
      dispatchEvent(new CustomEvent('ccc:360ctl', { detail: on ? 'xon' : 'xoff' })); return;
    }
    if (a === 'top') {
      const up = !topState[v3cur]; topState[v3cur] = up;
      c.setAttribute('aria-pressed', String(up)); c.textContent = up ? 'Top down' : 'Top up';
      dispatchEvent(new CustomEvent('ccc:360ctl', { detail: up ? 'topon' : 'topoff' })); return;
    }
    if (a === 'auto') setAuto(v3auto.getAttribute('aria-pressed') !== 'true'); else setAuto(false);
    dispatchEvent(new CustomEvent('ccc:360ctl', { detail: a }));
  });
  document.addEventListener('keydown', e => {
    if (v3.hidden) return;
    const map = { ArrowLeft: 'left', ArrowRight: 'right', ArrowUp: 'up', ArrowDown: 'down', '+': 'in', '=': 'in', '-': 'out' };
    if (e.key === 'Escape') { e.preventDefault(); close360(); return; }
    if (map[e.key] && !(e.target.closest && e.target.closest('input,textarea,select'))) { e.preventDefault(); setAuto(false); dispatchEvent(new CustomEvent('ccc:360ctl', { detail: map[e.key] })); }
    if (e.key === 'Tab') {   // keep focus inside the overlay
      const f = [...v3.querySelectorAll('button')]; const i = f.indexOf(document.activeElement);
      e.preventDefault(); f[(i + (e.shiftKey ? -1 : 1) + f.length) % f.length].focus();
    }
  });

  /* setting switcher: studio, lakeside, workshop */
  window.CCC = window.CCC || {};
  if (SCN.length) {
    const g = document.createElement('div'); g.className = 'scn'; g.setAttribute('role', 'radiogroup'); g.setAttribute('aria-label', 'Setting'); g.innerHTML = scnBtns;
    document.body.append(g);
    const ids = SCN.map(s => s.id);
    let cur0 = new URLSearchParams(location.search).get('scene');
    if (!ids.includes(cur0)) { try { cur0 = localStorage.getItem('ccc-scene'); } catch (e) { cur0 = null; } }
    if (!ids.includes(cur0)) cur0 = ids[0];
    const mark = id => document.querySelectorAll('[data-scn]').forEach(b => { const on = b.dataset.scn === id; b.setAttribute('aria-checked', String(on)); b.tabIndex = on ? 0 : -1; });
    const pick = (id, focus) => {
      mark(id); window.CCC.scene = id;
      try { localStorage.setItem('ccc-scene', id); } catch (e) {}
      dispatchEvent(new CustomEvent('ccc:scene', { detail: id }));
      if (focus) focus.focus();
    };
    window.CCC.scene = cur0; mark(cur0);
    document.addEventListener('click', e => { const b = e.target.closest('[data-scn]'); if (b) pick(b.dataset.scn); });
    document.addEventListener('keydown', e => {
      const b = e.target.closest && e.target.closest('[data-scn]'); if (!b || !['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown'].includes(e.key)) return;
      e.preventDefault(); e.stopPropagation();
      const k = ids.indexOf(b.dataset.scn), n = ids[(k + (e.key === 'ArrowLeft' || e.key === 'ArrowUp' ? -1 : 1) + ids.length) % ids.length];
      pick(n, b.parentElement.querySelector(`[data-scn="${n}"]`));
    }, true);
  }

  /* build sheet */
  const sh = $('.sheet');
  let shI = 0, shOpener = null;
  document.addEventListener('click', e => {
    const t = e.target.closest('[data-sheet]');
    if (t) {
      shOpener = t; shI = +t.dataset.sheet; const b = B[shI], d = b.details;
      $('#sh-t').textContent = b.name;
      sh.querySelector('.shsum').textContent = d.summary || '';
      sh.querySelector('.shgrid').innerHTML = d.groups.map(([h, items]) => `<section><h4>${esc(h)}</h4><ul>${items.map(x => `<li>${esc(x)}</li>`).join('')}</ul></section>`).join('');
      sh.querySelector('[data-sh="photos"]').hidden = !b.photos.length;
      sh.showModal(); return;
    }
    const c = e.target.closest('[data-sh]');
    if (!c) return;
    const v = c.dataset.sh;
    if (v === 'x') sh.close();
    if (v === 'photos') { if (!B[shI].photos.length) return; sh.close(); cur = shI; idx = 0; opener = shOpener; show(); lb.showModal(); }
    if (v === 'ask') { sh.close(); const sel = document.getElementById('f-car'); if (sel) sel.value = B[shI].name; }
  });
  sh.addEventListener('click', e => { if (e.target === sh) sh.close(); });
  sh.addEventListener('close', () => { if (!lb.open && shOpener) shOpener.focus(); });

  /* enquiry form: honest states only */
  const form = $('.appt form'), status = form.querySelector('.status'), btn = form.querySelector('button[type=submit]');
  const setStatus = (msg, cls) => { status.textContent = msg; status.className = 'status' + (cls ? ' ' + cls : ''); };
  function check(el) {
    const e = document.getElementById(el.id + '-e');
    let msg = '';
    if (el.validity.valueMissing) msg = 'Please fill this in.';
    else if (el.validity.typeMismatch && el.type === 'email') msg = 'Please enter a valid email address.';
    else if (!el.validity.valid) msg = 'Please check this field.';
    el.setAttribute('aria-invalid', msg ? 'true' : 'false');
    e.textContent = msg;
    return !msg;
  }
  form.querySelectorAll('input,select,textarea').forEach(el => el.addEventListener('blur', () => { if (el.getAttribute('aria-invalid')) check(el); }));
  form.addEventListener('submit', async ev => {
    ev.preventDefault();
    const els = [...form.querySelectorAll('input,select,textarea')];
    const bad = els.filter(el => !check(el));
    if (bad.length) { setStatus(`Please fix ${bad.length} field${bad.length > 1 ? 's' : ''} above.`, 'bad'); bad[0].focus(); return; }
    if (!E.endpoint) { setStatus(E.notConnected, ''); return; }
    btn.disabled = true; setStatus(E.sending, '');
    try {
      const r = await fetch(E.endpoint, { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify(Object.fromEntries(new FormData(form))) });
      if (!r.ok) throw new Error(r.status);
      form.reset(); els.forEach(el => el.removeAttribute('aria-invalid'));
      setStatus(E.success, 'ok');
    } catch (e) { setStatus(E.error, 'bad'); }
    finally { btn.disabled = false; }
  });

  /* navigation: plain anchors; app.js upgrades to camera flights */
  function focusTarget(href) { const el = href === '#top' ? $('#main') : document.querySelector(href); el && el.focus({ preventScroll: true }); }
  window.CCC = Object.assign(window.CCC || {}, {
    focusTarget,
    goto(href, smooth) {
      const el = href === '#top' ? document.body : document.querySelector(href);
      if (!el) return;
      el.scrollIntoView({ behavior: smooth && !CALM ? 'smooth' : 'auto', block: 'start' });
      focusTarget(href);
    },
    fail() {
      if (document.body.classList.contains('nogl')) return;
      document.body.classList.add('nogl', 'go', 'on');
      document.querySelector('.hero').classList.add('in');
    },
  });
  document.addEventListener('click', e => {
    const a = e.target.closest('a[href^="#"]');
    if (!a || a.classList.contains('skip')) return;
    e.preventDefault();
    (window.CCC.nav || window.CCC.goto)(a.getAttribute('href'), true);
  });
  setTimeout(() => { if (!document.body.classList.contains('go')) window.CCC.fail(); }, 20000);
})();
