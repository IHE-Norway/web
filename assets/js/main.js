(() => {
  const button = document.querySelector('.menu-toggle');
  const nav = document.querySelector('#main-nav');
  const toggles = [...document.querySelectorAll('.submenu-toggle')];

  const setExpanded = (toggle, expanded) => {
    const panel = document.getElementById(toggle.getAttribute('aria-controls'));
    toggle.setAttribute('aria-expanded', String(expanded));
    toggle.closest('.nav-group').classList.toggle('is-open', expanded);
    if (panel) panel.hidden = !expanded;
  };

  const closeMenus = (except) => toggles.forEach(toggle => {
    if (toggle !== except) setExpanded(toggle, false);
  });

  if (button && nav) {
    const mq = window.matchMedia('(max-width: 780px)');
    const reset = () => {
      closeMenus();
      nav.classList.remove('open');
      button.setAttribute('aria-expanded', 'false');
    };
    button.hidden = false;
    button.addEventListener('click', () => {
      const open = nav.classList.toggle('open');
      button.setAttribute('aria-expanded', String(open));
      if (!open) closeMenus();
    });
    if (mq.addEventListener) mq.addEventListener('change', reset);
    else if (mq.addListener) mq.addListener(reset);
    document.documentElement.classList.add('js');
    toggles.forEach(toggle => {
      setExpanded(toggle, false);
      toggle.hidden = false;
      toggle.addEventListener('click', () => {
        const opening = toggle.getAttribute('aria-expanded') !== 'true';
        closeMenus(toggle);
        setExpanded(toggle, opening);
      });
    });
    document.addEventListener('click', e => {
      if (!e.target.closest('.nav-group')) closeMenus();
    });
    document.addEventListener('keydown', e => {
      if (e.key !== 'Escape') return;
      const active = toggles.find(t => t.getAttribute('aria-expanded') === 'true');
      if (active) {
        closeMenus();
        active.focus();
      } else if (mq.matches && nav.classList.contains('open')) {
        reset();
        button.focus();
      }
    });
  }
  const relevances = [...document.querySelectorAll('[data-relevance]')];
  const search = document.querySelector('#profile-search');
  const filter = document.querySelector('#profile-tech');
  const items = [...document.querySelectorAll('[data-profile]')];
  const count = document.querySelector('#profile-count');
  const controls = document.querySelector('#profile-controls');
  if (search && filter && count && controls) {
    const apply = () => {
      const term = search.value.trim().toLocaleLowerCase('nb');
      let n = 0;
      const selected = relevances.filter(r => r.checked).map(r => r.value);
      for (const item of items) {
        const ok = item.textContent.toLocaleLowerCase('nb').includes(term) && (!filter.value || item.dataset.tech === filter.value) && (!selected.length || selected.some(tag => item.dataset.tags.split(' ').includes(tag)));
        item.hidden = !ok; if (ok) n++;
      }
      count.textContent = n === 0 ? 'Ingen profiler samsvarer med søket.' : n === 1 ? '1 profil' : n + ' profiler';
    };
    search.addEventListener('input', apply); filter.addEventListener('change', apply); apply();
    relevances.forEach(r => r.addEventListener('change', apply));
    controls.hidden = false;
  }
})();
