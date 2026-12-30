/* ==========================================================================
   COMPONENT JS: LOADING & PROGRESS
   JavaScript 100% nativo (zero dependências).
   Inclui:
   - Gerador SVG de ondas Linear & Circular (MD3 Expressive Wavy)
   - Interpolador polar 60fps para o Shape-Morphing Loader (MD3 Expressive)
   - Atualização reativa de Progress Bars & Circular Progress (com gap MD3)
   - Padrão Anti-Flicker Delay para Scoped Loading Overlays
   ========================================================================== */

(function (global) {
  'use strict';

  const prefersReducedMotion = () =>
    window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ------------------------------------------------------------------------
     1. LINEAR & BUFFER PROGRESS
     ------------------------------------------------------------------------ */
  function setLinearValue(el, value, options = {}) {
    if (!el) return;
    const clamped = Math.max(0, Math.min(100, Math.round(value)));
    el.style.setProperty('--_value', String(clamped));
    el.setAttribute('data-value', String(clamped));

    const track = el.querySelector('[role="progressbar"]');
    if (track) {
      track.setAttribute('aria-valuenow', String(clamped));
    }

    let bufferVal = null;
    if (options.buffer !== undefined) {
      bufferVal = Math.max(clamped, Math.min(100, Math.round(options.buffer)));
      el.style.setProperty('--_buffer', String(bufferVal));
    }

    el.classList.toggle('is-success', clamped === 100 && !options.error);
    el.classList.toggle('is-error', Boolean(options.error));

    const statusEl = el.querySelector('.ds-progress-linear__status');
    if (statusEl) {
      if (options.statusText !== undefined) {
        statusEl.textContent = options.statusText;
      } else if (options.error) {
        statusEl.textContent = 'Erro';
      } else if (clamped === 100) {
        statusEl.textContent = 'Concluído (100%)';
      } else if (bufferVal !== null) {
        statusEl.textContent = `${clamped}% (Buffer ${bufferVal}%)`;
      } else {
        statusEl.textContent = `${clamped}%`;
      }
    }
  }

  /* ------------------------------------------------------------------------
     2. CIRCULAR PROGRESS (Determinate com Gap MD3 & Center Label)
     ------------------------------------------------------------------------ */
  function setCircularValue(el, value, options = {}) {
    if (!el) return;
    const clamped = Math.max(0, Math.min(100, Math.round(value)));
    el.setAttribute('aria-valuenow', String(clamped));

    const fill = el.querySelector('.ds-progress-circular__fill');
    const track = el.querySelector('.ds-progress-circular__track');
    const label = el.querySelector('.ds-progress-circular__label');

    if (fill) {
      fill.style.strokeDasharray = `${clamped} 100`;
      fill.style.strokeDashoffset = '0';
    }

    if (track) {
      const gap = 6; // compensa stroke-linecap round para manter o gap MD3
      if (clamped === 0) {
        track.style.strokeDasharray = '100 0';
        track.style.strokeDashoffset = '0';
      } else if (clamped >= 100 - gap * 2) {
        track.style.strokeDasharray = '0 100';
      } else {
        const rest = Math.max(0, 100 - clamped - gap * 2);
        track.style.strokeDasharray = `${rest} 100`;
        track.style.strokeDashoffset = String(-(clamped + gap));
      }
    }

    if (label) {
      if (options.error) {
        label.textContent = '!';
      } else if (clamped === 100) {
        label.innerHTML =
          '<svg class="ds-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 6 9 17l-5-5"/></svg>';
      } else {
        label.textContent = `${clamped}%`;
      }
    }
  }

  /* ------------------------------------------------------------------------
     3. GERADORES DE ONDAS (MD3 EXPRESSIVE WAVY)
     ------------------------------------------------------------------------ */
  function buildLinearWavePath(widthPx = 1200, period = 24, amp = 4) {
    const midY = 6;
    const half = period / 2;
    let d = `M 0 ${midY}`;
    for (let x = 0; x < widthPx; x += period) {
      d += ` Q ${x + half / 2} ${midY - amp}, ${x + half} ${midY}`;
      d += ` T ${x + period} ${midY}`;
    }
    return d;
  }

  function buildCircularWavePath(cx = 24, cy = 24, baseR = 18.5, waves = 10, amp = 1.6) {
    const steps = 120;
    let d = '';
    for (let i = 0; i <= steps; i++) {
      const theta = (i / steps) * Math.PI * 2;
      const r = baseR + amp * Math.sin(waves * theta);
      const x = cx + r * Math.cos(theta);
      const y = cy + r * Math.sin(theta);
      d += (i === 0 ? 'M ' : ' L ') + `${x.toFixed(2)} ${y.toFixed(2)}`;
    }
    return d + ' Z';
  }

  function initWavyIndicators() {
    const linearPath = buildLinearWavePath(1200, 24, 3.8);
    document.querySelectorAll('.ds-progress-wavy__svg').forEach((svg) => {
      svg.setAttribute('viewBox', '0 0 1200 12');
      svg.setAttribute('preserveAspectRatio', 'none');
      svg.innerHTML = `<path d="${linearPath}" fill="none" stroke="currentColor" stroke-width="3.2" stroke-linecap="round" />`;
    });

    const circularWave = buildCircularWavePath(24, 24, 18.5, 10, 1.5);
    document.querySelectorAll('[data-ds-circular-wavy]').forEach((el) => {
      const svg = el.querySelector('.ds-progress-circular__svg');
      if (!svg) return;
      svg.innerHTML = `
        <circle class="ds-progress-circular__track" cx="24" cy="24" r="18.5" stroke-width="3" opacity="0.45" />
        <path
          class="ds-progress-circular__fill"
          d="${circularWave}"
          pathLength="100"
          stroke-dasharray="68 32"
          stroke-width="3.2"
          stroke-linecap="round"
        />
      `;
    });
  }

  /* ------------------------------------------------------------------------
     4. MD3 EXPRESSIVE LOADING INDICATOR (Shape-Morphing Polar Interpolator)
     ------------------------------------------------------------------------ */
  const MORPH_POINTS = 48;
  const MORPH_SHAPES = [
    // 0: Squircle / Rounded Square
    (t) => 16.2 + 2.4 * Math.cos(4 * t),
    // 1: Trevo 4 pétalas
    (t) => 14.6 + 4.4 * Math.cos(4 * t + Math.PI / 4),
    // 2: Triângulo orgânico (Plectrum)
    (t) => 15.2 + 3.8 * Math.cos(3 * t),
    // 3: Estrela suave 6 pontas
    (t) => 15.0 + 3.6 * Math.cos(6 * t),
    // 4: Círculo perfeito
    () => 16.5,
  ];

  function sampleShape(fn) {
    const pts = [];
    for (let i = 0; i < MORPH_POINTS; i++) {
      const theta = (i / MORPH_POINTS) * Math.PI * 2;
      const r = fn(theta);
      pts.push({
        x: 24 + r * Math.cos(theta),
        y: 24 + r * Math.sin(theta),
      });
    }
    return pts;
  }

  const SAMPLED_SHAPES = MORPH_SHAPES.map(sampleShape);

  function pointsToSmoothPath(pts) {
    const n = pts.length;
    let d = '';
    for (let i = 0; i < n; i++) {
      const p0 = pts[i];
      const p1 = pts[(i + 1) % n];
      const midX = (p0.x + p1.x) / 2;
      const midY = (p0.y + p1.y) / 2;
      if (i === 0) {
        const prev = pts[n - 1];
        d += `M ${((prev.x + p0.x) / 2).toFixed(2)} ${((prev.y + p0.y) / 2).toFixed(2)}`;
      }
      d += ` Q ${p0.x.toFixed(2)} ${p0.y.toFixed(2)}, ${midX.toFixed(2)} ${midY.toFixed(2)}`;
    }
    return d + ' Z';
  }

  function easeInOutCubic(t) {
    return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
  }

  let morphLoopRunning = false;

  function initMorphLoaders() {
    const initialPaths = document.querySelectorAll('.ds-morph-loader__shape');
    const initialD = pointsToSmoothPath(SAMPLED_SHAPES[1]);
    initialPaths.forEach((p) => {
      if (!p.getAttribute('d')) p.setAttribute('d', initialD);
    });

    if (prefersReducedMotion() || morphLoopRunning) return;
    if (!initialPaths.length) return;

    morphLoopRunning = true;
    const STAGE_MS = 780;
    let startTime = null;

    function tick(now) {
      const livePaths = document.querySelectorAll('.ds-morph-loader__shape');
      if (!livePaths.length) {
        morphLoopRunning = false;
        return;
      }

      if (!startTime) startTime = now;
      const elapsed = now - startTime;
      const totalShapes = SAMPLED_SHAPES.length;
      const rawStage = elapsed / STAGE_MS;
      const stageIdx = Math.floor(rawStage) % totalShapes;
      const nextIdx = (stageIdx + 1) % totalShapes;
      const progress = easeInOutCubic(rawStage - Math.floor(rawStage));

      const fromPts = SAMPLED_SHAPES[stageIdx];
      const toPts = SAMPLED_SHAPES[nextIdx];
      const blended = new Array(MORPH_POINTS);

      for (let i = 0; i < MORPH_POINTS; i++) {
        blended[i] = {
          x: fromPts[i].x + (toPts[i].x - fromPts[i].x) * progress,
          y: fromPts[i].y + (toPts[i].y - fromPts[i].y) * progress,
        };
      }

      const d = pointsToSmoothPath(blended);
      for (let j = 0; j < livePaths.length; j++) {
        livePaths[j].setAttribute('d', d);
      }

      requestAnimationFrame(tick);
    }

    requestAnimationFrame(tick);
  }

  /* ------------------------------------------------------------------------
     5. ANTI-FLICKER DELAY FOR SCOPED OVERLAYS (SuperSet)
     ------------------------------------------------------------------------ */
  async function runWithDelay(scopeEl, asyncTask, options = {}) {
    const delayMs = options.delayMs ?? 250;
    const minVisibleMs = options.minVisibleMs ?? 450;

    let shownAt = null;
    const timer = setTimeout(() => {
      shownAt = performance.now();
      scopeEl.setAttribute('aria-busy', 'true');
    }, delayMs);

    try {
      const result = await asyncTask();
      clearTimeout(timer);

      if (shownAt !== null) {
        const elapsedVisible = performance.now() - shownAt;
        if (elapsedVisible < minVisibleMs) {
          await new Promise((r) => setTimeout(r, minVisibleMs - elapsedVisible));
        }
        scopeEl.setAttribute('aria-busy', 'false');
      }
      return { result, showedLoader: shownAt !== null };
    } catch (err) {
      clearTimeout(timer);
      scopeEl.setAttribute('aria-busy', 'false');
      throw err;
    }
  }

  /* ------------------------------------------------------------------------
     6. INICIALIZAÇÃO AUTOMÁTICA
     ------------------------------------------------------------------------ */
  document.addEventListener('DOMContentLoaded', () => {
    initWavyIndicators();
    initMorphLoaders();

    // Hidrata valores iniciais de todos os indicadores declarativos
    document.querySelectorAll('.ds-progress-linear[data-value]').forEach((el) => {
      const val = Number(el.getAttribute('data-value') || 0);
      const buf = el.getAttribute('data-buffer');
      setLinearValue(el, val, buf !== null ? { buffer: Number(buf) } : {});
    });

    document.querySelectorAll('.ds-progress-circular[aria-valuenow]').forEach((el) => {
      if (el.classList.contains('ds-progress-circular--indeterminate')) return;
      if (el.hasAttribute('data-ds-circular-wavy')) return;
      const val = Number(el.getAttribute('aria-valuenow') || 0);
      setCircularValue(el, val);
    });
  });

  function refresh(root = document) {
    initWavyIndicators();
    initMorphLoaders();
    root.querySelectorAll('.ds-progress-linear[data-value]').forEach((el) => {
      const val = Number(el.getAttribute('data-value') || 0);
      const buf = el.getAttribute('data-buffer');
      setLinearValue(el, val, buf !== null ? { buffer: Number(buf) } : {});
    });
    root.querySelectorAll('.ds-progress-circular[aria-valuenow]').forEach((el) => {
      if (el.classList.contains('ds-progress-circular--indeterminate')) return;
      if (el.hasAttribute('data-ds-circular-wavy')) return;
      const val = Number(el.getAttribute('aria-valuenow') || 0);
      setCircularValue(el, val);
    });
  }

  global.DSProgress = {
    setLinearValue,
    setCircularValue,
    runWithDelay,
    initWavyIndicators,
    initMorphLoaders,
    refresh,
  };
})(window);
