import { createOptimizedPicture } from '../../scripts/aem.js';

/**
 * Tabbed Cards: a grid of cards filtered by tabs.
 * Each row = one card: column 1 image, column 2 = category (first line), heading, text, link.
 * Tabs are built automatically from the categories, in the order they first appear.
 * @param {Element} block The tabbed-cards block element
 */
export default function decorate(block) {
  const id = `tc-${Math.random().toString(36).slice(2, 7)}`;
  const cards = [...block.children].map((row) => {
    const [mediaCol, bodyCol] = row.children;
    const card = document.createElement('article');
    card.className = 'tabbed-cards-card';
    const media = document.createElement('div');
    media.className = 'tabbed-cards-media';
    const pic = mediaCol?.querySelector('picture, .image-placeholder');
    if (pic) media.append(pic);
    const body = document.createElement('div');
    body.className = 'tabbed-cards-body';
    body.append(...(bodyCol || mediaCol).childNodes);
    const first = body.querySelector(':scope > p');
    const category = first && first.nextElementSibling?.tagName.match(/^H\d$/) ? first.textContent.trim() : 'All';
    if (first && category !== 'All') first.className = 'tabbed-cards-label';
    card.dataset.category = category;
    card.append(media, body);
    return card;
  });
  cards.forEach((card) => card.querySelectorAll('picture > img').forEach((img) => img.closest('picture')
    .replaceWith(createOptimizedPicture(img.src, img.alt, false, [{ width: '600' }]))));

  const categories = [...new Set(cards.map((c) => c.dataset.category))];

  const tablist = document.createElement('div');
  tablist.className = 'tabbed-cards-tabs';
  tablist.setAttribute('role', 'tablist');
  const panel = document.createElement('div');
  panel.className = 'tabbed-cards-grid';
  panel.id = `${id}-panel`;
  panel.setAttribute('role', 'tabpanel');
  panel.append(...cards);

  const tabs = categories.map((cat, i) => {
    const tab = document.createElement('button');
    tab.type = 'button';
    tab.className = 'tabbed-cards-tab';
    tab.id = `${id}-tab-${i}`;
    tab.setAttribute('role', 'tab');
    tab.setAttribute('aria-controls', panel.id);
    tab.textContent = cat;
    tablist.append(tab);
    return tab;
  });

  const select = (index) => {
    tabs.forEach((tab, i) => {
      const on = i === index;
      tab.setAttribute('aria-selected', on);
      tab.tabIndex = on ? 0 : -1;
    });
    panel.setAttribute('aria-labelledby', tabs[index].id);
    cards.forEach((card) => { card.hidden = card.dataset.category !== categories[index]; });
  };
  tabs.forEach((tab, i) => {
    tab.addEventListener('click', () => select(i));
    tab.addEventListener('keydown', (e) => {
      if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
      const next = (i + (e.key === 'ArrowRight' ? 1 : -1) + tabs.length) % tabs.length;
      tabs[next].focus();
      select(next);
    });
  });

  block.replaceChildren(...(categories.length > 1 ? [tablist] : []), panel);
  select(0);
}
