document.addEventListener('DOMContentLoaded', () => {

  const hamburger = document.getElementById('hamburger');
  const mainNav   = document.querySelector('.main-nav');

  if (hamburger && mainNav) {
    hamburger.addEventListener('click', () => {
      hamburger.classList.toggle('open');
      mainNav.classList.toggle('open');
    });
  }

  const searchOverlay = document.getElementById('searchOverlay');
  const searchClose   = document.getElementById('searchClose');
  const searchTrigger = document.getElementById('searchTrigger');

  function openSearch() {
    if (!searchOverlay) return;
    searchOverlay.classList.add('active');
    const input = searchOverlay.querySelector('input');
    if (input) input.focus();
  }

  function closeSearch() {
    if (!searchOverlay) return;
    searchOverlay.classList.remove('active');
  }

  if (searchTrigger) searchTrigger.addEventListener('click', openSearch);
  if (searchClose)   searchClose.addEventListener('click', closeSearch);

  document.addEventListener('keydown', e => {
    if (e.key === 'Escape') closeSearch();
    if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
      e.preventDefault();
      openSearch();
    }
  });

  const flashes = document.querySelectorAll('.flash');
  flashes.forEach((el, i) => {
    setTimeout(() => {
      el.style.transition = 'opacity 400ms ease, transform 400ms ease';
      el.style.opacity = '0';
      el.style.transform = 'translateX(110%)';
      setTimeout(() => el.remove(), 420);
    }, 3500 + i * 300);
  });

  const tabs   = document.querySelectorAll('.profile-tab');
  const panels = document.querySelectorAll('.tab-panel');

  tabs.forEach(tab => {
    tab.addEventListener('click', () => {
      const target = tab.dataset.tab;

      tabs.forEach(t => t.classList.remove('active'));
      panels.forEach(p => p.classList.remove('active'));

      tab.classList.add('active');
      const panel = document.getElementById('tab-' + target);
      if (panel) panel.classList.add('active');
    });
  });

  const articleBody = document.querySelector('.article-body');
  const fontInc = document.getElementById('fontInc');
  const fontDec = document.getElementById('fontDec');

  if (articleBody) {
    let size = parseFloat(getComputedStyle(articleBody).fontSize) || 16;
    const stored = sessionStorage.getItem('articleFontSize');
    if (stored) { size = parseFloat(stored); articleBody.style.fontSize = size + 'px'; }

    if (fontInc) fontInc.addEventListener('click', () => {
      size = Math.min(size + 2, 24);
      articleBody.style.fontSize = size + 'px';
      sessionStorage.setItem('articleFontSize', size);
    });

    if (fontDec) fontDec.addEventListener('click', () => {
      size = Math.max(size - 2, 14);
      articleBody.style.fontSize = size + 'px';
      sessionStorage.setItem('articleFontSize', size);
    });
  }

  const tocLinks   = document.querySelectorAll('.toc-list a');
  const headings   = document.querySelectorAll('.article-body h2, .article-body h3');

  if (tocLinks.length && headings.length) {
    const observer = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          const id = entry.target.id;
          tocLinks.forEach(link => {
            link.classList.toggle('active', link.getAttribute('href') === '#' + id);
          });
        }
      });
    }, { rootMargin: '-20% 0px -70% 0px' });

    headings.forEach(h => {
      if (!h.id && h.textContent) {
        h.id = h.textContent.toLowerCase().replace(/\s+/g, '-').replace(/[^\w-]/g, '');
      }
      observer.observe(h);
    });
  }

  const tagsWrapper = document.querySelector('.tags-input-wrapper');
  const tagsInput   = document.getElementById('tagsInput');
  const tagsHidden  = document.getElementById('tagsHidden');

  if (tagsWrapper && tagsInput) {
    let tags = tagsHidden && tagsHidden.value
      ? tagsHidden.value.split(',').map(t => t.trim()).filter(Boolean)
      : [];

    function renderTags() {
      const existing = tagsWrapper.querySelectorAll('.tag-pill');
      existing.forEach(el => el.remove());

      tags.forEach(tag => {
        const pill = document.createElement('span');
        pill.className = 'tag-pill';
        pill.innerHTML = `${tag} <button type="button" data-tag="${tag}">✕</button>`;
        tagsWrapper.insertBefore(pill, tagsInput);
      });

      if (tagsHidden) tagsHidden.value = tags.join(', ');
    }

    tagsInput.addEventListener('keydown', e => {
      if ((e.key === 'Enter' || e.key === ',') && tagsInput.value.trim()) {
        e.preventDefault();
        const val = tagsInput.value.trim().replace(/,/g, '');
        if (val && !tags.includes(val) && tags.length < 10) {
          tags.push(val);
          renderTags();
        }
        tagsInput.value = '';
      }
      if (e.key === 'Backspace' && !tagsInput.value && tags.length) {
        tags.pop();
        renderTags();
      }
    });

    tagsWrapper.addEventListener('click', e => {
      const btn = e.target.closest('[data-tag]');
      if (btn) {
        tags = tags.filter(t => t !== btn.dataset.tag);
        renderTags();
      }
      tagsInput.focus();
    });

    renderTags();
  }

  const uploadZone  = document.querySelector('.media-upload-zone');
  const fileInput   = document.getElementById('mediaInput');

  if (uploadZone && fileInput) {
    uploadZone.addEventListener('click', () => fileInput.click());

    uploadZone.addEventListener('dragover', e => {
      e.preventDefault();
      uploadZone.style.borderColor = 'var(--ink)';
      uploadZone.style.background = 'var(--ivory-dark)';
    });

    uploadZone.addEventListener('dragleave', () => {
      uploadZone.style.borderColor = '';
      uploadZone.style.background = '';
    });

    uploadZone.addEventListener('drop', e => {
      e.preventDefault();
      uploadZone.style.borderColor = '';
      uploadZone.style.background = '';
      const files = e.dataTransfer.files;
      if (files.length) handleFiles(files);
    });

    fileInput.addEventListener('change', () => {
      if (fileInput.files.length) handleFiles(fileInput.files);
    });

    function handleFiles(files) {
      const names = Array.from(files).map(f => f.name).join(', ');
      const p = uploadZone.querySelector('p');
      if (p) p.textContent = `Вибрано: ${names}`;
    }
  }

  const bookmarkBtn = document.getElementById('bookmarkBtn');

  if (bookmarkBtn) {
    bookmarkBtn.addEventListener('click', async () => {
      const articleId = bookmarkBtn.dataset.articleId;
      const isBookmarked = bookmarkBtn.classList.contains('btn-action--bookmarked');
      const url = isBookmarked
        ? `/bookmarks/remove/${articleId}/`
        : `/bookmarks/add/${articleId}/`;

      try {
        const res = await fetch(url, {
          method: 'POST',
          headers: {
            'X-CSRFToken': getCookie('csrftoken'),
            'Content-Type': 'application/json'
          }
        });
        if (res.ok) {
          bookmarkBtn.classList.toggle('btn-action--bookmarked');
          const icon = bookmarkBtn.querySelector('.bookmark-icon');
          if (icon) icon.textContent = isBookmarked ? '☆' : '★';
          const label = bookmarkBtn.querySelector('.bookmark-label');
          if (label) label.textContent = isBookmarked ? 'Зберегти' : 'Збережено';
        }
      } catch (err) {
        console.error('Bookmark error:', err);
      }
    });
  }

  const filterChips = document.querySelectorAll('.filter-chip');

  filterChips.forEach(chip => {
    chip.addEventListener('click', () => {
      const group = chip.dataset.group || 'default';
      document.querySelectorAll(`.filter-chip[data-group="${group}"]`)
              .forEach(c => c.classList.remove('active'));
      chip.classList.add('active');

      // Update hidden input or submit form
      const hiddenInput = document.getElementById('filterCategory');
      if (hiddenInput) {
        hiddenInput.value = chip.dataset.value || '';
        chip.closest('form')?.submit();
      }
    });
  });

  const editorBtns = document.querySelectorAll('.editor-btn[data-cmd]');
  const visualEditor = document.getElementById('visualEditor');
  const hiddenContent = document.querySelector('textarea[name="content"]');

  if (visualEditor && hiddenContent) {
    hiddenContent.removeAttribute('required');

    editorBtns.forEach(btn => {
      btn.addEventListener('mousedown', e => {
        e.preventDefault();
        
        const cmd = btn.dataset.cmd;
        let val = btn.dataset.val || null;

        if (cmd === 'clearAll') {
          document.execCommand('removeFormat', false, null);
          document.execCommand('unlink', false, null);
          document.execCommand('formatBlock', false, 'P');
          visualEditor.focus();
          return;
        }

        if (cmd === 'makeNormal') {
          document.execCommand('formatBlock', false, 'P');
          document.execCommand('removeFormat', false, null);
          visualEditor.focus();
          return;
        }

        if (cmd === 'createLink') {
          val = prompt('Введіть веб-адресу (наприклад, https://google.com):', 'https://');
          if (!val) return;
        } 
        
        if (cmd === 'insertMedia') {
          const embedCode = prompt('Вставте HTML-код вбудовування (iframe) з YouTube, SoundCloud, Spotify тощо:');
          
          if (!embedCode) return;

          if (embedCode.includes('<iframe')) {
            const wrappedCode = `<div class="media-embed" contenteditable="false">${embedCode}</div><p><br></p>`;
            document.execCommand('insertHTML', false, wrappedCode);
          } else {
            alert('Помилка: Будь ласка, вставте коректний код вбудовування (він має починатися з <iframe...).');
          }
          visualEditor.focus();
          return;
        }

        if (cmd === 'insertImage') {
          const url = prompt('Введіть URL-адресу зображення:');
          if (url) document.execCommand('insertImage', false, url);
          visualEditor.focus();
          return;
        }

        document.execCommand(cmd, false, val);
        visualEditor.focus();
      });
    });

    const form = visualEditor.closest('form');
    if (form) {
      form.addEventListener('submit', (e) => {
        if (visualEditor.innerText.trim() === '') {
            e.preventDefault();
            alert("Будь ласка, введіть текст статті!");
            return;
        }
        hiddenContent.value = visualEditor.innerHTML;
      });
    }
  }

  const cards = document.querySelectorAll('.article-card, .category-card');

  if ('IntersectionObserver' in window) {
    const cardObserver = new IntersectionObserver(entries => {
      entries.forEach((entry, i) => {
        if (entry.isIntersecting) {
          entry.target.style.opacity = '1';
          entry.target.style.transform = 'translateY(0)';
          cardObserver.unobserve(entry.target);
        }
      });
    }, { threshold: 0.08 });

    cards.forEach((card, i) => {
      card.style.opacity = '0';
      card.style.transform = 'translateY(12px)';
      card.style.transition = `opacity 400ms ease ${i * 50}ms, transform 400ms ease ${i * 50}ms, background var(--transition)`;
      cardObserver.observe(card);
    });
  }

  function getCookie(name) {
    let value = null;
    document.cookie.split(';').forEach(c => {
      const [k, v] = c.trim().split('=');
      if (k === name) value = decodeURIComponent(v);
    });
    return value;
  }

});