const YES = /^(yes|y|✓|✔|included|true)$/i;
const NO = /^(no|n|-|–|—|✗|not included|false)$/i;

function mark(cell, included) {
  const span = document.createElement('span');
  span.className = included ? 'compare-yes' : 'compare-no';
  span.setAttribute('role', 'img');
  span.setAttribute('aria-label', included ? 'Included' : 'Not included');
  cell.replaceChildren(span);
}

/**
 * Compare: comparison table.
 * Row 1 = column headings. A heading with a second line (e.g. "Most popular")
 * becomes the highlighted column. Cells saying yes / no (or ✓ / –) become icons.
 * @param {Element} block The compare block element
 */
export default function decorate(block) {
  const rows = [...block.children];
  const table = document.createElement('table');
  const thead = document.createElement('thead');
  const tbody = document.createElement('tbody');
  let highlight = -1;

  rows.forEach((row, r) => {
    const tr = document.createElement('tr');
    [...row.children].forEach((col, c) => {
      const cell = document.createElement(r === 0 ? 'th' : 'td');
      if (r === 0) {
        cell.scope = 'col';
        const lines = col.querySelectorAll('p');
        if (lines.length > 1) {
          cell.textContent = lines[0].textContent.trim();
          const tag = document.createElement('span');
          tag.className = 'compare-tag';
          tag.textContent = lines[1].textContent.trim();
          cell.append(tag);
          if (highlight < 0) highlight = c;
        } else {
          cell.textContent = col.textContent.trim();
        }
      } else {
        const text = col.textContent.trim();
        if (c > 0 && YES.test(text)) mark(cell, true);
        else if (c > 0 && NO.test(text)) mark(cell, false);
        else cell.append(...col.childNodes);
        if (c === 0) cell.scope = 'row';
      }
      tr.append(cell);
    });
    (r === 0 ? thead : tbody).append(tr);
  });

  table.append(thead, tbody);
  if (highlight > 0) {
    table.querySelectorAll('tr').forEach((tr) => tr.children[highlight]?.classList.add('compare-best'));
  }
  const scroller = document.createElement('div');
  scroller.className = 'compare-scroll';
  scroller.tabIndex = 0;
  scroller.setAttribute('role', 'region');
  scroller.setAttribute('aria-label', 'Comparison table');
  scroller.append(table);
  block.replaceChildren(scroller);
}
