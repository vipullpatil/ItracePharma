/* i-Trace site script — shared by every page. Each block runs only if its elements exist. */
(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const hdr = $('#top');

  /* ---------- header shadow on scroll ---------- */
  if (hdr) {
    const onScroll = () => hdr.classList.toggle('scrolled', scrollY > 20);
    addEventListener('scroll', onScroll, { passive: true }); onScroll();
  }

  /* ---------- theme toggle ---------- */
  const root = document.documentElement, tb = $('#themeBtn');
  if (tb) {
    const sync = () => tb.setAttribute('aria-label', root.dataset.theme === 'light' ? 'Switch to dark mode' : 'Switch to light mode');
    sync();
    tb.addEventListener('click', () => {
      const t = root.dataset.theme === 'light' ? 'dark' : 'light';
      root.dataset.theme = t;
      try { localStorage.setItem('itrace-theme', t); } catch (e) {}
      sync();
    });
  }

  /* ---------- view toggle (standard / compact) ---------- */
  const vb = $('#viewBtn');
  if (vb) {
    const syncV = () => vb.setAttribute('aria-label', root.dataset.view === 'compact' ? 'Switch to standard view' : 'Switch to compact view');
    syncV();
    vb.addEventListener('click', () => {
      const v = root.dataset.view === 'compact' ? 'standard' : 'compact';
      root.dataset.view = v;
      try { localStorage.setItem('itrace-view', v); localStorage.removeItem('itrace-font'); } catch (e) {}
      syncV();
    });
  }

  /* ---------- dropdown menus ---------- */
  const dds = $$('.has-dd');
  const closeAll = except => dds.forEach(li => { if (li !== except) { li.classList.remove('open'); const b = $('.dd-btn', li); if (b) b.setAttribute('aria-expanded', 'false'); } });
  dds.forEach(li => {
    const btn = $('.dd-btn', li);
    btn.addEventListener('click', e => {
      e.stopPropagation();
      const open = !li.classList.contains('open');
      closeAll(li);
      li.classList.toggle('open', open);
      btn.setAttribute('aria-expanded', open);
    });
  });
  document.addEventListener('click', e => { if (!e.target.closest('.has-dd')) closeAll(); });
  document.addEventListener('keydown', e => {
    if (e.key !== 'Escape') return;
    const li = document.activeElement && document.activeElement.closest('.has-dd');
    closeAll();
    if (li) $('.dd-btn', li).focus();
  });

  /* ---------- mobile menu ---------- */
  const burger = $('#burger'), menu = $('#menu');
  if (burger && menu) {
    const setMenu = open => {
      menu.style.top = hdr.offsetHeight + 'px';
      menu.classList.toggle('open', open);
      burger.setAttribute('aria-expanded', open);
      burger.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    };
    burger.addEventListener('click', () => setMenu(!menu.classList.contains('open')));
    menu.addEventListener('click', e => { if (e.target.closest('a')) setMenu(false); });
  }

  /* ---------- in-page sub-navigation: highlight current section ---------- */
  const snLinks = $$('.subnav a[href^="#"]');
  if (snLinks.length && 'IntersectionObserver' in window) {
    const map = new Map(snLinks.map(a => [a.getAttribute('href').slice(1), a]));
    const io = new IntersectionObserver(es => es.forEach(e => {
      if (!e.isIntersecting) return;
      snLinks.forEach(a => a.classList.remove('on'));
      const a = map.get(e.target.id); if (a) a.classList.add('on');
    }), { rootMargin: '-40% 0px -55% 0px' });
    map.forEach((a, id) => { const el = document.getElementById(id); if (el) io.observe(el); });
  }

  /* ---------- hero slider ---------- */
  const slides = $$('.slide'), ctrl = $('#slCtrl');
  if (slides.length && ctrl) {
    const bgs = $$('.hero-bg img'), dots = $$('button', ctrl), DUR = 6500, heroEl = $('.hero');
    let cur = 0, timer = null, paused = false;
    const show = i => {
      cur = (i + slides.length) % slides.length;
      slides.forEach((s, k) => { s.classList.toggle('on', k === cur); s.setAttribute('aria-hidden', k !== cur); });
      bgs.forEach((b, k) => b.classList.toggle('on', k === cur));
      dots.forEach((d, k) => { d.setAttribute('aria-current', k === cur); if (k === cur) { d.style.animation = 'none'; void d.offsetWidth; d.style.animation = ''; } });
    };
    const play = () => { clearInterval(timer); if (!reduce && !paused) timer = setInterval(() => show(cur + 1), DUR); };
    const pause = v => { paused = v; ctrl.classList.toggle('paused', v || reduce); v ? clearInterval(timer) : play(); };
    ctrl.style.setProperty('--dur', DUR + 'ms');
    if (reduce) ctrl.classList.add('paused');
    dots.forEach((d, k) => d.addEventListener('click', () => { show(k); play(); }));
    heroEl.addEventListener('mouseenter', () => pause(true)); heroEl.addEventListener('mouseleave', () => pause(false));
    heroEl.addEventListener('focusin', () => pause(true)); heroEl.addEventListener('focusout', () => pause(false));
    show(0); play();
  }

  /* ---------- spectrum ---------- */
  const bars = $('#bars'), sp = $('#spectrum');
  if (bars && sp) {
    const N = 72, peaks = [{ x: .19, h: .92, lab: 'NDMA <b>[M+H]⁺</b> 75.055' }, { x: .40, h: .64, lab: 'NDEA <b>[M+H]⁺</b> 103.087' }, { x: .72, h: .48 }];
    const frag = document.createDocumentFragment();
    for (let i = 0; i < N; i++) {
      const x = i / N; let h = .04 + Math.random() * .08, hi = false;
      peaks.forEach(p => { const d = Math.exp(-Math.pow((x - p.x) / .012, 2)) * p.h; if (d > .15) hi = true; h = Math.max(h, d); });
      if (Math.random() < .08) h += Math.random() * .18;
      const el = document.createElement('i'); el.style.height = (h * 100).toFixed(1) + '%';
      el.style.animationDelay = (reduce ? 0 : i * 12) + 'ms'; if (!hi) el.className = 'lo'; frag.appendChild(el);
    }
    bars.appendChild(frag);
    peaks.filter(p => p.lab).forEach(p => { const t = document.createElement('span'); t.className = 'peak'; t.innerHTML = p.lab; t.style.left = (p.x * 100 + .6) + '%'; t.style.top = ((1 - p.h) * 100) + '%'; sp.appendChild(t); });
  }

  /* ---------- technique marquee ---------- */
  const mq = $('#mq');
  if (mq) { const tech = ['LC-MS/MS', 'GC-MS/MS', 'ICP-MS', 'SEM-EDS', 'HPLC', 'FTIR', 'UV']; mq.innerHTML = [...tech, ...tech].map((t, i) => `<span class="${i % 2 ? '' : 'on'}">${t}</span>`).join(''); }

  /* ---------- stats count-up ---------- */
  const since = new Date(2020, 8, 1), nowD = new Date();
  const yrs = nowD.getFullYear() - since.getFullYear() - (nowD.getMonth() < since.getMonth() ? 1 : 0);
  $$('[data-count]').forEach(el => {
    const target = el.dataset.count === 'years' ? yrs : +el.dataset.count, suf = el.dataset.suffix || '';
    el.textContent = target.toLocaleString('en-US') + suf;
    if (reduce || !('IntersectionObserver' in window)) return;
    el.textContent = '0' + suf;
    const o = new IntersectionObserver(([e]) => {
      if (!e.isIntersecting) return; o.disconnect(); const t0 = performance.now();
      const tick = t => { const k = Math.min(1, (t - t0) / 1400), v = Math.round(target * (1 - Math.pow(1 - k, 3))); el.textContent = v.toLocaleString('en-US') + suf; if (k < 1) requestAnimationFrame(tick); };
      requestAnimationFrame(tick);
    }, { threshold: .5 }); o.observe(el);
  });

  /* ---------- founders accordion ---------- */
  const people = $$('.founder .person');
  people.forEach(btn => btn.addEventListener('click', () => {
    const open = btn.getAttribute('aria-expanded') !== 'true';
    people.forEach(o => { o.setAttribute('aria-expanded', 'false'); document.getElementById(o.getAttribute('aria-controls')).hidden = true; });
    btn.setAttribute('aria-expanded', open); document.getElementById(btn.getAttribute('aria-controls')).hidden = !open;
  }));

  /* ---------- service flip cards ---------- */
  $$('[data-flip]').forEach(card => {
    const front = $('.front', card), back = $('.back', card);
    const setFlip = on => {
      card.classList.toggle('flipped', on); front.inert = on; back.inert = !on;
      setTimeout(() => (on ? $('.back-btn', back) : $('.flip-btn:not(.back-btn)', front)).focus({ preventScroll: true }), reduce ? 0 : 350);
    };
    card.addEventListener('click', e => {
      if (e.target.closest('.go,a')) return;
      if (e.target.closest('.flip-btn')) { setFlip(!card.classList.contains('flipped')); return; }
      if (!card.classList.contains('flipped')) setFlip(true);
    });
  });

  /* ---------- card spotlight ---------- */
  $$('.svc,.hcard').forEach(c => c.addEventListener('pointermove', e => { const r = c.getBoundingClientRect(); c.style.setProperty('--mx', (e.clientX - r.left) + 'px'); c.style.setProperty('--my', (e.clientY - r.top) + 'px'); }));

  /* ---------- certificate viewer ---------- */
  const dlg = $('#certDlg');
  if (dlg) {
    const dImg = $('#certDlgImg'), dT = $('#certDlgT');
    $$('button.cert-img').forEach(b => b.addEventListener('click', () => {
      const im = $('img', b); if (!im || b.classList.contains('noimg')) return;
      dImg.src = im.currentSrc || im.src; dImg.alt = im.alt; dT.textContent = $('h3', b.closest('.cert')).textContent;
      if (dlg.showModal) dlg.showModal(); else window.open(dImg.src, '_blank');
    }));
    $('#certDlgX').addEventListener('click', () => dlg.close());
    dlg.addEventListener('click', e => { if (e.target === dlg) dlg.close(); });
  }

  /* ---------- form storage (Supabase) with email fallback ---------- */
  const CFG = window.ITRACE_CONFIG || {};
  const DB = CFG.supabaseUrl && CFG.supabaseAnonKey ? CFG.supabaseUrl.replace(/\/$/, '') : '';
  const authH = () => { const h = { apikey: CFG.supabaseAnonKey }; if (/^eyJ/.test(CFG.supabaseAnonKey)) h.Authorization = 'Bearer ' + CFG.supabaseAnonKey; return h; };
  const loadedAt = Date.now();
  async function saveRow(table, row) {
    const r = await fetch(`${DB}/rest/v1/${table}`, { method: 'POST', headers: Object.assign({ 'Content-Type': 'application/json', Prefer: 'return=minimal' }, authH()), body: JSON.stringify(row) });
    if (!r.ok) { const j = await r.json().catch(() => ({})); const e = new Error(j.message || 'save failed'); e.status = r.status; throw e; }
  }
  async function uploadCV(file) {
    const safe = file.name.toLowerCase().replace(/[^a-z0-9.\-]+/g, '-').replace(/-+/g, '-').slice(-60);
    const rnd = (crypto.randomUUID ? crypto.randomUUID() : Date.now().toString(36) + Math.random().toString(36).slice(2));
    const path = `${new Date().toISOString().slice(0, 7)}/${rnd}-${safe}`;
    const r = await fetch(`${DB}/storage/v1/object/cvs/${path}`, { method: 'POST', headers: Object.assign({ 'Content-Type': file.type || 'application/octet-stream', 'x-upsert': 'false' }, authH()), body: file });
    if (!r.ok) throw new Error('upload failed');
    return path;
  }
  const clip = (v, n) => (v == null ? '' : String(v)).trim().slice(0, n) || null;
  const isBot = f => (f.querySelector('input[name=website]') || {}).value || Date.now() - loadedAt < 2500;
  function doneMsg(form, html) {
    form.innerHTML = `<div class="form-done" role="status" tabindex="-1"><span class="badge ok">Received</span>${html}</div>`;
    const d = form.querySelector('.form-done'); if (d) { d.focus({ preventScroll: true }); d.scrollIntoView({ block: 'center', behavior: reduce ? 'auto' : 'smooth' }); }
  }
  // Show storage-mode wording when the database is configured
  if (DB) {
    $$('[data-db-note]').forEach(n => { n.textContent = n.dataset.dbNote; });
    $$('[data-db-label]').forEach(b => { b.firstChild.textContent = b.dataset.dbLabel + ' '; });
    $$('[data-db-only]').forEach(n => { n.hidden = false; });
  }

  /* ---------- quote form ---------- */
  const qf = $('#quoteForm');
  if (qf) {
    const want = new URLSearchParams(location.search).get('study');
    if (want) { const r = $$('input[name=study]', qf).find(i => i.value === want); if (r) r.checked = true; }
    const st = $('#formStatus');
    qf.addEventListener('submit', async e => {
      e.preventDefault();
      const bad = ['f-name', 'f-co', 'f-mail', 'f-msg'].map(id => document.getElementById(id)).find(i => !i.value.trim() || (i.type === 'email' && !i.checkValidity()));
      if (bad) { st.textContent = '› Please complete the required fields.'; bad.focus(); return; }
      if (!$('#f-ok').checked) { st.textContent = '› Please accept the data consent to continue.'; return; }
      const d = new FormData(qf);
      const body = [`Study type: ${d.get('study')}`, `Name: ${d.get('name')}`, `Company: ${d.get('company')}`, `Email: ${d.get('email')}`,
        `Phone: ${d.get('phone') || '-'}`, `Product / dosage form: ${d.get('product') || '-'}`, `Target market: ${d.get('market') || '-'}`, '', 'Details:', d.get('message')].join('\n');
      const mail = `mailto:bd@itracepharma.com?subject=${encodeURIComponent('Study quote request — ' + d.get('study'))}&body=${encodeURIComponent(body)}`;
      if (!DB) { location.href = mail; st.textContent = '› Your email app should open with the request ready to send.'; return; }
      if (isBot(qf)) { doneMsg(qf, '<h3>Thank you.</h3>'); return; }
      const btn = qf.querySelector('button[type=submit]'); btn.disabled = true; st.textContent = '› Sending…';
      try {
        await saveRow('quote_requests', { study: clip(d.get('study'), 100), name: clip(d.get('name'), 120), company: clip(d.get('company'), 160), email: clip(d.get('email'), 200),
          phone: clip(d.get('phone'), 40), product: clip(d.get('product'), 200), market: clip(d.get('market'), 60), message: clip(d.get('message'), 5000) });
        doneMsg(qf, `<h3>Thank you, ${String(d.get('name')).split(' ')[0].replace(/[<>&"']/g, '')}. Your study request is in.</h3><p>Our business development team will reply to <b>${String(d.get('email')).replace(/[<>&"']/g, '')}</b> with scope and pricing, usually within one working day. For anything urgent, call <a href="tel:+919096335375">+91-9096335375</a>.</p>`);
      } catch (err) {
        btn.disabled = false;
        st.innerHTML = err.status === 400 && /many/i.test(err.message) ? '› You have sent several requests already. Please wait a while, or call us.' : `› Could not send right now. <a href="${mail}">Send it by email instead</a> or call +91-9096335375.`;
      }
    });
  }

  /* ---------- careers form ---------- */
  const cf = $('#careerForm');
  if (cf) {
    const st = $('.form-status', cf);
    cf.addEventListener('submit', async e => {
      e.preventDefault();
      const bad = ['c-name', 'c-mail', 'c-role'].map(id => document.getElementById(id)).find(i => !i.value.trim() || (i.type === 'email' && !i.checkValidity()));
      if (bad) { st.textContent = '› Please complete the required fields.'; bad.focus(); return; }
      if (!$('#c-ok').checked) { st.textContent = '› Please accept the data consent to continue.'; return; }
      const d = new FormData(cf);
      const body = [`Name: ${d.get('name')}`, `Email: ${d.get('email')}`, `Phone: ${d.get('phone') || '-'}`, `Area of interest: ${d.get('role')}`,
        `Qualification: ${d.get('qualification') || '-'}`, `Experience (years): ${d.get('experience') || '-'}`, '', 'About me:', d.get('message') || '-', '', '[Please attach your CV to this email]'].join('\n');
      const mail = `mailto:bd@itracepharma.com?subject=${encodeURIComponent('Job application — ' + d.get('role') + ' — ' + d.get('name'))}&body=${encodeURIComponent(body)}`;
      if (!DB) { location.href = mail; st.textContent = '› Your email app should open. Attach your CV, then send.'; return; }
      const fileIn = $('#c-cv'), file = fileIn && fileIn.files[0];
      if (file) {
        const okType = /\.(pdf|docx?)$/i.test(file.name);
        if (!okType) { st.textContent = '› Please upload your CV as a PDF or Word file.'; fileIn.focus(); return; }
        if (file.size > 5 * 1024 * 1024) { st.textContent = '› Your CV is over 5 MB. Please upload a smaller file.'; fileIn.focus(); return; }
      }
      if (isBot(cf)) { doneMsg(cf, '<h3>Thank you.</h3>'); return; }
      const btn = cf.querySelector('button[type=submit]'); btn.disabled = true; st.textContent = file ? '› Uploading your CV…' : '› Sending…';
      try {
        const cv = file ? await uploadCV(file) : null;
        await saveRow('job_applications', { name: clip(d.get('name'), 120), email: clip(d.get('email'), 200), phone: clip(d.get('phone'), 40), role: clip(d.get('role'), 100),
          qualification: clip(d.get('qualification'), 200), experience: clip(d.get('experience'), 20), message: clip(d.get('message'), 5000), cv_path: cv });
        doneMsg(cf, `<h3>Thank you, ${String(d.get('name')).split(' ')[0].replace(/[<>&"']/g, '')}. Your application is in.</h3><p>${cv ? 'We have your CV. ' : 'You can also email your CV to <a href="mailto:bd@itracepharma.com">bd@itracepharma.com</a>. '}We will contact you if there is a suitable role.</p>`);
      } catch (err) {
        btn.disabled = false;
        st.innerHTML = err.status === 400 && /many/i.test(err.message) ? '› You have applied several times already. Please wait a while.' : `› Could not send right now. <a href="${mail}">Apply by email instead</a> and attach your CV.`;
      }
    });
  }

  /* ---------- reveal on scroll ---------- */
  const rv = $$('.rv');
  if (reduce || !('IntersectionObserver' in window)) rv.forEach(e => e.classList.add('in'));
  else {
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { threshold: .12 });
    rv.forEach((e, i) => { e.style.transitionDelay = ((i % 3) * 70) + 'ms'; io.observe(e); });
  }

  /* ---------- back to top ---------- */
  $$('a.to-top').forEach(a => a.addEventListener('click', e => {
    e.preventDefault();
    window.scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' });
    history.replaceState(null, '', location.pathname + location.search);
    const skip = $('.skip'); if (skip) skip.focus({ preventScroll: true });
  }));

  /* ---------- open now (IST) + year ---------- */
  const on = $('#openNow');
  if (on) {
    const now = new Date(new Date().toLocaleString('en-US', { timeZone: 'Asia/Kolkata' }));
    const mins = now.getHours() * 60 + now.getMinutes(), open = now.getDay() !== 0 && mins >= 570 && mins < 1110;
    on.textContent = open ? 'Open now' : 'Closed now'; on.style.color = open ? 'var(--acid)' : 'var(--mute)';
  }
  const yr = $('#yr'); if (yr) yr.textContent = new Date().getFullYear();
})();
