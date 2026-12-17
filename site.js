// Keep the existing analytics property on the live domain only.
if (['taeinkwon.com','www.taeinkwon.com'].includes(location.hostname)) {
  const tag = document.createElement('script');
  tag.async = true;
  tag.src = 'https://www.googletagmanager.com/gtag/js?id=G-FKCZFTHTJN';
  window.dataLayer = window.dataLayer || [];
  function gtag(){ window.dataLayer.push(arguments); }
  gtag('js', new Date());
  gtag('config', 'G-FKCZFTHTJN');
  document.head.append(tag);
}

// The complete publication list stays readable without JavaScript.
const search = document.querySelector('#search');
if (search) {
  const papers = Array.from(document.querySelectorAll('.paper'));
  const groups = document.querySelectorAll('.year');
  const normalize = text => text.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  const index = papers.map(paper => normalize(paper.id + ' ' + paper.textContent));

  const views = document.querySelector('#views');
  const selected = document.querySelector('#selected');
  const all = document.querySelector('#all');
  const filter = document.querySelector('#filter');
  let featured = Boolean(views);
  function filterPapers() {
    const words = normalize(search.value).trim().split(/\s+/);
    let count = 0;
    papers.forEach((paper, i) => {
      paper.hidden = (featured && !paper.hasAttribute('data-selected')) ||
        !words.every(word => index[i].includes(word));
      if (!paper.hidden) count++;
    });
    groups.forEach(group => {
      group.hidden = !group.querySelector('.paper:not([hidden])');
    });
    document.querySelector('#status').textContent = count ? count + (count === 1 ? ' paper' : ' papers') : 'No matches';
  }
  function showPapers(onlySelected) {
    featured = onlySelected;
    selected.setAttribute('aria-pressed', String(featured));
    all.setAttribute('aria-pressed', String(!featured));
    filter.hidden = featured;
    search.value = '';
    filterPapers();
  }
  if (views) {
    views.hidden = false;
    selected.addEventListener('click', () => showPapers(true));
    all.addEventListener('click', () => showPapers(false));
    const nav = document.querySelector('.mast a[data-publications]');
    if (nav) nav.addEventListener('click', event => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      showPapers(false);
      document.querySelector('#research').scrollIntoView();
      all.focus({preventScroll:true});
    });
    // Make filtered papers visible before the browser follows a news link.
    const news = document.querySelector('#news');
    if (news) news.addEventListener('click', event => {
      const link = event.target.closest('a[href^="#"]');
      if (!link || event.metaKey || event.ctrlKey || event.altKey || event.shiftKey) return;
      if (papers.some(paper => '#' + paper.id === link.hash && paper.hidden)) showPapers(false);
    });
    const openTarget = () => {
      const target = papers.find(p => '#' + p.id === location.hash);
      if (target && target.hidden) {
        showPapers(false);
        target.scrollIntoView();
      }
    };
    showPapers(true);
    openTarget();
    window.addEventListener('hashchange', openTarget);
  } else {
    filter.hidden = false;
  }
  search.addEventListener('input', filterPapers);
  window.addEventListener('pageshow', filterPapers);
  filterPapers();
}

// A direct link to the mentoring section should reveal its contents.
const mentoring = document.querySelector('#mentoring-list');
if (mentoring) {
  const reveal = () => { mentoring.open = true; };
  const showLinkedSection = () => {
    if (location.hash === '#mentoring') reveal();
  };
  const navLink = document.querySelector('.mast a[href="#mentoring"]');
  if (navLink) navLink.addEventListener('click', event => {
    if (!(event.metaKey || event.ctrlKey || event.shiftKey || event.altKey)) reveal();
  });
  window.addEventListener('hashchange', showLinkedSection);
  showLinkedSection();
}
