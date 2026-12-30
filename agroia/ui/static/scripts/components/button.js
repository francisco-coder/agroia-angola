/* ==========================================================================
   COMPONENT JS: BUTTONS
   JavaScript nativo (zero dependências, event delegation para suportar DOM dinâmico).
   ========================================================================== */

(function (global) {
  'use strict';

  const INTERACTIVE_SELECTOR =
    '.ds-btn, .ds-icon-btn, .ds-fab, .ds-segmented__item, .ds-connected-btn';
  const prefersReducedMotion = () =>
    window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function isInteractiveDisabled(el) {
    return (
      el.disabled ||
      el.getAttribute('aria-disabled') === 'true' ||
      el.getAttribute('data-loading') === 'true'
    );
  }

  /* ------------------------------------------------------------------------
     1. RIPPLE TÁTIL DIRECIONAL
     ------------------------------------------------------------------------ */
  function spawnRipple(target, clientX, clientY) {
    if (!target || isInteractiveDisabled(target) || prefersReducedMotion()) return;

    const rect = target.getBoundingClientRect();
    if (!rect.width || !rect.height) return;

    const isKeyboardOrigin = clientX === 0 && clientY === 0;
    const x = isKeyboardOrigin ? rect.width / 2 : clientX - rect.left;
    const y = isKeyboardOrigin ? rect.height / 2 : clientY - rect.top;

    const maxDistX = Math.max(x, rect.width - x);
    const maxDistY = Math.max(y, rect.height - y);
    const radius = Math.hypot(maxDistX, maxDistY);
    const diameter = Math.ceil(radius * 2);

    const host = document.createElement('span');
    host.className = 'ds-ripple-host';
    host.setAttribute('aria-hidden', 'true');

    const circle = document.createElement('span');
    circle.className = 'ds-ripple';
    circle.style.width = `${diameter}px`;
    circle.style.height = `${diameter}px`;
    circle.style.left = `${x}px`;
    circle.style.top = `${y}px`;

    host.appendChild(circle);
    target.appendChild(host);

    const cleanup = () => {
      if (host.parentNode) host.remove();
    };

    circle.addEventListener('animationend', cleanup, { once: true });
    setTimeout(cleanup, 520);
  }

  document.addEventListener('pointerdown', (event) => {
    if (event.button !== 0) return;
    const target = event.target.closest(INTERACTIVE_SELECTOR);
    if (target) {
      spawnRipple(target, event.clientX, event.clientY);
    }
  });

  /* ------------------------------------------------------------------------
     2. ICON BUTTONS COM ESTADO TOGGLE (aria-pressed)
     ------------------------------------------------------------------------ */
  document.addEventListener('click', (event) => {
    const iconBtn = event.target.closest('.ds-icon-btn[aria-pressed]');
    if (!iconBtn || isInteractiveDisabled(iconBtn)) return;

    const nextPressed = iconBtn.getAttribute('aria-pressed') !== 'true';
    iconBtn.setAttribute('aria-pressed', String(nextPressed));

    iconBtn.dispatchEvent(
      new CustomEvent('ds:toggle', {
        bubbles: true,
        detail: { pressed: nextPressed },
      })
    );
  });

  /* ------------------------------------------------------------------------
     3. SEGMENTED & CONNECTED BUTTON GROUPS (Single-select & Multi-select + Teclado)
     ------------------------------------------------------------------------ */
  function getGroupContainer(item) {
    return item.closest('.ds-segmented, .ds-connected-group');
  }

  function getGroupItemSelector(group) {
    return group.classList.contains('ds-connected-group')
      ? '.ds-connected-btn'
      : '.ds-segmented__item';
  }

  function getSegmentedItems(group) {
    const sel = getGroupItemSelector(group);
    return Array.from(group.querySelectorAll(sel)).filter(
      (item) => !isInteractiveDisabled(item)
    );
  }

  function getSelectedValues(group) {
    const sel = getGroupItemSelector(group);
    return Array.from(group.querySelectorAll(sel))
      .filter(
        (item) =>
          item.getAttribute('aria-checked') === 'true' ||
          item.getAttribute('aria-pressed') === 'true'
      )
      .map((item) => item.dataset.value || item.textContent.trim());
  }

  document.addEventListener('click', (event) => {
    const item = event.target.closest('.ds-segmented__item, .ds-connected-btn');
    if (!item || isInteractiveDisabled(item)) return;

    const group = getGroupContainer(item);
    if (!group) return;

    const sel = getGroupItemSelector(group);
    const mode = group.dataset.selection || 'single';

    if (mode === 'single') {
      const items = group.querySelectorAll(sel);
      items.forEach((btn) => {
        const isTarget = btn === item;
        btn.setAttribute('aria-checked', String(isTarget));
        if (btn.getAttribute('role') === 'radio') {
          btn.setAttribute('tabindex', isTarget ? '0' : '-1');
        }
      });
    } else {
      const stateAttr = item.hasAttribute('aria-checked') ? 'aria-checked' : 'aria-pressed';
      const nextState = item.getAttribute(stateAttr) !== 'true';
      item.setAttribute(stateAttr, String(nextState));
    }

    const detail = { values: getSelectedValues(group) };
    group.dispatchEvent(new CustomEvent('ds:change', { bubbles: true, detail }));
    group.dispatchEvent(new CustomEvent('ds:segmented-change', { bubbles: true, detail }));
  });

  document.addEventListener('keydown', (event) => {
    const item = event.target.closest('.ds-segmented__item, .ds-connected-btn');
    if (!item) return;

    const group = getGroupContainer(item);
    if (!group) return;

    const items = getSegmentedItems(group);
    const currentIndex = items.indexOf(item);
    if (currentIndex === -1) return;

    let nextIndex = null;

    if (event.key === 'ArrowRight') {
      nextIndex = (currentIndex + 1) % items.length;
    } else if (event.key === 'ArrowLeft') {
      nextIndex = (currentIndex - 1 + items.length) % items.length;
    } else if (event.key === 'Home') {
      nextIndex = 0;
    } else if (event.key === 'End') {
      nextIndex = items.length - 1;
    }

    if (nextIndex !== null) {
      event.preventDefault();
      const target = items[nextIndex];
      target.focus();
      if ((group.dataset.selection || 'single') === 'single') {
        target.click();
      }
    }
  });

  /* ------------------------------------------------------------------------
     4. SPLIT BUTTONS (Menu Popover Acessível)
     ------------------------------------------------------------------------ */
  function closeAllSplitMenus(exceptContainer) {
    document.querySelectorAll('.ds-split-btn').forEach((split) => {
      if (split === exceptContainer) return;
      const trigger = split.querySelector('.ds-split-btn__trigger');
      const menu = split.querySelector('.ds-split-menu');
      if (trigger) trigger.setAttribute('aria-expanded', 'false');
      if (menu) menu.classList.remove('is-open');
    });
  }

  document.addEventListener('click', (event) => {
    const trigger = event.target.closest('.ds-split-btn__trigger');
    if (trigger && !isInteractiveDisabled(trigger)) {
      const split = trigger.closest('.ds-split-btn');
      const menu = split && split.querySelector('.ds-split-menu');
      if (!menu) return;

      const isOpen = trigger.getAttribute('aria-expanded') === 'true';
      closeAllSplitMenus(split);

      trigger.setAttribute('aria-expanded', String(!isOpen));
      menu.classList.toggle('is-open', !isOpen);

      if (!isOpen) {
        const firstItem = menu.querySelector('.ds-split-menu__item');
        if (firstItem) firstItem.focus();
      }
      return;
    }

    const menuItem = event.target.closest('.ds-split-menu__item');
    if (menuItem) {
      const split = menuItem.closest('.ds-split-btn');
      closeAllSplitMenus(null);
      if (split) {
        split.dispatchEvent(
          new CustomEvent('ds:split-select', {
            bubbles: true,
            detail: { label: menuItem.textContent.trim() },
          })
        );
      }
      return;
    }

    if (!event.target.closest('.ds-split-btn')) {
      closeAllSplitMenus(null);
    }
  });

  document.addEventListener('keydown', (event) => {
    const openMenu = document.querySelector('.ds-split-menu.is-open');
    if (!openMenu) return;

    if (event.key === 'Escape') {
      const split = openMenu.closest('.ds-split-btn');
      const trigger = split && split.querySelector('.ds-split-btn__trigger');
      closeAllSplitMenus(null);
      if (trigger) trigger.focus();
      return;
    }

    if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
      const items = Array.from(openMenu.querySelectorAll('.ds-split-menu__item:not(:disabled)'));
      if (!items.length) return;
      event.preventDefault();
      const idx = items.indexOf(document.activeElement);
      const nextIdx =
        event.key === 'ArrowDown'
          ? (idx + 1) % items.length
          : (idx - 1 + items.length) % items.length;
      items[nextIdx].focus();
    }
  });

  /* ------------------------------------------------------------------------
     5. API PÚBLICA DE BOTÕES (Loading sem layout shift, etc.)
     ------------------------------------------------------------------------ */
  const DSButton = {
    setLoading(button, isLoading) {
      if (!button) return;
      if (isLoading) {
        if (!button.querySelector('.ds-btn__spinner')) {
          const spinner = document.createElement('span');
          spinner.className = 'ds-btn__spinner';
          spinner.setAttribute('aria-hidden', 'true');
          button.appendChild(spinner);
        }
        button.setAttribute('data-loading', 'true');
        button.setAttribute('aria-busy', 'true');
      } else {
        button.removeAttribute('data-loading');
        button.removeAttribute('aria-busy');
      }
    },

    simulateLoading(button, durationMs = 1500) {
      if (!button || button.getAttribute('data-loading') === 'true') return;
      this.setLoading(button, true);
      setTimeout(() => {
        this.setLoading(button, false);
      }, durationMs);
    },
  };

  global.DSButton = DSButton;
})(window);
