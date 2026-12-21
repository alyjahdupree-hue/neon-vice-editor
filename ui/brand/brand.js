// Neon Vice Mods editor: the brand layer over Save Garage's page. A modified version of Save Garage by NotHGM
// (https://github.com/NotHGM/save-garage), GNU GPL v3 with the additional terms in NOTICE.
//
// What it does, without touching Save Garage's thousands of strings (so upstream updates still merge):
//  1. shows "Neon Vice Mods" where the page says "Save Garage", in every language, except in the Credits view and the
//     attribution (anything inside [data-nv-keep]), which must keep naming Save Garage (NOTICE, term 1);
//  2. adds the Neon Vice pills to the header: our custom mods panel, and (when set below) our Discord and VIP;
//  3. puts the "modified version, based on Save Garage by NotHGM" card at the top of the Credits view (terms 1 and 2).
(() => {
  'use strict';

  // ---- settings: fill these in when the links exist. Left null, the pill isn't shown.
  // The links live in ui/brand/config.js (window.NV_LINKS), shared with the support dialog in app.js.
  const L = window.NV_LINKS || {};
  const ok = u => typeof u === 'string' && /^https:\/\//.test(u);
  const NV = {name: 'Neon Vice Mods', discordUrl: ok(L.discord) ? L.discord : null, vipUrl: ok(L.vip) ? L.vip : null};

  const FROM = /Save Garage/g;
  // Text about Save Garage's own project stays true to it: its support, tips, VIP, Discord, website, backup service,
  // official releases and maker. Renaming those would point Save Garage's money asks or services at us (NOTICE, term 3).
  const ABOUT_ORIGINAL = /support|\btips?\b|donat|\bvip\b|discord|savegarage\.dev|backup service|official|release|NotHGM|github|community|patreon|ko-fi|sponsor|apoy|soutien|unterst|sostien|steun|wsparc|поддерж|支持|サポート|후원|destek|hỗ trợ|دعم/i;
  const KEEP = '[data-nv-keep], .credits, .nv-credit-card, script, style, textarea, input, [contenteditable]';
  const ATTRS = ['title', 'aria-label', 'alt', 'placeholder'];

  const inCredits = n => !!document.querySelector('#main .credits') && document.getElementById('main')?.contains(n);
  const keep = el => !el || !!el.closest?.(KEEP) || inCredits(el);

  function renameText(node) {
    if (node.nodeType !== 3 || !node.nodeValue || node.nodeValue.indexOf('Save Garage') < 0) return;
    if (keep(node.parentElement) || ABOUT_ORIGINAL.test(node.nodeValue)) return;
    node.nodeValue = node.nodeValue.replace(FROM, NV.name);
  }
  function renameAttrs(el) {
    if (keep(el)) return;
    for (const a of ATTRS) {
      const v = el.getAttribute?.(a);
      if (v && v.indexOf('Save Garage') >= 0 && !ABOUT_ORIGINAL.test(v)) el.setAttribute(a, v.replace(FROM, NV.name));
    }
  }
  function sweep(root) {
    if (root.nodeType === 3) return renameText(root);
    if (root.nodeType !== 1 || keep(root)) return;
    renameAttrs(root);
    const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT | NodeFilter.SHOW_ELEMENT);
    for (let n = w.nextNode(); n; n = w.nextNode()) n.nodeType === 3 ? renameText(n) : renameAttrs(n);
  }
  function title() {
    if (document.title.indexOf('Save Garage') >= 0) document.title = document.title.replace(FROM, NV.name);
  }

  // ---- the credit card in the Credits view (NOTICE, terms 1 and 2: must stay, unshortened, with the link)
  function creditCard() {
    const main = document.getElementById('main');
    const cr = main?.querySelector('.credits');
    if (!cr || main.querySelector('.nv-credit-card')) return;
    const card = document.createElement('section');
    card.className = 'nv-credit-card';
    card.setAttribute('data-nv-keep', '');
    card.setAttribute('data-no-i18n', '');
    card.innerHTML = '<h2>Neon Vice Mods editor</h2>'
      + '<p>Based on Save Garage by NotHGM (<a href="https://github.com/NotHGM/save-garage" target="_blank" rel="noopener">https://github.com/NotHGM/save-garage</a>)</p>'
      + '<p>This is a modified version of Save Garage, not the official one. NotHGM doesn\'t make, check or support it. '
      + 'Like the original, it is free software under the GNU GPL v3, with the additional terms in NOTICE.</p>';
    cr.parentElement.insertBefore(card, cr);
  }

  // ---- the header pills
  const esc = s => String(s).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
  function pills() {
    const links = document.querySelector('.nav-links');
    if (!links || links.querySelector('.nv-pill')) return;
    const mods = document.createElement('button');
    mods.type = 'button';
    mods.className = 'mast-pill nv-pill';
    mods.id = 'nv-mods-pill';
    mods.setAttribute('data-no-i18n', '');
    mods.setAttribute('aria-haspopup', 'dialog');
    mods.innerHTML = '<svg class="icon" aria-hidden="true"><use href="#i-gem"/></svg><span class="mast-pill-label">Neon Vice mods</span><span class="nv-count" hidden></span>';
    mods.addEventListener('click', openPanel);
    links.prepend(mods);
    const sup = document.createElement('button');
    sup.type = 'button'; sup.className = 'mast-pill nv-pill'; sup.setAttribute('data-act', 'support');
    sup.setAttribute('aria-haspopup', 'dialog'); sup.setAttribute('data-no-i18n', '');
    sup.innerHTML = '<svg class="icon" aria-hidden="true"><use href="#i-heart"/></svg><span class="mast-pill-label">Support</span>';
    mods.after(sup);
    for (const [url, label, icon] of [[NV.vipUrl, 'VIP', 'i-gem'], [NV.discordUrl, 'Discord', 'i-discord']]) {
      if (!url) continue;
      const a = document.createElement('a');
      a.className = 'mast-pill nv-pill';
      a.href = url; a.target = '_blank'; a.rel = 'noopener noreferrer';
      a.setAttribute('data-no-i18n', '');
      a.innerHTML = `<svg class="icon" aria-hidden="true"><use href="#${icon}"/></svg><span class="mast-pill-label">${esc(label)}</span>`;
      sup.after(a);
    }
  }
  function countBadge() {
    const b = document.querySelector('#nv-mods-pill .nv-count');
    if (!b) return;
    const f = window.NV?.slot?.(), n = f ? (window.NV.draft(f).nvMods || []).length : 0;
    b.hidden = !n; b.textContent = n || '';
  }

  // ---- the custom mods panel (engine/nvmods): picks go into the open save's edits, saved with Save edits
  let catalog = null;
  async function loadCatalog() {
    if (catalog) return catalog;
    const r = await fetch('/api/nv/mods', {cache: 'no-store'});
    if (!r.ok) throw new Error('HTTP ' + r.status);
    catalog = (await r.json()).mods || [];
    return catalog;
  }
  async function openPanel() {
    let dlg = document.getElementById('nv-panel');
    if (!dlg) {
      dlg = document.createElement('dialog');
      dlg.id = 'nv-panel';
      dlg.className = 'nv-dialog';
      dlg.setAttribute('data-no-i18n', '');
      dlg.setAttribute('data-nv-keep', '');
      document.body.append(dlg);
    }
    const file = window.NV?.slot?.();
    let mods = [];
    try { mods = await loadCatalog(); } catch (e) { mods = null; }
    const picked = new Set(file ? (window.NV.draft(file).nvMods || []).map(m => m.id) : []);
    const list = mods === null ? '<li><span>The editor didn\'t answer. Is it still running?</span></li>'
      : !mods.length ? '<li><span>No Neon Vice mods yet. Add one in engine/nvmods/mods (see NEONVICE.md).</span></li>'
      : mods.map(m => `<li><label><input type="checkbox" value="${esc(m.id)}" ${picked.has(m.id) ? 'checked' : ''} ${file ? '' : 'disabled'}>
          <div><b>${esc(m.name)}${m.experimental ? '<span class="nv-tag">Experimental</span>' : ''}</b><span>${esc(m.description || '')}</span></div></label></li>`).join('');
    dlg.innerHTML = `<header><h2>Neon Vice <em>mods</em></h2>
        <p class="nv-sub">One-click mods made by Neon Vice Mods. Tick what you want, then click Save edits like any other change.</p></header>
      ${file ? '' : '<p class="nv-note">Open a save on the Edit step first.</p>'}
      <ul>${list}</ul>
      <footer><button class="nv-btn" type="button" data-nv="close">Close</button>
        <button class="nv-btn primary" type="button" data-nv="apply" ${file && mods?.length ? '' : 'disabled'}>Add to my edits</button></footer>`;
    dlg.querySelector('[data-nv="close"]').onclick = () => dlg.close();
    dlg.querySelector('[data-nv="apply"]').onclick = () => {
      const ids = [...dlg.querySelectorAll('input[type=checkbox]:checked')].map(i => i.value);
      window.NV.draft(file).nvMods = ids.map(id => ({id, options: {}}));
      window.NV.render();
      countBadge();
      dlg.close();
    };
    if (!dlg.open) dlg.showModal();
  }

  // ---- start, and keep up with the page as it draws
  function tick(muts) {
    if (muts) for (const m of muts) {
      if (m.type === 'characterData') renameText(m.target);
      else if (m.type === 'attributes') renameAttrs(m.target);
      else m.addedNodes.forEach(sweep);
    }
    title(); pills(); creditCard(); countBadge();
  }
  function start() {
    sweep(document.body); tick();
    new MutationObserver(tick).observe(document.documentElement,
      {subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ATTRS});
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
