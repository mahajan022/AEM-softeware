/**
 * Feature: large image beside text, alternating sides row by row.
 * Each row: column 1 image, column 2 text (eyebrow, heading, text, buttons / links).
 * Variant "plain" removes the light background behind the image.
 * @param {Element} block The feature block element
 */
export default function decorate(block) {
  [...block.children].forEach((row) => {
    row.className = 'feature-item';
    const cols = [...row.children];
    cols.forEach((col) => {
      const hasMedia = col.querySelector('picture, .image-placeholder');
      const hasText = col.querySelector('h1, h2, h3, h4, li, p:not(:has(picture))');
      if (hasMedia && !hasText) {
        col.className = 'feature-media';
      } else {
        col.className = 'feature-text';
      }
    });
  });
}
