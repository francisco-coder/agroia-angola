/* ==========================================================================
   COMPONENT: SNACKBARS (MD3 Complete + SuperSet Extensions)
   - MD3 Single-line, Two-line, Longer-Action Stacked, Queue Mode (1 por vez)
   - SuperSet:
     * Stacked Deck Mode (até 3 empilhados com expansão no hover)
     * 6 Posições configuráveis no viewport
     * Auto-dismiss com barra de progresso + Pause-on-Hover / Focus
     * Swipe-to-Dismiss (Pointer Events 1:1)
     * Promise / Async lifecycle (Loading -> Success / Error in-place)
     * Variantes neutras (Inverse MD3 vs Light Elevated) + Escape dismiss
   ========================================================================== */
(function (global) {
  'use strict';

  var config = {
    position: 'bottom-left',
    mode: 'stack', // 'stack' | 'queue'
    maxVisible: 3,
    duration: 4500,
  };

  var regionEl = null;
  var activeItems = [];
  var queueItems = [];
  var uidCounter = 0;

  var TONE_ICONS = {
    info: '<svg class="ds-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M12 16v-4M12 8h.01"/></svg>',
    success: '<svg class="ds-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><path d="m9 11 3 3L22 4"/></svg>',
    warning: '<svg class="ds-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/><path d="M12 9v4M12 17h.01"/></svg>',
    error: '<svg class="ds-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="m15 9-6 6M9 9l6 6"/></svg>',
    loading: '<span class="ds-snackbar__spinner" aria-hidden="true"></span>',
  };

  var CLOSE_ICON =
    '<svg class="ds-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 6 6 18M6 6l12 12"/></svg>';

  function ensureRegion() {
    if (regionEl && document.body.contains(regionEl)) return regionEl;
    regionEl = document.createElement('div');
    regionEl.className = 'ds-snackbar-region';
    regionEl.setAttribute('data-position', config.position);
    regionEl.setAttribute('data-mode', config.mode);
    regionEl.setAttribute('aria-label', 'Notificações');
    document.body.appendChild(regionEl);
    return regionEl;
  }

  function emit(name, detail) {
    document.dispatchEvent(new CustomEvent(name, { bubbles: true, detail: detail }));
  }

  function configure(next) {
    if (!next || typeof next !== 'object') return;
    if (next.position) config.position = next.position;
    if (next.mode === 'stack' || next.mode === 'queue') config.mode = next.mode;
    if (typeof next.maxVisible === 'number' && next.maxVisible >= 1) {
      config.maxVisible = next.maxVisible;
    }
    if (typeof next.duration === 'number' && next.duration >= 0) {
      config.duration = next.duration;
    }
    if (regionEl) {
      regionEl.setAttribute('data-position', config.position);
      regionEl.setAttribute('data-mode', config.mode);
    }
    drainQueue();
  }

  function buildIconMarkup(tone) {
    if (!tone || tone === 'default') return '';
    return TONE_ICONS[tone] || '';
  }

  function renderItemContent(item) {
    var opts = item.opts;
    var el = item.el;

    el.classList.toggle('ds-snackbar--light', opts.surface === 'light');
    el.classList.toggle('ds-snackbar--stacked', Boolean(opts.stacked));

    if (opts.tone && opts.tone !== 'default') {
      el.setAttribute('data-tone', opts.tone);
    } else {
      el.removeAttribute('data-tone');
    }

    var isAssertive = opts.tone === 'error';
    el.setAttribute('role', isAssertive ? 'alert' : 'status');
    el.setAttribute('aria-live', isAssertive ? 'assertive' : 'polite');

    el.innerHTML = '';

    // Body
    var body = document.createElement('div');
    body.className = 'ds-snackbar__body';

    var iconHtml = buildIconMarkup(opts.tone);
    if (iconHtml) {
      var iconWrap = document.createElement('span');
      iconWrap.className = 'ds-snackbar__icon';
      iconWrap.setAttribute('aria-hidden', 'true');
      iconWrap.innerHTML = iconHtml;
      body.appendChild(iconWrap);
    }

    var content = document.createElement('div');
    content.className = 'ds-snackbar__content';

    var msgEl = document.createElement('span');
    msgEl.className = 'ds-snackbar__message';
    msgEl.textContent = opts.message || '';
    content.appendChild(msgEl);

    if (opts.description) {
      var descEl = document.createElement('span');
      descEl.className = 'ds-snackbar__description';
      descEl.textContent = opts.description;
      content.appendChild(descEl);
    }

    body.appendChild(content);
    el.appendChild(body);

    // Actions
    var hasAction = Boolean(opts.action && opts.action.label);
    var showClose =
      opts.dismissible !== undefined ? Boolean(opts.dismissible) : opts.duration === 0;

    if (hasAction || showClose) {
      var actions = document.createElement('div');
      actions.className = 'ds-snackbar__actions';

      if (hasAction) {
        var actionBtn = document.createElement('button');
        actionBtn.type = 'button';
        actionBtn.className = 'ds-snackbar__action';
        actionBtn.textContent = opts.action.label;
        actionBtn.addEventListener('click', function (e) {
          e.stopPropagation();
          emit('ds:snackbar-action', {
            id: item.id,
            message: opts.message,
            action: opts.action.label,
          });
          if (typeof opts.action.onClick === 'function') {
            opts.action.onClick({ id: item.id, dismiss: function () { dismiss(item.id, 'action'); } });
          }
          if (opts.action.dismissOnClick !== false) {
            dismiss(item.id, 'action');
          }
        });
        actions.appendChild(actionBtn);
      }

      if (showClose) {
        var closeBtn = document.createElement('button');
        closeBtn.type = 'button';
        closeBtn.className = 'ds-snackbar__close';
        closeBtn.setAttribute('aria-label', 'Fechar notificação');
        closeBtn.innerHTML = CLOSE_ICON;
        closeBtn.addEventListener('click', function (e) {
          e.stopPropagation();
          dismiss(item.id, 'close');
        });
        actions.appendChild(closeBtn);
      }

      el.appendChild(actions);
    }

    // Progress Bar
    item.progressBar = null;
    if (opts.duration > 0 && opts.showProgress !== false) {
      var progressTrack = document.createElement('div');
      progressTrack.className = 'ds-snackbar__progress';
      progressTrack.setAttribute('aria-hidden', 'true');
      var bar = document.createElement('div');
      bar.className = 'ds-snackbar__progress-bar';
      bar.style.setProperty('--_progress', '1');
      progressTrack.appendChild(bar);
      el.appendChild(progressTrack);
      item.progressBar = bar;
    }
  }

  function startTimer(item) {
    stopTimer(item);
    var total = item.opts.duration;
    if (!total || total <= 0) return;

    item.remaining = total;
    item.lastTick = performance.now();

    function step(now) {
      if (item.closed) return;
      if (!item.paused) {
        var delta = now - item.lastTick;
        item.remaining = Math.max(0, item.remaining - delta);
        if (item.progressBar) {
          var ratio = Math.max(0, item.remaining / total);
          item.progressBar.style.setProperty('--_progress', String(ratio));
        }
        if (item.remaining <= 0) {
          dismiss(item.id, 'timeout');
          return;
        }
      }
      item.lastTick = now;
      item.rafId = requestAnimationFrame(step);
    }

    item.rafId = requestAnimationFrame(step);
  }

  function stopTimer(item) {
    if (item.rafId) {
      cancelAnimationFrame(item.rafId);
      item.rafId = null;
    }
  }

  function bindInteractions(item) {
    var el = item.el;

    // Pause on hover / focus
    el.addEventListener('pointerenter', function () {
      item.paused = true;
    });
    el.addEventListener('pointerleave', function () {
      item.paused = false;
      item.lastTick = performance.now();
    });
    el.addEventListener('focusin', function () {
      item.paused = true;
    });
    el.addEventListener('focusout', function () {
      item.paused = false;
      item.lastTick = performance.now();
    });

    // Swipe-to-dismiss (horizontal Pointer Events 1:1)
    if (item.opts.swipeable !== false) {
      var startX = 0;
      var dx = 0;
      var dragging = false;

      el.addEventListener('pointerdown', function (e) {
        if (e.target.closest('button, a, input')) return;
        if (e.button !== 0 && e.pointerType === 'mouse') return;
        dragging = true;
        startX = e.clientX;
        dx = 0;
        item.paused = true;
        el.classList.add('is-swiping');
        try {
          el.setPointerCapture(e.pointerId);
        } catch (err) {
          // Ignore
        }
      });

      el.addEventListener('pointermove', function (e) {
        if (!dragging) return;
        dx = e.clientX - startX;
        el.style.setProperty('--_swipe-x', dx + 'px');
        el.style.opacity = String(Math.max(0.2, 1 - Math.abs(dx) / 220));
      });

      function finishSwipe(e) {
        if (!dragging) return;
        dragging = false;
        el.classList.remove('is-swiping');
        if (e && el.hasPointerCapture && el.hasPointerCapture(e.pointerId)) {
          try {
            el.releasePointerCapture(e.pointerId);
          } catch (err) {
            // Ignore
          }
        }
        if (Math.abs(dx) >= 84) {
          el.style.setProperty('--_swipe-x', (dx > 0 ? 220 : -220) + 'px');
          dismiss(item.id, 'swipe');
        } else {
          el.style.setProperty('--_swipe-x', '0px');
          el.style.opacity = '';
          item.paused = false;
          item.lastTick = performance.now();
        }
      }

      el.addEventListener('pointerup', finishSwipe);
      el.addEventListener('pointercancel', finishSwipe);
    }
  }

  function mountItem(item) {
    var host = ensureRegion();
    var el = document.createElement('div');
    el.className = 'ds-snackbar';
    el.dataset.snackbarId = item.id;
    item.el = el;

    renderItemContent(item);
    bindInteractions(item);

    host.appendChild(el);
    activeItems.push(item);

    // Trigger CSS enter transition
    requestAnimationFrame(function () {
      requestAnimationFrame(function () {
        if (!item.closed) el.classList.add('is-visible');
      });
    });

    startTimer(item);

    emit('ds:snackbar-open', {
      id: item.id,
      message: item.opts.message,
      tone: item.opts.tone || 'default',
    });
  }

  function drainQueue() {
    var limit = config.mode === 'queue' ? 1 : config.maxVisible;
    while (activeItems.length < limit && queueItems.length > 0) {
      var next = queueItems.shift();
      mountItem(next);
    }
  }

  function findActive(id) {
    for (var i = 0; i < activeItems.length; i++) {
      if (activeItems[i].id === id) return activeItems[i];
    }
    return null;
  }

  function update(id, patch) {
    var item = findActive(id);
    if (!item || item.closed) return false;
    item.opts = Object.assign({}, item.opts, patch);
    renderItemContent(item);
    startTimer(item);
    return true;
  }

  function dismiss(id, reason) {
    var idx = -1;
    for (var i = 0; i < activeItems.length; i++) {
      if (activeItems[i].id === id) {
        idx = i;
        break;
      }
    }
    if (idx === -1) {
      // Remove from queue if pending
      queueItems = queueItems.filter(function (q) {
        return q.id !== id;
      });
      return;
    }

    var item = activeItems[idx];
    if (item.closed) return;
    item.closed = true;
    stopTimer(item);
    activeItems.splice(idx, 1);

    if (item.el) {
      item.el.classList.remove('is-visible');
      item.el.classList.add('is-leaving');
      setTimeout(function () {
        if (item.el && item.el.parentNode) {
          item.el.parentNode.removeChild(item.el);
        }
      }, 240);
    }

    emit('ds:snackbar-dismiss', {
      id: item.id,
      message: item.opts.message,
      tone: item.opts.tone || 'default',
      reason: reason || 'programmatic',
    });

    drainQueue();
  }

  function dismissAll() {
    queueItems = [];
    var copy = activeItems.slice();
    for (var i = 0; i < copy.length; i++) {
      dismiss(copy[i].id, 'dismiss-all');
    }
  }

  function show(options) {
    var opts = typeof options === 'string' ? { message: options } : Object.assign({}, options);
    if (opts.duration === undefined) opts.duration = config.duration;
    if (!opts.tone) opts.tone = 'default';

    var id = opts.id || 'ds-sb-' + ++uidCounter;

    // Update existing in-place if same ID
    var existing = findActive(id);
    if (existing) {
      update(id, opts);
      return {
        id: id,
        dismiss: function () {
          dismiss(id, 'programmatic');
        },
        update: function (patch) {
          update(id, patch);
        },
      };
    }

    var item = {
      id: id,
      opts: opts,
      el: null,
      progressBar: null,
      paused: false,
      closed: false,
      rafId: null,
      remaining: opts.duration,
      lastTick: 0,
    };

    var limit = config.mode === 'queue' ? 1 : config.maxVisible;
    if (activeItems.length < limit) {
      mountItem(item);
    } else if (config.mode === 'stack') {
      // In stack mode, dismiss oldest to keep deck crisp
      dismiss(activeItems[0].id, 'overflow');
      mountItem(item);
    } else {
      queueItems.push(item);
    }

    return {
      id: id,
      dismiss: function () {
        dismiss(id, 'programmatic');
      },
      update: function (patch) {
        update(id, patch);
      },
    };
  }

  function promise(promiseOrFn, messages) {
    var msgs = messages || {};
    var handle = show({
      message: msgs.loading || 'Processando...',
      description: msgs.loadingDescription || '',
      tone: 'loading',
      duration: 0,
      dismissible: false,
      surface: msgs.surface || 'inverse',
    });

    var p = typeof promiseOrFn === 'function' ? promiseOrFn() : promiseOrFn;

    Promise.resolve(p)
      .then(function (result) {
        var successMsg =
          typeof msgs.success === 'function'
            ? msgs.success(result)
            : msgs.success || 'Operação concluída com sucesso.';
        handle.update({
          message: successMsg,
          description: msgs.successDescription || '',
          tone: 'success',
          duration: msgs.duration !== undefined ? msgs.duration : config.duration,
          dismissible: true,
        });
      })
      .catch(function (err) {
        var errMsg =
          typeof msgs.error === 'function'
            ? msgs.error(err)
            : msgs.error || 'Ocorreu um erro ao processar.';
        handle.update({
          message: errMsg,
          description: msgs.errorDescription || '',
          tone: 'error',
          duration: msgs.errorDuration !== undefined ? msgs.errorDuration : 6000,
          dismissible: true,
          action: msgs.retryAction || null,
        });
      });

    return handle;
  }

  // Escape key closes most recent snackbar
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && activeItems.length > 0) {
      var latest = activeItems[activeItems.length - 1];
      dismiss(latest.id, 'escape');
    }
  });

  global.DSSnackbar = {
    configure: configure,
    show: show,
    update: update,
    promise: promise,
    dismiss: dismiss,
    dismissAll: dismissAll,
  };
})(window);
