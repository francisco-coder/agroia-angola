/* ==========================================================================
   COMPONENT JS: MENUS
   JavaScript 100% nativo (zero dependências).
   Controla:
   - Dropdown Menus com auto-flip de colisão (align-end / drop-up)
   - Cascading Submenus (hover + ArrowRight / ArrowLeft)
   - Navegação por teclado WAI-ARIA + Typeahead (primeira letra)
   - Checkbox & Radio Menu Items + Exposed Dropdown Select
   - Context Menu (clique direito com viewport clamping)
   - Searchable Menu em tempo real
   ========================================================================== */

(function (global) {
  'use strict';

  function getMenuItems(menu) {
    return Array.from(menu.children)
      .flatMap((child) => {
        if (child.classList.contains('ds-menu__submenu-wrap')) {
          return child.querySelector(':scope > .ds-menu__item');
        }
        if (child.getAttribute('role') === 'group') {
          return Array.from(child.querySelectorAll(':scope > .ds-menu__item'));
        }
        return child.classList.contains('ds-menu__item') ? child : null;
      })
      .filter((el) => el && !el.disabled && !el.hidden);
  }

  function closeAllMenus(exceptMenu = null) {
    document.querySelectorAll('.ds-menu.is-open').forEach((menu) => {
      if (menu === exceptMenu || (exceptMenu && menu.contains(exceptMenu))) return;
      if (menu.classList.contains('ds-menu--static')) return;
      menu.classList.remove('is-open', 'is-align-end', 'is-drop-up', 'is-flip-left');
      const wrap = menu.closest('.ds-menu-anchor, .ds-select, .ds-menu__submenu-wrap');
      const trig = wrap?.querySelector(':scope > [data-menu-trigger], :scope > .ds-select__trigger, :scope > .ds-menu__submenu-trigger');
      if (trig) trig.setAttribute('aria-expanded', 'false');
    });
  }

  function openMenu(menu, trigger) {
    if (!menu) return;
    closeAllMenus(menu);

    menu.classList.remove('is-align-end', 'is-drop-up');
    menu.classList.add('is-open');
    if (trigger) trigger.setAttribute('aria-expanded', 'true');

    // Auto-flip se colidir com bordas da viewport
    const rect = menu.getBoundingClientRect();
    if (rect.right > window.innerWidth - 12) {
      menu.classList.add('is-align-end');
    }
    if (rect.bottom > window.innerHeight - 12 && rect.top > rect.height + 20) {
      menu.classList.add('is-drop-up');
    }

    const search = menu.querySelector('.ds-menu__search');
    if (search) {
      search.value = '';
      menu.querySelectorAll('.ds-menu__item').forEach((i) => (i.hidden = false));
      setTimeout(() => search.focus(), 20);
    } else {
      const items = getMenuItems(menu);
      if (items[0]) items[0].focus();
    }
  }

  function openSubmenu(wrap) {
    const sub = wrap.querySelector(':scope > .ds-menu--sub');
    const trig = wrap.querySelector(':scope > .ds-menu__submenu-trigger');
    if (!sub) return;

    const parentMenu = wrap.closest('.ds-menu');
    parentMenu?.querySelectorAll('.ds-menu--sub.is-open').forEach((other) => {
      if (other !== sub) other.classList.remove('is-open', 'is-flip-left');
    });

    sub.classList.remove('is-flip-left');
    sub.classList.add('is-open');
    if (trig) trig.setAttribute('aria-expanded', 'true');

    const rect = sub.getBoundingClientRect();
    if (rect.right > window.innerWidth - 12) {
      sub.classList.add('is-flip-left');
    }
  }

  /* ------------------------------------------------------------------------
     1. CLIQUES (TRIGGERS, ITENS, CHECKBOX/RADIO, SELECT)
     ------------------------------------------------------------------------ */
  document.addEventListener('click', (e) => {
    const trigger = e.target.closest('[data-menu-trigger], .ds-select__trigger');
    if (trigger) {
      const anchor = trigger.closest('.ds-menu-anchor, .ds-select');
      const menu = anchor && anchor.querySelector(':scope > .ds-menu');
      if (!menu) return;
      if (menu.classList.contains('is-open')) {
        closeAllMenus(null);
      } else {
        openMenu(menu, trigger);
      }
      return;
    }

    const subTrigger = e.target.closest('.ds-menu__submenu-trigger');
    if (subTrigger) {
      e.stopPropagation();
      const wrap = subTrigger.closest('.ds-menu__submenu-wrap');
      if (wrap) openSubmenu(wrap);
      return;
    }

    const item = e.target.closest('.ds-menu__item');
    if (item && !item.disabled) {
      const role = item.getAttribute('role');
      const menu = item.closest('.ds-menu');
      const label = item.querySelector('.ds-menu__label')?.textContent.trim() || item.textContent.trim();

      if (role === 'menuitemcheckbox') {
        const next = item.getAttribute('aria-checked') !== 'true';
        item.setAttribute('aria-checked', String(next));
        item.dispatchEvent(
          new CustomEvent('ds:menu-select', {
            bubbles: true,
            detail: { label, checked: next, role },
          })
        );
        return; // Mantém aberto para multi-seleção
      }

      if (role === 'menuitemradio') {
        const group = item.closest('[role="group"], .ds-menu');
        group?.querySelectorAll('[role="menuitemradio"]').forEach((r) => {
          r.setAttribute('aria-checked', String(r === item));
        });

        const select = item.closest('.ds-select');
        if (select) {
          const valEl = select.querySelector('.ds-select__value');
          if (valEl) valEl.textContent = label;
        }
      }

      item.dispatchEvent(
        new CustomEvent('ds:menu-select', {
          bubbles: true,
          detail: { label, role },
        })
      );

      if (menu && !menu.classList.contains('ds-menu--static')) {
        closeAllMenus(null);
      }
      return;
    }

    if (!e.target.closest('.ds-menu')) {
      closeAllMenus(null);
    }
  });

  // Hover em submenus cascata
  document.addEventListener('pointerenter', (e) => {
    const wrap = e.target.closest?.('.ds-menu__submenu-wrap');
    if (wrap) openSubmenu(wrap);
  }, true);

  /* ------------------------------------------------------------------------
     2. TECLADO WAI-ARIA + TYPEAHEAD
     ------------------------------------------------------------------------ */
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      const openMenuEl = document.querySelector('.ds-menu.is-open:not(.ds-menu--static)');
      if (openMenuEl) {
        const wrap = openMenuEl.closest('.ds-menu-anchor, .ds-select');
        const trig = wrap?.querySelector('[data-menu-trigger], .ds-select__trigger');
        closeAllMenus(null);
        if (trig) trig.focus();
      }
      return;
    }

    const activeItem = e.target.closest?.('.ds-menu__item');
    if (!activeItem) return;
    const menu = activeItem.closest('.ds-menu');
    if (!menu) return;

    const items = getMenuItems(menu);
    const idx = items.indexOf(activeItem);

    if (e.key === 'ArrowDown') {
      e.preventDefault();
      items[(idx + 1) % items.length]?.focus();
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      items[(idx - 1 + items.length) % items.length]?.focus();
    } else if (e.key === 'Home') {
      e.preventDefault();
      items[0]?.focus();
    } else if (e.key === 'End') {
      e.preventDefault();
      items[items.length - 1]?.focus();
    } else if (e.key === 'ArrowRight' && activeItem.classList.contains('ds-menu__submenu-trigger')) {
      e.preventDefault();
      const wrap = activeItem.closest('.ds-menu__submenu-wrap');
      openSubmenu(wrap);
      const sub = wrap.querySelector(':scope > .ds-menu--sub');
      const subItems = sub ? getMenuItems(sub) : [];
      subItems[0]?.focus();
    } else if (e.key === 'ArrowLeft' && menu.classList.contains('ds-menu--sub')) {
      e.preventDefault();
      const parentTrig = menu.parentElement?.querySelector(':scope > .ds-menu__submenu-trigger');
      menu.classList.remove('is-open');
      if (parentTrig) {
        parentTrig.setAttribute('aria-expanded', 'false');
        parentTrig.focus();
      }
    } else if (e.key.length === 1 && !e.ctrlKey && !e.metaKey && !e.altKey) {
      // Typeahead
      const char = e.key.toLowerCase();
      const ordered = [...items.slice(idx + 1), ...items.slice(0, idx + 1)];
      const match = ordered.find((el) => el.textContent.trim().toLowerCase().startsWith(char));
      if (match) match.focus();
    }
  });

  /* ------------------------------------------------------------------------
     3. CONTEXT MENU (BOTÃO DIREITO COM VIEWPORT CLAMPING)
     ------------------------------------------------------------------------ */
  document.addEventListener('contextmenu', (e) => {
    const zone = e.target.closest('[data-context-menu]');
    if (!zone) return;
    const menuId = zone.dataset.contextMenu;
    const menu = document.getElementById(menuId);
    if (!menu) return;

    e.preventDefault();
    closeAllMenus(null);
    menu.classList.add('is-open');

    const rect = menu.getBoundingClientRect();
    const x = Math.min(e.clientX, window.innerWidth - rect.width - 10);
    const y = Math.min(e.clientY, window.innerHeight - rect.height - 10);
    menu.style.left = `${Math.max(8, x)}px`;
    menu.style.top = `${Math.max(8, y)}px`;

    const items = getMenuItems(menu);
    items[0]?.focus();
  });

  /* ------------------------------------------------------------------------
     4. SEARCHABLE MENU EM TEMPO REAL
     ------------------------------------------------------------------------ */
  document.addEventListener('input', (e) => {
    if (!e.target.classList.contains('ds-menu__search')) return;
    const menu = e.target.closest('.ds-menu');
    if (!menu) return;
    const q = e.target.value.trim().toLowerCase();
    menu.querySelectorAll('.ds-menu__item').forEach((item) => {
      item.hidden = q !== '' && !item.textContent.toLowerCase().includes(q);
    });
  });

  global.DSMenu = {
    open: openMenu,
    closeAll: () => closeAllMenus(null),
  };
})(window);
