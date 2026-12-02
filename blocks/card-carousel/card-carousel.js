import { createOptimizedPicture } from '../../scripts/aem.js';

function svgButton(dir, label) {
  const btn = document.createElement('button');
  btn.type = 'button';
  btn.className = `card-carousel-arrow ${dir}`;
  btn.setAttribute('aria-label', label);
  return btn;
}

/**
 * Card Carousel: numbered cards that slide sideways, with prev / next arrows.
 * Each row = one card: column 1 image, column 2 heading + text.
 * @param {Element} block The card-carousel block element
 */
export default function decorate(block) {
  const track = document.createElement('ul');
  track.className = 'card-carousel-track';
  [...block.children].forEach((row, i) => {
    const li = document.createElement('li');
    li.className = 'card-carousel-card';
    const [mediaCol, bodyCol] = row.children;
    const media = document.createElement('div');
    media.className = 'card-carousel-media';
    const pic = mediaCol?.querySelector('picture, .image-placeholder');
    if (pic) media.append(pic);
    const body = document.createElement('div');
    body.className = 'card-carousel-body';
    const no = document.createElement('span');
    no.className = 'card-carousel-no';
    no.textContent = String(i + 1).padStart(2, '0');
    body.append(no, ...(bodyCol || mediaCol).childNodes);
    li.append(media, body);
    track.append(li);
  });
  track.querySelectorAll('picture > img').forEach((img) => img.closest('picture')
    .replaceWith(createOptimizedPicture(img.src, img.alt, false, [{ width: '750' }])));

  // pager: prev / count / next
  const pager = document.createElement('div');
  pager.className = 'card-carousel-pager';
  const prev = svgButton('prev', 'Previous cards');
  const next = svgButton('next', 'Next cards');
  const count = document.createElement('span');
  count.className = 'card-carousel-count';
  count.setAttribute('aria-live', 'polite');
  pager.append(prev, count, next);

  block.replaceChildren(track);

  // put the pager next to the section heading when there is one
  const head = block.parentElement.previousElementSibling;
  if (head && head.classList.contains('section-head')) {
    const actions = document.createElement('div');
    actions.className = 'section-head-actions';
    actions.append(pager);
    head.append(actions);
  } else {
    block.prepend(pager);
  }

  const gap = () => parseFloat(getComputedStyle(track).columnGap) || 0;
  const update = () => {
    const pages = Math.max(1, Math.ceil(track.scrollWidth / track.clientWidth - 0.05));
    const page = Math.min(pages, Math.round(track.scrollLeft / track.clientWidth) + 1);
    count.innerHTML = `<b>${page}</b> / ${pages}`;
    prev.disabled = track.scrollLeft <= 4;
    next.disabled = track.scrollLeft + track.clientWidth >= track.scrollWidth - 4;
    pager.hidden = pages <= 1;
  };
  prev.addEventListener('click', () => track.scrollBy({ left: -(track.clientWidth + gap()), behavior: 'smooth' }));
  next.addEventListener('click', () => track.scrollBy({ left: track.clientWidth + gap(), behavior: 'smooth' }));
  track.addEventListener('scroll', () => requestAnimationFrame(update), { passive: true });
  window.addEventListener('resize', update);
  requestAnimationFrame(update);
}
