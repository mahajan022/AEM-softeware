/**
 * Hero banner: full-width background image with text on top.
 * Content (one cell): image, optional breadcrumb line (links separated by "/"),
 * optional italic eyebrow, heading, text, buttons.
 * @param {Element} block The hero block element
 */
export default function decorate(block) {
  const cell = block.querySelector(':scope > div > div');
  if (!cell) return;

  const media = cell.querySelector('picture, .image-placeholder');
  const mediaWrap = document.createElement('div');
  mediaWrap.className = 'hero-media';
  if (media) {
    const parent = media.parentElement;
    mediaWrap.append(media);
    if (parent !== cell && !parent.textContent.trim() && !parent.children.length) parent.remove();
    const img = mediaWrap.querySelector('img');
    if (img) {
      img.loading = 'eager';
      img.fetchPriority = 'high';
    }
  }

  const content = document.createElement('div');
  content.className = 'hero-content';
  const children = [...cell.children];
  const headingIndex = children.findIndex((el) => /^H[12]$/.test(el.tagName));
  children.forEach((el, index) => {
    // a paragraph of links above the heading is the breadcrumb
    if (index < headingIndex && el.tagName === 'P' && el.querySelector('a')
      && !el.classList.contains('button-wrapper')) {
      const nav = document.createElement('nav');
      nav.className = 'hero-crumbs';
      nav.setAttribute('aria-label', 'Breadcrumb');
      const ol = document.createElement('ol');
      const parts = el.textContent.split('/').map((t) => t.trim()).filter(Boolean);
      const links = [...el.querySelectorAll('a')];
      parts.forEach((part, i) => {
        const li = document.createElement('li');
        const link = links.find((a) => a.textContent.trim() === part);
        if (link) li.append(link);
        else li.textContent = part;
        if (i === parts.length - 1) li.setAttribute('aria-current', 'page');
        ol.append(li);
      });
      nav.append(ol);
      content.append(nav);
      el.remove();
    } else {
      content.append(el);
    }
  });

  block.replaceChildren(mediaWrap, content);
}
