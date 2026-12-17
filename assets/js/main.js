(() => {
  const button = document.querySelector('.menu-toggle');
  const nav = document.querySelector('#main-nav');
  if (button && nav) {
    button.hidden = false;
    const mq = window.matchMedia('(max-width: 780px)');
    const reset = () => { nav.classList.remove('open'); button.setAttribute('aria-expanded', 'false'); };
    button.addEventListener('click', () => {
      const open = nav.classList.toggle('open'); button.setAttribute('aria-expanded', String(open));
    });
    nav.addEventListener('keydown', e => { if (e.key === 'Escape') { reset(); button.focus(); } });
    mq.addEventListener('change', reset);
    document.documentElement.classList.add('js');
  }
  const search = document.querySelector('#profile-search');
  const filter = document.querySelector('#profile-tech');
  const items = [...document.querySelectorAll('[data-profile]')];
  const count = document.querySelector('#profile-count');
  if (search && filter && count) {
    const apply = () => {
      const term = search.value.trim().toLocaleLowerCase('nb');
      let n = 0;
      for (const item of items) {
        const ok = item.textContent.toLocaleLowerCase('nb').includes(term) && (!filter.value || item.dataset.tech === filter.value);
        item.hidden = !ok; if (ok) n++;
      }
      count.textContent = n === 1 ? '1 profil' : n + ' profiler';
    };
    search.addEventListener('input', apply); filter.addEventListener('change', apply); apply();
    document.querySelector('#profile-controls').hidden = false;
  }
})();
