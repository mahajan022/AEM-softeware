/**
 * Section Nav: sticky in-page menu (one component for the whole page).
 * Row 1: title (e.g. the tractor name). Row 2: call-to-action button.
 * The links are built automatically from every section that has a "Nav" label
 * in its Section Metadata, so authors never maintain the menu by hand.
 * @param {Element} block The section-nav block element
 */
export default function decorate(block) {
  const main = block.closest('main');
  const title = block.querySelector(':scope > div:first-child')?.textContent.trim();
  const cta = block.querySelector('a');

  const inner = document.createElement('div');
  inner.className = 'section-nav-inner';

  if (title) {
    const strong = document.createElement('strong');
    strong.className = 'section-nav-title';
    strong.textContent = title;
    inner.append(strong);
  }

  const nav = document.createElement('nav');
  nav.className = 'section-nav-links';
  nav.setAttribute('aria-label', 'On this page');
  const sections = [...main.querySelectorAll(':scope > .section[data-nav]')];
  const links = sections.map((section) => {
    const a = document.createElement('a');
    a.href = `#${section.id}`;
    a.textContent = section.dataset.nav;
    a.addEventListener('click', (e) => {
      e.preventDefault();
      section.scrollIntoView({ behavior: 'smooth' });
      window.history.replaceState(null, '', `#${section.id}`);
    });
    nav.append(a);
    return a;
  });
  inner.append(nav);

  if (cta) {
    cta.className = 'button primary';
    inner.append(cta);
  }
  block.replaceChildren(inner);

  // highlight the link of the section currently in view
  const setActive = (id) => {
    links.forEach((a) => {
      const on = a.getAttribute('href') === `#${id}`;
      a.classList.toggle('active', on);
      if (on) {
        a.setAttribute('aria-current', 'true');
        const left = a.offsetLeft - (nav.clientWidth - a.clientWidth) / 2;
        nav.scrollTo({ left, behavior: 'smooth' });
      } else {
        a.removeAttribute('aria-current');
      }
    });
  };
  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) setActive(entry.target.id);
    });
  }, { rootMargin: '-45% 0px -50% 0px' });
  sections.forEach((section) => observer.observe(section));
  if (links[0]) links[0].classList.add('active');
}
