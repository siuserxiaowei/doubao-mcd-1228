(function () {
  'use strict';

  var STORAGE_PREFIX = 'doubao-mcd-1228:';
  var DATA = window.DOUBAO_MCD_DATA || { creators: [] };

  var state = {
    query: '',
    track: 'ALL',
    platform: 'ALL',
    metOnly: false,
    metIds: loadMetIds()
  };

  function loadMetIds() {
    try {
      var raw = localStorage.getItem(STORAGE_PREFIX + 'met');
      var arr = raw ? JSON.parse(raw) : [];
      return new Set(Array.isArray(arr) ? arr : []);
    } catch (e) {
      return new Set();
    }
  }

  function saveMetIds() {
    try {
      localStorage.setItem(STORAGE_PREFIX + 'met', JSON.stringify(Array.from(state.metIds)));
    } catch (e) {}
  }

  var toastTimer = null;
  function showToast(msg) {
    var el = document.getElementById('toast');
    if (!el) return;
    el.textContent = msg;
    el.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () {
      el.hidden = true;
    }, 2000);
  }

  function copyText(text, label) {
    if (!text) return;
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function () {
        showToast('已复制：' + (label || text));
      }).catch(function () {
        fallbackCopy(text, label);
      });
    } else {
      fallbackCopy(text, label);
    }
  }

  function fallbackCopy(text, label) {
    var ta = document.createElement('textarea');
    ta.value = text;
    ta.setAttribute('readonly', '');
    ta.style.position = 'fixed';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    try {
      document.execCommand('copy');
      showToast('已复制：' + (label || text));
    } catch (e) {
      showToast('请手动复制：' + text);
    }
    document.body.removeChild(ta);
  }

  /* Theme & Grid Controls */
  function initTheme() {
    var current = document.documentElement.getAttribute('data-theme') || 'dark';
    var buttons = document.querySelectorAll('[data-theme-set]');
    function sync(theme) {
      document.documentElement.setAttribute('data-theme', theme);
      buttons.forEach(function (btn) {
        btn.setAttribute('aria-pressed', btn.getAttribute('data-theme-set') === theme ? 'true' : 'false');
      });
      try {
        localStorage.setItem(STORAGE_PREFIX + 'theme', theme);
      } catch (e) {}
    }
    sync(current);
    buttons.forEach(function (btn) {
      btn.addEventListener('click', function () {
        sync(btn.getAttribute('data-theme-set'));
      });
    });

    var gridBtn = document.getElementById('gridToggleBtn');
    if (gridBtn) {
      var gridOff = document.documentElement.getAttribute('data-grid') === 'off';
      gridBtn.setAttribute('aria-pressed', gridOff ? 'false' : 'true');
      gridBtn.addEventListener('click', function () {
        var nextOff = document.documentElement.getAttribute('data-grid') !== 'off';
        if (nextOff) {
          document.documentElement.setAttribute('data-grid', 'off');
        } else {
          document.documentElement.removeAttribute('data-grid');
        }
        gridBtn.setAttribute('aria-pressed', nextOff ? 'false' : 'true');
        try {
          localStorage.setItem(STORAGE_PREFIX + 'grid', nextOff ? 'off' : 'on');
        } catch (e) {}
      });
    }
  }

  /* Creator Filtering & Met Check-in */
  function updateMetUI() {
    var countEl = document.getElementById('metCountNum');
    if (countEl) {
      countEl.textContent = String(state.metIds.size);
    }
    document.querySelectorAll('.creator-card[data-id]').forEach(function (card) {
      var id = card.getAttribute('data-id');
      var isMet = state.metIds.has(id);
      card.classList.toggle('is-met', isMet);
      var btn = card.querySelector('.met-btn');
      if (btn) {
        btn.setAttribute('aria-pressed', isMet ? 'true' : 'false');
        btn.textContent = isMet ? '✓ 已互关' : '+ 互关打卡';
      }
    });
  }

  function applyFilters() {
    var q = state.query.trim().toLowerCase();
    var cards = document.querySelectorAll('.creator-card[data-id]');
    var shown = 0;

    cards.forEach(function (card) {
      var id = card.getAttribute('data-id');
      var tracks = (card.getAttribute('data-tracks') || '').split('|');
      var platforms = (card.getAttribute('data-platforms') || '').split('|');
      var haystack = (card.getAttribute('data-search') || '').toLowerCase();

      var okTrack = state.track === 'ALL' || tracks.indexOf(state.track) !== -1;
      var okPlatform = state.platform === 'ALL' || platforms.indexOf(state.platform) !== -1;
      var okMet = !state.metOnly || state.metIds.has(id);
      var okQuery = !q || haystack.indexOf(q) !== -1;

      var visible = okTrack && okPlatform && okMet && okQuery;
      card.hidden = !visible;
      if (visible) shown += 1;
    });

    var meta = document.getElementById('resultMeta');
    if (meta) {
      meta.textContent = '当前展示 ' + shown + ' / ' + cards.length + ' 位已核验博主（支持一键复制公众号名、本地勾选互关进度）';
    }
    var empty = document.getElementById('emptyState');
    if (empty) {
      empty.hidden = shown > 0;
    }
  }

  function resetFilters() {
    state.query = '';
    state.track = 'ALL';
    state.platform = 'ALL';
    state.metOnly = false;
    var input = document.getElementById('searchInput');
    if (input) input.value = '';
    var metBtn = document.getElementById('metOnlyBtn');
    if (metBtn) metBtn.setAttribute('aria-pressed', 'false');
    document.querySelectorAll('#trackPills .filter-pill').forEach(function (b) {
      b.classList.toggle('is-active', b.getAttribute('data-track') === 'ALL');
    });
    document.querySelectorAll('#platformPills .filter-pill').forEach(function (b) {
      b.classList.toggle('is-active', b.getAttribute('data-platform') === 'ALL');
    });
    applyFilters();
  }

  function initDirectory() {
    var searchInput = document.getElementById('searchInput');
    if (searchInput) {
      searchInput.addEventListener('input', function () {
        state.query = searchInput.value;
        applyFilters();
      });
    }

    var focusBtn = document.getElementById('focusSearchBtn');
    if (focusBtn && searchInput) {
      focusBtn.addEventListener('click', function () {
        document.getElementById('directory').scrollIntoView({ behavior: 'smooth' });
        setTimeout(function () {
          searchInput.focus();
        }, 250);
      });
    }

    document.addEventListener('keydown', function (e) {
      if (e.key === '/' && document.activeElement !== searchInput && !/INPUT|TEXTAREA/.test(document.activeElement.tagName)) {
        e.preventDefault();
        if (searchInput) {
          searchInput.scrollIntoView({ behavior: 'smooth', block: 'center' });
          searchInput.focus();
        }
      } else if (e.key === 'Escape' && document.activeElement === searchInput && searchInput.value) {
        searchInput.value = '';
        state.query = '';
        applyFilters();
      }
    });

    document.querySelectorAll('#trackPills .filter-pill').forEach(function (btn) {
      btn.addEventListener('click', function () {
        state.track = btn.getAttribute('data-track');
        document.querySelectorAll('#trackPills .filter-pill').forEach(function (b) {
          b.classList.toggle('is-active', b === btn);
        });
        applyFilters();
      });
    });

    document.querySelectorAll('#platformPills .filter-pill').forEach(function (btn) {
      btn.addEventListener('click', function () {
        state.platform = btn.getAttribute('data-platform');
        document.querySelectorAll('#platformPills .filter-pill').forEach(function (b) {
          b.classList.toggle('is-active', b === btn);
        });
        applyFilters();
      });
    });

    var metOnlyBtn = document.getElementById('metOnlyBtn');
    if (metOnlyBtn) {
      metOnlyBtn.addEventListener('click', function () {
        state.metOnly = !state.metOnly;
        metOnlyBtn.setAttribute('aria-pressed', state.metOnly ? 'true' : 'false');
        applyFilters();
      });
    }

    ['resetFilterBtn', 'emptyResetBtn'].forEach(function (id) {
      var b = document.getElementById(id);
      if (b) b.addEventListener('click', resetFilters);
    });

    document.addEventListener('click', function (e) {
      var copyBtn = e.target.closest('[data-copy]');
      if (copyBtn) {
        copyText(copyBtn.getAttribute('data-copy'), copyBtn.getAttribute('data-copy-label'));
        return;
      }
      var metBtn = e.target.closest('.met-btn');
      if (metBtn) {
        var card = metBtn.closest('.creator-card[data-id]');
        if (!card) return;
        var id = card.getAttribute('data-id');
        if (state.metIds.has(id)) {
          state.metIds.delete(id);
          showToast('已取消互关标记');
        } else {
          state.metIds.add(id);
          showToast('已标记现场互关 ✓');
        }
        saveMetIds();
        updateMetUI();
        if (state.metOnly) applyFilters();
      }
    });

    updateMetUI();
    applyFilters();
  }

  /* 4-Tab Workbench */
  function initTabs() {
    var tabs = document.querySelectorAll('.wb-tab');
    var panels = document.querySelectorAll('.wb-panel');
    tabs.forEach(function (tab) {
      tab.addEventListener('click', function () {
        var target = tab.getAttribute('data-tab');
        tabs.forEach(function (t) {
          var active = t === tab;
          t.classList.toggle('is-active', active);
          t.setAttribute('aria-selected', active ? 'true' : 'false');
        });
        panels.forEach(function (p) {
          var active = p.id === 'tab-' + target;
          p.classList.toggle('is-active', active);
          p.hidden = !active;
        });
      });
    });
  }

  /* Fullscreen Lightbox */
  function initLightbox() {
    var lb = document.getElementById('lightbox');
    var lbImg = document.getElementById('lbImg');
    var lbCap = document.getElementById('lbCaption');
    var triggers = Array.from(document.querySelectorAll('.photo-trigger[data-photo-idx]'));
    if (!lb || !lbImg || !triggers.length) return;

    var currentIdx = 0;

    function show(idx) {
      currentIdx = (idx + triggers.length) % triggers.length;
      var btn = triggers[currentIdx];
      lbImg.src = btn.getAttribute('data-full-src') || '';
      lbImg.alt = btn.getAttribute('data-title') || '';
      lbCap.textContent = (currentIdx + 1) + ' / ' + triggers.length + ' · ' + (btn.getAttribute('data-title') || '') + ' — ' + (btn.getAttribute('data-caption') || '');
      lb.hidden = false;
      document.body.style.overflow = 'hidden';
    }

    function close() {
      lb.hidden = true;
      document.body.style.overflow = '';
    }

    triggers.forEach(function (btn, idx) {
      btn.addEventListener('click', function () {
        show(idx);
      });
    });

    document.getElementById('lbClose').addEventListener('click', close);
    document.getElementById('lbPrev').addEventListener('click', function () { show(currentIdx - 1); });
    document.getElementById('lbNext').addEventListener('click', function () { show(currentIdx + 1); });
    lb.addEventListener('click', function (e) {
      if (e.target === lb) close();
    });
    document.addEventListener('keydown', function (e) {
      if (lb.hidden) return;
      if (e.key === 'Escape') close();
      else if (e.key === 'ArrowLeft') show(currentIdx - 1);
      else if (e.key === 'ArrowRight') show(currentIdx + 1);
    });
  }

  initTheme();
  initDirectory();
  initTabs();
  initLightbox();
})();
