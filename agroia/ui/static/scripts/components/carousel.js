/* ==========================================================================
   COMPONENT JS: CAROUSEL
   JavaScript 100% nativo (zero dependências).
   Controla:
   - Multi-browse (Large / Medium / Small dinâmicos)
   - Hero (Left-aligned & Center-aligned)
   - Uncontained & Full-screen
   - Mouse Drag Physics + Scroll-Snap + Teclado (←, →, Home, End)
   - Pill Dots, Contador Tabular, Barra de Progresso, Thumbnails & Autoplay WCAG
   ========================================================================== */

(function (global) {
  'use strict';

  const prefersReducedMotion = () =>
    window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function pad2(n) {
    return String(n).padStart(2, '0');
  }

  function createCarousel(root) {
    const track = root.querySelector('.ds-carousel__track');
    const slides = Array.from(root.querySelectorAll('.ds-carousel__slide'));
    if (!track || !slides.length) return null;

    const prevBtn = root.querySelector('[data-carousel-prev]');
    const nextBtn = root.querySelector('[data-carousel-next]');
    const dotsWrap = root.querySelector('.ds-carousel__dots');
    const counterEl = root.querySelector('.ds-carousel__counter');
    const progressBar = root.querySelector('.ds-carousel__progress-bar');
    const thumbs = Array.from(root.querySelectorAll('.ds-carousel__thumb'));
    const autoplayBtn = root.querySelector('[data-carousel-autoplay]');

    const isMultiBrowse = root.classList.contains('ds-carousel--multi-browse');
    const isHeroLeft = root.classList.contains('ds-carousel--hero-left');
    const isHeroCenter = root.classList.contains('ds-carousel--hero-center');
    const isVertical = root.classList.contains('ds-carousel--vertical');
    const isLoop = root.dataset.loop === 'true';
    const autoplayMs = Number(root.dataset.autoplay || 0);

    let activeIndex = 0;
    let isPlaying = autoplayMs > 0 && !prefersReducedMotion();
    let isPausedByInteraction = false;
    let autoplayTimer = null;
    let suppressClick = false;
    let lockIndexUntilScrollEnd = false;
    let scrollEndTimer = null;

    // Gera Pill Dots automaticamente se o container existir e estiver vazio
    let dots = [];
    if (dotsWrap) {
      if (!dotsWrap.children.length) {
        dotsWrap.innerHTML = slides
          .map(
            (_, idx) =>
              `<button type="button" class="ds-carousel__dot ${
                idx === 0 ? 'is-active' : ''
              }" data-dot-index="${idx}" aria-label="Ir para o slide ${idx + 1}"></button>`
          )
          .join('');
      }
      dots = Array.from(dotsWrap.querySelectorAll('.ds-carousel__dot'));
    }

    function applyDynamicLayoutClasses(idx) {
      if (isMultiBrowse) {
        slides.forEach((s, i) => {
          s.classList.remove('is-large', 'is-medium', 'is-small');
          if (i === idx) s.classList.add('is-large');
          else if (i === idx + 1 || (idx === slides.length - 1 && i === idx - 1)) {
            s.classList.add('is-medium');
          } else {
            s.classList.add('is-small');
          }
        });
      } else if (isHeroLeft || isHeroCenter) {
        slides.forEach((s, i) => {
          s.classList.toggle('is-active', i === idx);
        });
      }
    }

    function syncUI(idx) {
      activeIndex = Math.max(0, Math.min(slides.length - 1, idx));
      applyDynamicLayoutClasses(activeIndex);

      dots.forEach((d, i) => {
        const active = i === activeIndex;
        d.classList.toggle('is-active', active);
        d.setAttribute('aria-current', active ? 'true' : 'false');
      });

      thumbs.forEach((t, i) => {
        const active = i === activeIndex;
        t.classList.toggle('is-active', active);
        t.setAttribute('aria-current', active ? 'true' : 'false');
      });

      if (counterEl) {
        counterEl.textContent = `${pad2(activeIndex + 1)} / ${pad2(slides.length)}`;
      }

      if (prevBtn) prevBtn.disabled = !isLoop && activeIndex === 0;
      if (nextBtn) nextBtn.disabled = !isLoop && activeIndex === slides.length - 1;

      updateScrollProgress();
    }

    function updateScrollProgress() {
      if (!progressBar) return;
      const maxScroll = isVertical
        ? track.scrollHeight - track.clientHeight
        : track.scrollWidth - track.clientWidth;
      const currentScroll = isVertical ? track.scrollTop : track.scrollLeft;
      const pct =
        maxScroll > 2
          ? (currentScroll / maxScroll) * 100
          : ((activeIndex + 1) / slides.length) * 100;
      progressBar.style.setProperty('--_scroll-pct', `${Math.max(8, Math.min(100, pct)).toFixed(1)}%`);
    }

    function detectClosestIndex() {
      const trackRect = track.getBoundingClientRect();
      if (isVertical) {
        if (track.scrollTop + track.clientHeight >= track.scrollHeight - 6) {
          return slides.length - 1;
        }
        const targetAnchor = trackRect.top + 20;
        let bestIdx = 0;
        let bestDist = Infinity;
        slides.forEach((slide, i) => {
          const dist = Math.abs(slide.getBoundingClientRect().top - targetAnchor);
          if (dist < bestDist) {
            bestDist = dist;
            bestIdx = i;
          }
        });
        return bestIdx;
      }

      const targetAnchor = isHeroCenter
        ? trackRect.left + trackRect.width / 2
        : trackRect.left + 20;

      // Se chegou bem no final da rolagem, foca o último slide
      if (track.scrollLeft + track.clientWidth >= track.scrollWidth - 6) {
        return slides.length - 1;
      }

      let bestIdx = 0;
      let bestDist = Infinity;

      slides.forEach((slide, i) => {
        const rect = slide.getBoundingClientRect();
        const anchor = isHeroCenter ? rect.left + rect.width / 2 : rect.left;
        const dist = Math.abs(anchor - targetAnchor);
        if (dist < bestDist) {
          bestDist = dist;
          bestIdx = i;
        }
      });

      return bestIdx;
    }

    function goTo(index, emit = true) {
      let targetIdx = index;
      if (isLoop) {
        targetIdx = (index + slides.length) % slides.length;
      } else {
        targetIdx = Math.max(0, Math.min(slides.length - 1, index));
      }

      lockIndexUntilScrollEnd = true;
      syncUI(targetIdx);

      const alignToSlide = () => {
        const slide = slides[targetIdx];
        if (!slide) return;
        if (isVertical) {
          const targetTop = Math.max(0, slide.offsetTop - 2);
          track.scrollTo({
            top: targetTop,
            behavior: prefersReducedMotion() ? 'auto' : 'smooth',
          });
          return;
        }
        let targetLeft = slide.offsetLeft - 2;
        if (isHeroCenter) {
          targetLeft = slide.offsetLeft - (track.clientWidth - slide.offsetWidth) / 2;
        }
        track.scrollTo({
          left: Math.max(0, targetLeft),
          behavior: prefersReducedMotion() ? 'auto' : 'smooth',
        });
      };

      // Aguarda um frame caso a largura tenha acabado de expandir (Hero / Multi-browse)
      requestAnimationFrame(() => {
        alignToSlide();
        clearTimeout(scrollEndTimer);

        if (isMultiBrowse || isHeroLeft || isHeroCenter) {
          setTimeout(alignToSlide, 290);
        }

        scrollEndTimer = setTimeout(() => {
          lockIndexUntilScrollEnd = false;
          updateScrollProgress();
        }, 460);
      });

      if (emit) {
        root.dispatchEvent(
          new CustomEvent('ds:carousel-change', {
            bubbles: true,
            detail: {
              index: targetIdx,
              total: slides.length,
              title: slides[targetIdx]?.querySelector('.ds-carousel__title')?.textContent.trim() || '',
            },
          })
        );
      }
    }

    // Eventos de Navegação
    prevBtn?.addEventListener('click', () => goTo(activeIndex - 1));
    nextBtn?.addEventListener('click', () => goTo(activeIndex + 1));

    dotsWrap?.addEventListener('click', (e) => {
      const dot = e.target.closest('[data-dot-index]');
      if (dot) goTo(Number(dot.dataset.dotIndex));
    });

    thumbs.forEach((thumb, idx) => {
      thumb.addEventListener('click', () => goTo(idx));
    });

    // Clique direto em slide lateral no Multi-browse ou Hero expande o item
    slides.forEach((slide, idx) => {
      slide.addEventListener('click', () => {
        if (suppressClick) return;
        if ((isMultiBrowse || isHeroLeft || isHeroCenter) && idx !== activeIndex) {
          goTo(idx);
        }
      });
    });

    // Teclado
    track.addEventListener('keydown', (e) => {
      if ((isVertical && e.key === 'ArrowDown') || (!isVertical && e.key === 'ArrowRight')) {
        e.preventDefault();
        goTo(activeIndex + 1);
      } else if ((isVertical && e.key === 'ArrowUp') || (!isVertical && e.key === 'ArrowLeft')) {
        e.preventDefault();
        goTo(activeIndex - 1);
      } else if (e.key === 'Home') {
        e.preventDefault();
        goTo(0);
      } else if (e.key === 'End') {
        e.preventDefault();
        goTo(slides.length - 1);
      }
    });

    // Sincronização durante scroll manual / touch
    track.addEventListener('scroll', () => {
      updateScrollProgress();
      if (lockIndexUntilScrollEnd) return;

      const detected = detectClosestIndex();
      if (detected !== activeIndex) {
        syncUI(detected);
        root.dispatchEvent(
          new CustomEvent('ds:carousel-change', {
            bubbles: true,
            detail: {
              index: detected,
              total: slides.length,
              title: slides[detected]?.querySelector('.ds-carousel__title')?.textContent.trim() || '',
            },
          })
        );
      }
    });

    // Mouse Click & Drag Physics
    let isPointerDown = false;
    let isDragging = false;
    let dragStartPos = 0;
    let dragStartScroll = 0;

    track.addEventListener('pointerdown', (e) => {
      if (e.button !== 0 || e.pointerType === 'touch') return;
      isPointerDown = true;
      isDragging = false;
      dragStartPos = isVertical ? e.clientY : e.clientX;
      dragStartScroll = isVertical ? track.scrollTop : track.scrollLeft;
    });

    window.addEventListener('pointermove', (e) => {
      if (!isPointerDown) return;
      const delta = (isVertical ? e.clientY : e.clientX) - dragStartPos;
      if (!isDragging && Math.abs(delta) > 6) {
        isDragging = true;
        suppressClick = true;
        track.classList.add('is-dragging');
      }
      if (isDragging) {
        if (isVertical) track.scrollTop = dragStartScroll - delta;
        else track.scrollLeft = dragStartScroll - delta;
      }
    });

    const endMouseDrag = () => {
      if (!isPointerDown) return;
      isPointerDown = false;
      if (isDragging) {
        isDragging = false;
        track.classList.remove('is-dragging');
        const closest = detectClosestIndex();
        goTo(closest, true);
        setTimeout(() => {
          suppressClick = false;
        }, 60);
      }
    };

    window.addEventListener('pointerup', endMouseDrag);
    window.addEventListener('pointercancel', endMouseDrag);

    // Autoplay WCAG (Pausa em hover/focus + botão explícito Play/Pause)
    function updateAutoplayButton() {
      if (!autoplayBtn) return;
      autoplayBtn.setAttribute('aria-pressed', String(isPlaying));
      const labelEl = autoplayBtn.querySelector('[data-autoplay-label]');
      if (labelEl) labelEl.textContent = isPlaying ? 'Pausar' : 'Reproduzir';
    }

    function startAutoplayTimer() {
      clearInterval(autoplayTimer);
      if (!autoplayMs || !isPlaying || isPausedByInteraction || prefersReducedMotion()) return;
      autoplayTimer = setInterval(() => {
        goTo(activeIndex + 1);
      }, autoplayMs);
    }

    if (autoplayMs > 0) {
      updateAutoplayButton();
      startAutoplayTimer();

      root.addEventListener('mouseenter', () => {
        isPausedByInteraction = true;
        clearInterval(autoplayTimer);
      });
      root.addEventListener('mouseleave', () => {
        isPausedByInteraction = false;
        startAutoplayTimer();
      });
      root.addEventListener('focusin', () => {
        isPausedByInteraction = true;
        clearInterval(autoplayTimer);
      });
      root.addEventListener('focusout', () => {
        isPausedByInteraction = false;
        startAutoplayTimer();
      });

      autoplayBtn?.addEventListener('click', () => {
        isPlaying = !isPlaying;
        updateAutoplayButton();
        if (isPlaying) startAutoplayTimer();
        else clearInterval(autoplayTimer);
      });
    }

    syncUI(0);

    const api = {
      goTo,
      next: () => goTo(activeIndex + 1),
      prev: () => goTo(activeIndex - 1),
      getIndex: () => activeIndex,
    };
    root._dsCarouselApi = api;
    return api;
  }

  document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('.ds-carousel').forEach((el) => {
      createCarousel(el);
    });
  });

  global.DSCarousel = {
    create: createCarousel,
  };
})(window);
