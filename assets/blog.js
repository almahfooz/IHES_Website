'use strict';
(() => {
  const filters = document.querySelector('[data-blog-filters]');
  if (filters) {
    const search = filters.querySelector('[data-blog-search]');
    const category = filters.querySelector('[data-blog-category]');
    const month = filters.querySelector('[data-blog-month]');
    const cards = [...document.querySelectorAll('[data-blog-post]')];
    const count = document.querySelector('[data-blog-count]');
    const empty = document.querySelector('[data-blog-empty]');
    const normalize = value => value.toLowerCase().normalize('NFKD').replace(/\p{M}/gu,'');
    function update() {
      const terms = normalize(search.value.trim()).split(/\s+/).filter(Boolean);
      let visible = 0;
      for (const card of cards) {
        const text = normalize(card.textContent);
        const matches = terms.every(term=>text.includes(term)) &&
          (!category.value || card.dataset.category===category.value) &&
          (!month.value || card.dataset.month===month.value);
        card.hidden = !matches;
        if (matches) visible++;
      }
      for (const issue of document.querySelectorAll('[data-issue]')) {
        issue.hidden = !issue.querySelector('[data-blog-post]:not([hidden])');
      }
      count.textContent = visible + (visible===1 ? ' article' : ' articles');
      empty.hidden = visible !== 0;
    }
    search.addEventListener('input',update);
    category.addEventListener('change',update);
    month.addEventListener('change',update);
    filters.querySelector('[data-blog-reset]').addEventListener('click',()=>{
      search.value=''; category.value=''; month.value=''; update(); search.focus();
    });
    filters.hidden = false;
    update();
  }
  for (const button of document.querySelectorAll('[data-copy-link]')) {
    button.addEventListener('click',async()=>{
      const status = button.closest('.blog-share').querySelector('[data-copy-status]');
      try {
        if (navigator.clipboard && location.protocol === 'https:') {
          await navigator.clipboard.writeText(button.dataset.copyLink);
        } else {
          const field = document.createElement('textarea');
          field.value = button.dataset.copyLink;
          field.style.position='fixed';field.style.left='-9999px';
          document.body.append(field);field.select();
          const copied=document.execCommand('copy');field.remove();
          if (!copied) throw Error('Copy failed');
        }
        status.textContent='Link copied.';
      } catch {
        status.textContent='Copy the URL from your browser address bar.';
      }
    });
  }
})();
