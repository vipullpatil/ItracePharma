/* i-Trace admin: view and manage quote requests and job applications saved by the website forms. */
(function () {
  const $ = s => document.querySelector(s);
  const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const app = $('#app');
  const CFG = window.ITRACE_CONFIG || {};
  const T = {
    quote_requests: { name: 'Quote requests', statuses: ['new', 'contacted', 'quoted', 'won', 'closed'],
      title: r => r.company || r.name, sub: r => `${r.name} · ${r.study}`,
      fields: [['Study', 'study'], ['Name', 'name'], ['Company', 'company'], ['Email', 'email'], ['Phone', 'phone'], ['Product', 'product'], ['Market', 'market']], text: 'message',
      csv: ['created_at', 'status', 'study', 'name', 'company', 'email', 'phone', 'product', 'market', 'message', 'notes'] },
    job_applications: { name: 'Job applications', statuses: ['new', 'reviewing', 'shortlisted', 'interview', 'rejected', 'hired'],
      title: r => r.name, sub: r => `${r.role}${r.experience ? ' · ' + r.experience + ' yrs' : ''}`,
      fields: [['Name', 'name'], ['Email', 'email'], ['Phone', 'phone'], ['Interest', 'role'], ['Qualification', 'qualification'], ['Experience', 'experience']], text: 'message',
      csv: ['created_at', 'status', 'name', 'email', 'phone', 'role', 'qualification', 'experience', 'message', 'cv_path', 'notes'] }
  };
  let sb = null, tab = 'quote_requests', rows = { quote_requests: [], job_applications: [] }, q = '', fstat = '', sent = false;
  const toast = m => { const t = $('#toast'); t.textContent = m; t.classList.add('on'); clearTimeout(t._t); t._t = setTimeout(() => t.classList.remove('on'), 2200); };
  const when = d => new Date(d).toLocaleString('en-IN', { day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit' });

  if (!CFG.supabaseUrl || !CFG.supabaseAnonKey || !window.supabase) {
    app.innerHTML = `<div class="card"><h1>Not set up yet</h1><p>Form storage isn't configured. Follow “Save form submissions” in the README: run <code>supabase/forms.sql</code>, then add your Supabase URL and key to <code>assets/js/config.js</code>.</p></div>`;
    return;
  }
  sb = window.supabase.createClient(CFG.supabaseUrl, CFG.supabaseAnonKey, { auth: { persistSession: true, detectSessionInUrl: true } });

  function signInView(msg) {
    $('#who').textContent = '';
    app.innerHTML = `<div class="card" style="max-width:460px;margin:40px auto"><h1>Admin sign-in</h1><p class="mono">Only team members on the admin list can see submissions.</p>
      ${sent ? `<p>Check <b>${esc(sent)}</b> for a sign-in link, then open it on this device.</p>` : `<form id="sf"><label for="em" class="mono">Work email</label><div class="row" style="margin-top:4px"><input id="em" type="email" autocomplete="email" required style="flex:1"><button class="btn pri">Email me a link</button></div></form>`}
      ${msg ? `<p class="err">${esc(msg)}</p>` : ''}</div>`;
  }
  document.addEventListener('submit', async e => {
    if (e.target.id !== 'sf') return; e.preventDefault();
    const em = $('#em').value.trim().toLowerCase();
    const { error } = await sb.auth.signInWithOtp({ email: em, options: { emailRedirectTo: location.origin + location.pathname, shouldCreateUser: false } });
    if (error) { signInView(/signups not allowed|not found|Signups/i.test(error.message) ? 'That email is not set up as an admin.' : error.message); return; }
    sent = em; signInView();
  });

  async function load() {
    const [a, b] = await Promise.all([
      sb.from('quote_requests').select('*').order('created_at', { ascending: false }).limit(1000),
      sb.from('job_applications').select('*').order('created_at', { ascending: false }).limit(1000)
    ]);
    if (a.error || b.error) throw (a.error || b.error);
    rows.quote_requests = a.data; rows.job_applications = b.data;
  }
  async function start() {
    const { data } = await sb.auth.getSession();
    const user = data.session && data.session.user;
    if (!user) return signInView();
    $('#who').innerHTML = `${esc(user.email)} · <a href="#" id="out" style="color:#fff">Sign out</a>`;
    const { data: me } = await sb.rpc('is_admin');
    if (me !== true) { app.innerHTML = `<div class="card"><h1>No access</h1><p>${esc(user.email)} isn't on the admin list. Ask the site owner to add you to the <code>admins</code> table.</p></div>`; return; }
    app.innerHTML = '<p class="mono">Loading submissions…</p>';
    try { await load(); render(); } catch (err) { app.innerHTML = `<div class="card"><p class="err">Could not load: ${esc(err.message)}</p></div>`; }
  }
  document.addEventListener('click', async e => {
    if (e.target.id === 'out') { e.preventDefault(); await sb.auth.signOut(); sent = false; signInView(); }
  });

  function filtered() {
    const s = q.toLowerCase();
    return rows[tab].filter(r => (!fstat || r.status === fstat) && (!s || JSON.stringify(r).toLowerCase().includes(s)));
  }
  function render() {
    const C = T[tab], list = filtered();
    const newCount = k => rows[k].filter(r => r.status === 'new').length;
    app.innerHTML = `<h1>Submissions</h1><p class="mono">From the Request a Quote and Careers forms on the website.</p>
      <div class="tabs" role="group" aria-label="Form">${Object.keys(T).map(k => `<button class="btn" data-tab="${k}" aria-pressed="${k === tab}">${T[k].name}${newCount(k) ? `<span class="count">${newCount(k)} new</span>` : ''}</button>`).join('')}</div>
      <div class="bar"><input type="search" id="q" placeholder="Search name, company, email, text…" value="${esc(q)}" aria-label="Search">
        <select id="fs" aria-label="Status"><option value="">All statuses</option>${C.statuses.map(s => `<option ${s === fstat ? 'selected' : ''}>${s}</option>`).join('')}</select>
        <button class="btn" id="csv">Export CSV</button><button class="btn" id="reload">Refresh</button></div>
      <p class="mono">${list.length} of ${rows[tab].length}</p>
      <div class="list">${list.length ? list.map(r => itemHTML(r, C)).join('') : '<div class="item empty">Nothing here yet.</div>'}</div>`;
  }
  function itemHTML(r, C) {
    return `<details class="item" data-id="${esc(r.id)}"><summary><div><h3>${esc(C.title(r))}</h3><div class="sub">${esc(C.sub(r))}</div></div>
      <div class="sub hide-sm">${esc(r.email)}</div><div class="sub hide-sm">${when(r.created_at)}</div><span class="st ${r.status === 'new' ? 'new' : ''}">${esc(r.status)}</span></summary>
      <div class="body"><div><dl>${C.fields.filter(([, k]) => r[k]).map(([l, k]) => `<dt>${l}</dt><dd>${k === 'email' ? `<a href="mailto:${esc(r[k])}">${esc(r[k])}</a>` : k === 'phone' ? `<a href="tel:${esc(String(r[k]).replace(/[^\d+]/g, ''))}">${esc(r[k])}</a>` : esc(r[k])}</dd>`).join('')}<dt>Received</dt><dd>${when(r.created_at)}</dd></dl>
        ${r[C.text] ? `<div class="msg">${esc(r[C.text])}</div>` : ''}
        ${r.cv_path ? `<div class="row"><button class="btn pri" data-cv="${esc(r.cv_path)}">Open CV</button></div>` : tab === 'job_applications' ? '<p class="mono">No CV uploaded.</p>' : ''}</div>
      <div class="side"><label for="s-${esc(r.id)}">Status</label><select id="s-${esc(r.id)}" data-status>${C.statuses.map(s => `<option ${s === r.status ? 'selected' : ''}>${s}</option>`).join('')}</select>
        <label for="n-${esc(r.id)}" style="margin-top:10px">Internal notes</label><textarea id="n-${esc(r.id)}" data-notes maxlength="5000" placeholder="Call notes, quote sent, next step…">${esc(r.notes || '')}</textarea>
        <div class="row"><button class="btn pri" data-save>Save</button><a class="btn" href="mailto:${esc(r.email)}?subject=${encodeURIComponent(tab === 'quote_requests' ? 'Your study request: ' + r.study : 'Your application to i-Trace')}">Reply by email</a><button class="btn" data-del>Delete</button></div></div></div></details>`;
  }
  document.addEventListener('click', async e => {
    const b = e.target.closest('button'); if (!b) return;
    if (b.dataset.tab) { tab = b.dataset.tab; fstat = ''; render(); return; }
    if (b.id === 'reload') { await load(); render(); toast('Refreshed'); return; }
    if (b.id === 'csv') {
      const cols = T[tab].csv, cell = v => `"${String(v ?? '').replace(/"/g, '""')}"`;
      const csv = [cols.join(',')].concat(filtered().map(r => cols.map(c => cell(r[c])).join(','))).join('\n');
      const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob(['﻿' + csv], { type: 'text/csv' })); a.download = `${tab}-${new Date().toISOString().slice(0, 10)}.csv`; a.click();
      return;
    }
    const it = b.closest('.item'); if (!it) return;
    const id = it.dataset.id, r = rows[tab].find(x => x.id === id);
    if (b.dataset.cv) {
      const { data, error } = await sb.storage.from('cvs').createSignedUrl(b.dataset.cv, 120);
      if (error) { toast('Could not open the CV'); return; }
      window.open(data.signedUrl, '_blank', 'noopener');
    }
    if (b.hasAttribute('data-save')) {
      const status = it.querySelector('[data-status]').value, notes = it.querySelector('[data-notes]').value.trim() || null;
      const { error } = await sb.from(tab).update({ status, notes }).eq('id', id);
      if (error) { toast('Could not save'); return; }
      Object.assign(r, { status, notes }); toast('Saved'); const open = id; render(); const el = document.querySelector(`.item[data-id="${CSS.escape(open)}"]`); if (el) el.open = true;
    }
    if (b.hasAttribute('data-del')) {
      if (b.dataset.sure !== '1') { b.dataset.sure = '1'; b.textContent = 'Tap again to delete'; setTimeout(() => { b.dataset.sure = ''; b.textContent = 'Delete'; }, 4000); return; }
      if (r.cv_path) await sb.storage.from('cvs').remove([r.cv_path]);
      const { error } = await sb.from(tab).delete().eq('id', id);
      if (error) { toast('Could not delete'); return; }
      rows[tab] = rows[tab].filter(x => x.id !== id); render(); toast('Deleted');
    }
  });
  document.addEventListener('input', e => { if (e.target.id === 'q') { q = e.target.value; const pos = e.target.selectionStart; render(); const n = $('#q'); n.focus(); n.setSelectionRange(pos, pos); } });
  document.addEventListener('change', e => { if (e.target.id === 'fs') { fstat = e.target.value; render(); } });
  sb.auth.onAuthStateChange((ev) => { if (ev === 'SIGNED_IN' || ev === 'SIGNED_OUT') start(); });
  start();
})();
