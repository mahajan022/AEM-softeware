import { createOptimizedPicture } from '../../scripts/aem.js';

/**
 * Cards: a grid of cards. Each row = one card (optional image column + text column).
 * Variants: "product" (tractor range), "steps" (numbered, dark), "contact" (icon cards).
 * When a card has one link, the whole card becomes clickable.
 * @param {Element} block The cards block element
 */
export default function decorate(block) {
  const ul = document.createElement('ul');
  [...block.children].forEach((row) => {
    const li = document.createElement('li');
    while (row.firstElementChild) li.append(row.firstElementChild);
    [...li.children].forEach((div) => {
      const media = div.querySelector('picture, .image-placeholder');
      if (div.children.length === 1 && media) div.className = 'cards-card-image';
      else div.className = 'cards-card-body';
    });
    // a paragraph holding only an icon becomes the card icon
    li.querySelectorAll('.cards-card-body > p').forEach((p) => {
      if (p.querySelector('.icon') && !p.textContent.trim()) p.className = 'cards-card-icon';
    });
    const links = li.querySelectorAll('a[href]');
    if (links.length === 1) li.classList.add('cards-card-linked');
    ul.append(li);
  });
  ul.querySelectorAll('picture > img').forEach((img) => img.closest('picture').replaceWith(createOptimizedPicture(img.src, img.alt, false, [{ width: '750' }])));
  block.replaceChildren(ul);
}
