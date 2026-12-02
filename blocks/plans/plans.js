/**
 * Plans: side-by-side plan cards with included / not-included lists.
 * Each row = one plan: column 1 name (+ optional second line = badge, marks it as recommended),
 * column 2 bulleted list (crossed-out items = not included), column 3 button.
 * @param {Element} block The plans block element
 */
export default function decorate(block) {
  [...block.children].forEach((row) => {
    const [head, list, action] = row.children;
    const plan = document.createElement('div');
    plan.className = 'plan';

    const name = head.querySelector('h2, h3, h4, p');
    const title = document.createElement('h3');
    title.textContent = name ? name.textContent.trim() : head.textContent.trim();
    plan.append(title);
    const badgeLine = [...head.querySelectorAll('p')].find((p) => p !== name);
    if (badgeLine) {
      plan.classList.add('plan-best');
      plan.dataset.badge = badgeLine.textContent.trim();
    }

    const items = list ? [...list.querySelectorAll('li')] : [];
    let included = 0;
    const ul = document.createElement('ul');
    items.forEach((item) => {
      const li = document.createElement('li');
      const off = !!item.querySelector('del, s');
      li.className = off ? 'off' : 'on';
      if (!off) included += 1;
      const text = document.createElement('span');
      text.textContent = item.textContent.trim();
      const mark = document.createElement('span');
      mark.className = 'plan-mark';
      mark.setAttribute('role', 'img');
      mark.setAttribute('aria-label', off ? 'Not included' : 'Included');
      li.append(mark, text);
      ul.append(li);
    });
    const countEl = document.createElement('p');
    countEl.className = 'plan-count';
    countEl.textContent = `${included} of ${items.length} included`;
    plan.append(countEl, ul);

    if (action) {
      const btn = action.querySelector('.button-group, p, a');
      if (btn) plan.append(btn);
    }
    row.replaceWith(plan);
  });
}
