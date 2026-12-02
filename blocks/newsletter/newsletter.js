/**
 * Newsletter sign-up strip.
 * Row 1: column 1 = heading + text,
 * column 2 = input placeholder (line 1) and button label (line 2).
 * Demo only: shows a thank-you state, nothing is sent anywhere.
 * @param {Element} block The newsletter block element
 */
export default function decorate(block) {
  const [textCol, formCol] = [...block.firstElementChild.children];
  const lines = formCol ? [...formCol.querySelectorAll('p')].map((p) => p.textContent.trim()) : [];
  const placeholder = lines[0] || 'Enter your email address';
  const label = lines[1] || 'Subscribe';

  const text = document.createElement('div');
  text.className = 'newsletter-text';
  text.append(...textCol.childNodes);

  const form = document.createElement('form');
  form.className = 'newsletter-form';
  const id = `newsletter-email-${Math.random().toString(36).slice(2, 7)}`;
  const inputLabel = document.createElement('label');
  inputLabel.htmlFor = id;
  inputLabel.className = 'newsletter-label';
  inputLabel.textContent = 'Email address';
  const input = document.createElement('input');
  input.type = 'email';
  input.id = id;
  input.required = true;
  input.placeholder = placeholder;
  input.autocomplete = 'email';
  const button = document.createElement('button');
  button.type = 'submit';
  button.textContent = label;
  form.append(inputLabel, input, button);
  form.addEventListener('submit', (e) => {
    e.preventDefault();
    button.textContent = 'Subscribed ✓';
    button.disabled = true;
    input.disabled = true;
  });

  block.replaceChildren(text, form);
}
