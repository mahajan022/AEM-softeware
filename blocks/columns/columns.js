export default function decorate(block) {
  const cols = [...block.firstElementChild.children];
  block.classList.add(`columns-${cols.length}-cols`);

  // setup image columns
  [...block.children].forEach((row) => {
    [...row.children].forEach((col) => {
      const pic = col.querySelector('picture, .image-placeholder');
      if (pic) {
        const picWrapper = pic.closest('div:not(.image-placeholder)');
        if (picWrapper && picWrapper.children.length === 1) {
          // picture is only content in column
          picWrapper.classList.add('columns-img-col');
        }
      }
    });
  });

  // link lists (e.g. the "next step" card): split each item into title link + small text
  block.querySelectorAll('li').forEach((li) => {
    const link = li.querySelector('a');
    if (!link) return;
    const holder = link.closest('strong') || link;
    const rest = [];
    let node = holder.nextSibling;
    while (node) {
      rest.push(node);
      node = node.nextSibling;
    }
    const text = rest.map((n) => n.textContent).join('').trim();
    rest.forEach((n) => n.remove());
    const wrap = document.createElement('span');
    wrap.className = 'columns-link-text';
    wrap.append(link);
    if (text) {
      const small = document.createElement('small');
      small.textContent = text;
      wrap.append(small);
    }
    if (holder !== link) holder.remove();
    li.append(wrap);
    li.classList.add('columns-link-item');
  });
}
