// AutoMind bottom bar: on every page, always. No frames — each app is its own page.
(() => {
  if (document.getElementById('am-bar') || window.top !== window) return;
  const I = {
    home:'<path d="M4 11 12 4l8 7v9H4z"/><path d="M10 20v-5h4v5"/>',
    nodes:'<circle cx="5" cy="12" r="2.2"/><circle cx="19" cy="6" r="2.2"/><circle cx="19" cy="18" r="2.2"/><path d="m7 11 10-4M7 13l10 4"/>',
    swarm:'<circle cx="7" cy="8" r="1.6"/><circle cx="15" cy="6" r="1.6"/><circle cx="12" cy="13" r="1.6"/><circle cx="18" cy="15" r="1.6"/><circle cx="7" cy="17" r="1.6"/>',
    tree:'<path d="M12 21v-7"/><path d="M12 14c-4 0-7-2.5-7-6a7 7 0 0 1 14 0c0 3.5-3 6-7 6z"/>',
    gear:'<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9 7 7M17 17l2.1 2.1M4.9 19.1 7 17M17 7l2.1-2.1"/>'};
  const svg = i => `<svg viewBox="0 0 24 24">${I[i]}</svg>`;
  const here = location.pathname + location.hash;
  const items = [['Home','home','/os/'],['Network','nodes','/#network'],['Reality','swarm','/indiverse/'],['Grove','tree','/os/grove.html'],['Settings','gear','/#settings']];
  const css = document.createElement('link'); css.rel = 'stylesheet'; css.href = '/os/taskbar.css'; document.head.append(css);
  const bar = document.createElement('nav'); bar.id = 'am-bar'; bar.className = 'am-bar'; bar.setAttribute('aria-label', 'AutoMind');
  for (const [name, icon, href] of items) {
    const el = document.createElement(href ? 'a' : 'span');
    el.innerHTML = svg(icon) + name;
    if (href) { el.href = href; if (here === href || (href === '/indiverse/' && location.pathname.startsWith('/indiverse')) || (href === '/os/' && location.pathname.startsWith('/grove/swarm/'))) el.setAttribute('aria-current', 'page'); }
    else el.title = 'Agentic Reality is not built yet';
    bar.append(el);
  }
  const pad = document.createElement('div'); pad.className = 'am-bar-pad';
  const add = () => { if (location.pathname.startsWith('/grove/swarm/')) document.body.classList.add('am-swarm'); document.body.append(pad, bar); };
  document.body ? add() : addEventListener('DOMContentLoaded', add);
  // Resonance: open the section named in the address (/#chart, /#settings …).
  const open = () => { const v = location.hash.slice(1); if (v) document.querySelector(`[data-view-target="${CSS.escape(v)}"]`)?.click(); };
  if (location.pathname === '/') { addEventListener('hashchange', open); setTimeout(open, 600); }
})();
