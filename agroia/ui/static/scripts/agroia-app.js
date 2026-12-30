/* ==========================================================================
   AGROIA ANGOLA — WORKSPACE MD3 EXPRESSIVE (ADAPTADO DO JOBSEEKER-APP)
   100% construído sobre os primitivos do Design System:
   - .ds-nav-aside / .ds-nav-item / .ds-nav-bar
   - .ds-fab / .ds-connected-group / .ds-btn / .ds-icon-btn
   - .ds-search / .ds-card / .ds-list / .ds-menu / .ds-chip
   - .ds-progress-wavy / .ds-morph-loader / .ds-skeleton-card
   - .ds-chat-group / .ds-chat-bubble / .ds-chat-composer
   ========================================================================== */

(function (global) {
  'use strict';

  const ICONS = {
    menu: '<svg class="ds-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>',
    spark: '<svg class="ds-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3l2.2 6.2L20 12l-5.8 2.8L12 21l-2.2-6.2L4 12l5.8-2.8L12 3z"/></svg>',
    leafMark: '<svg viewBox="0 0 32 32" width="28" height="28" fill="none" aria-hidden="true"><path d="M16 4C9.2 8.8 7 15.2 16 27.5 25 15.2 22.8 8.8 16 4Z" fill="currentColor" opacity="0.18" stroke="currentColor" stroke-width="2.1" stroke-linejoin="round"/><path d="M16 9v15M16 14l-4-2.5M16 14l4-2.5M16 19l-3.5-2M16 19l3.5-2" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/></svg>',
    navChat: '<svg class="ds-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M21 11.5a8.5 8.5 0 0 1-8.5 8.5 8.6 8.6 0 0 1-3.8-.9L3 21l1.9-5.7A8.5 8.5 0 1 1 21 11.5Z"/><path d="M8.5 11.5h.01M12 11.5h.01M15.5 11.5h.01"/></svg>',
    navCalc: '<svg class="ds-icon" viewBox="0 0 24 24" aria-hidden="true"><rect x="4" y="3" width="16" height="18" rx="2.5"/><path d="M8 7h8M8 12h2M14 12h2M8 16h2M14 16h2"/></svg>',
    navMap: '<svg class="ds-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21s-6.5-5.6-6.5-11a6.5 6.5 0 1 1 13 0c0 5.4-6.5 11-6.5 11Z"/><circle cx="12" cy="10" r="2.2"/></svg>',
    navBook: '<svg class="ds-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M2 5.5A2.5 2.5 0 0 1 4.5 3H11v17H4.5A2.5 2.5 0 0 0 2 22V5.5Z"/><path d="M22 5.5A2.5 2.5 0 0 0 19.5 3H13v17h6.5a2.5 2.5 0 0 1 2.5 2V5.5Z"/></svg>',
    search: '<svg class="ds-icon" viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7.5"/><path d="m20 20-4-4"/></svg>',
    list: '<svg class="ds-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 7h12M8 12h12M8 17h12M4 7h.01M4 12h.01M4 17h.01"/></svg>',
    grid: '<svg class="ds-icon" viewBox="0 0 24 24" aria-hidden="true"><rect x="4" y="4" width="6.5" height="6.5" rx="1.2"/><rect x="13.5" y="4" width="6.5" height="6.5" rx="1.2"/><rect x="13.5" y="13.5" width="6.5" height="6.5" rx="1.2"/><rect x="4" y="13.5" width="6.5" height="6.5" rx="1.2"/></svg>',
    moreVert: '<svg class="ds-icon" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="5.5" r="1.5" fill="currentColor" stroke="none"/><circle cx="12" cy="12" r="1.5" fill="currentColor" stroke="none"/><circle cx="12" cy="18.5" r="1.5" fill="currentColor" stroke="none"/></svg>',
    star: '<svg class="ds-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="m12 2.6 2.9 5.88 6.5.95-4.7 4.58 1.11 6.47L12 17.42l-5.81 3.06 1.11-6.47-4.7-4.58 6.5-.95L12 2.6Z"/></svg>',
    starFill: '<svg class="ds-icon ds-icon--fill" viewBox="0 0 24 24" aria-hidden="true"><path d="m12 2.6 2.9 5.88 6.5.95-4.7 4.58 1.11 6.47L12 17.42l-5.81 3.06 1.11-6.47-4.7-4.58 6.5-.95L12 2.6Z"/></svg>',
    close: '<svg class="ds-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M18 6 6 18M6 6l12 12"/></svg>',
    send: '<svg class="ds-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 19V5M5 12l7-7 7 7"/></svg>',
    back: '<svg class="ds-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M19 12H5M12 19l-7-7 7-7"/></svg>',
    trash: '<svg class="ds-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M3 6h18M8 6V4h8v2M6 6l1 14h10l1-14"/></svg>',
    sprout: '<svg class="ds-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21V9M12 9C12 5 8.5 3 4.5 3.5 4.5 7.5 7.5 10.5 12 9ZM12 12c0-4 3.5-6 7.5-5.5 0 4-3 7-7.5 5.5Z"/></svg>',
    drop: '<svg class="ds-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3s6 6.8 6 11a6 6 0 1 1-12 0c0-4.2 6-11 6-11Z"/></svg>',
    coins: '<svg class="ds-icon" viewBox="0 0 24 24" aria-hidden="true"><ellipse cx="12" cy="7" rx="7" ry="3"/><path d="M5 7v5c0 1.66 3.13 3 7 3s7-1.34 7-3V7M5 12v5c0 1.66 3.13 3 7 3s7-1.34 7-3v-5"/></svg>',
    scale: '<svg class="ds-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3v18M4 7h16M7 7l-3 7h6l-3-7ZM17 7l-3 7h6l-3-7Z"/></svg>',
  };

  const CALC_CATEGORIES = [
    { id: 'plantio', title: 'Plantio & Sementeira', sub: 'Densidade · Sementes · Germinação', art: 'plantio', icon: 'sprout' },
    { id: 'fertilidade', title: 'Fertilidade & Solos', sub: 'Nutrientes · Adubo · Calagem', art: 'fertilidade', icon: 'spark' },
    { id: 'irrigacao', title: 'Irrigação & Água', sub: 'ETc · Rega · Balanço Hídrico', art: 'irrigacao', icon: 'drop' },
    { id: 'economia', title: 'Economia & Colheita', sub: 'Produtividade · Margem · Perdas', art: 'economia', icon: 'coins' },
    { id: 'unidades', title: 'Conversão de Unidades', sub: 'Área · Massa · Volume · ha', art: 'unidades', icon: 'scale' },
  ];

  const REGIOES = [
    { id: 'Todas', title: 'Todas as Regiões', sub: '21 Províncias · Lei 14/24', art: 'norte' },
    { id: 'Norte', title: 'Região Norte', sub: 'Cabinda · Uíge · Malanje', art: 'norte' },
    { id: 'Centro', title: 'Região Centro', sub: 'Huambo · Bié · Luanda · Benguela', art: 'centro' },
    { id: 'Sul', title: 'Região Sul', sub: 'Huíla · Namibe · Cunene', art: 'sul' },
    { id: 'Leste', title: 'Região Leste', sub: 'Moxico · Lundas · Cuando', art: 'leste' },
  ];

  function esc(str) {
    return String(str ?? '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function renderMarkdownSimple(text) {
    const safe = esc(text || '');
    const lines = safe.split('\n');
    let html = '';
    let inList = false;

    lines.forEach((rawLine) => {
      const line = rawLine.trim();
      if (!line) {
        if (inList) {
          html += '</ul>';
          inList = false;
        }
        return;
      }
      const formatted = line
        .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
        .replace(/`([^`]+)`/g, '<code>$1</code>')
        .replace(/\*(.+?)\*/g, '<em>$1</em>');

      if (/^#{1,4}\s+/.test(line)) {
        if (inList) {
          html += '</ul>';
          inList = false;
        }
        html += `<p><strong>${formatted.replace(/^#{1,4}\s+/, '')}</strong></p>`;
      } else if (/^[-•]\s+/.test(line)) {
        if (!inList) {
          html += '<ul>';
          inList = true;
        }
        html += `<li>${formatted.replace(/^[-•]\s+/, '')}</li>`;
      } else {
        if (inList) {
          html += '</ul>';
          inList = false;
        }
        html += `<p>${formatted}</p>`;
      }
    });
    if (inList) html += '</ul>';
    return html || `<p>${safe}</p>`;
  }

  function buildPastelMapSvg(pinLabel) {
    return `
      <svg viewBox="0 0 320 140" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
        <rect width="320" height="140" fill="#dff0e3" />
        <path d="M0 24 Q72 42 128 18 T256 36 T320 22 L320 0 L0 0 Z" fill="#cde7d4" />
        <path d="M-10 112 Q85 88 158 108 T330 86 L330 145 L-10 145 Z" fill="#c7e4cf" />
        <path d="M210 -5 Q196 42 222 76 T208 145" fill="none" stroke="#a6d4e8" stroke-width="14" stroke-linecap="round" />
        <path d="M44 145 Q96 92 146 72 T265 24" fill="none" stroke="#ffffff" stroke-width="2.4" opacity="0.82" />
        <path d="M18 38 Q110 56 184 50 T305 74" fill="none" stroke="#ffffff" stroke-width="1.8" opacity="0.7" />
        <circle cx="152" cy="64" r="14" fill="#23533b" opacity="0.2" />
        <circle cx="152" cy="64" r="5.5" fill="#23533b" stroke="#ffffff" stroke-width="2" />
        <circle cx="218" cy="48" r="3.8" fill="#23533b" opacity="0.75" />
        <circle cx="236" cy="96" r="3.8" fill="#23533b" opacity="0.75" />
      </svg>
      <span class="ds-jb-map-badge">${esc(pinLabel)}</span>
    `;
  }

  function mount(rootEl, options = {}) {
    if (!rootEl || rootEl._agroMounted) return;
    rootEl._agroMounted = true;

    const state = {
      tab: 'calc', // 'calc' | 'chat' | 'territory' | 'library'
      scopeFilter: 'all', // 'all' | 'starred'
      viewMode: 'grid', // 'grid' | 'list'
      query: '',
      showSkeletons: false,
      loading: true,
      status: {
        provedor: 'A ligar...',
        llm_configurado: false,
        fases: [],
        perfis: ['agricultor', 'técnico', 'gestor'],
        culturas: [],
        sessao_id: null,
      },
      calculadoras: [],
      provincias: [],
      documentos: [],
      selectedCalcCategory: 'plantio',
      selectedCalcName: 'densidade_plantacao',
      calcValues: {}, // { calcName: { campoNome: valor } }
      calcResults: {}, // { calcName: { ok, resultado, erro } }
      selectedRegion: 'Todas',
      selectedProvinceName: 'Huambo',
      selectedDocId: null,
      starred: {
        calc: new Set(['densidade_plantacao', 'quantidade_adubo', 'irrigacao']),
        territory: new Set(['Huambo', 'Luanda', 'Uíge']),
        library: new Set(),
      },
      chatContext: {
        provincia: 'Nenhuma',
        cultura: 'Nenhuma',
        fase: 'Não indicada',
        perfil: 'agricultor',
      },
      chatTyping: false,
      chatMessages: [
        {
          dir: 'in',
          text:
            'Olá! Sou a **AgroIA Angola**, assistente técnica para a agricultura angolana.\n\n' +
            'Configura a **província**, **cultura**, **fase fenológica** e **perfil** no painel ao lado e faz a tua pergunta — ou explora as **14 Ferramentas de Cálculo**, as **21 Províncias** e a **Biblioteca**.',
          confianca: 'confirmado',
          fontes: [],
          avisos: [],
        },
      ],
    };

    let searchDebounce = null;
    let scrimTimer = null;

    rootEl.classList.add('ds-jb-shell');
    rootEl.innerHTML = `
      <!-- 1. NAVIGATION RAIL (.ds-nav-aside) -->
      <aside class="ds-nav-aside" data-agro-aside aria-label="Navegação AgroIA">
        <div class="ds-nav-aside__top">
          <button type="button" class="ds-icon-btn ds-icon-btn--standard ds-icon-btn--sm" data-agro-toggle-rail aria-label="Expandir menu lateral">
            ${ICONS.menu}
          </button>
          <span class="ds-nav-aside__brand">AgroIA</span>
        </div>

        <div class="ds-nav-aside__fab-wrap">
          <button type="button" class="ds-fab ds-fab--md ds-fab--primary" data-agro-fab title="Abrir Assistente Gemini">
            ${ICONS.spark}
            <span class="ds-nav-aside__fab-label">Perguntar IA</span>
          </button>
        </div>

        <div class="ds-nav-aside__list" role="navigation" aria-label="Destinos principais">
          <button type="button" class="ds-nav-item" data-agro-nav="calc" aria-current="page" data-tooltip="Ferramentas de Cálculo">
            <span class="ds-nav-item__icon-box">
              ${ICONS.navCalc}
              <span class="ds-badge ds-badge--count ds-badge--floating" data-agro-calc-count>14</span>
            </span>
            <span class="ds-nav-item__label">Cálculos</span>
          </button>

          <button type="button" class="ds-nav-item" data-agro-nav="chat" data-tooltip="Assistente Gemini">
            <span class="ds-nav-item__icon-box">${ICONS.navChat}</span>
            <span class="ds-nav-item__label">Assistente</span>
          </button>

          <button type="button" class="ds-nav-item" data-agro-nav="territory" data-tooltip="21 Províncias de Angola">
            <span class="ds-nav-item__icon-box">${ICONS.navMap}</span>
            <span class="ds-nav-item__label">Território</span>
          </button>

          <button type="button" class="ds-nav-item" data-agro-nav="library" data-tooltip="Biblioteca Agrícola BM25">
            <span class="ds-nav-item__icon-box">${ICONS.navBook}</span>
            <span class="ds-nav-item__label">Biblioteca</span>
          </button>
        </div>

        ${options.extraRailFooterHtml || ''}
      </aside>

      <!-- 2. FOLHA BRANCA CENTRAL (.ds-jb-canvas) -->
      <div class="ds-jb-canvas">
        <div class="ds-jb-top-wave" data-agro-wave aria-hidden="true">
          <div class="ds-progress-wavy ds-progress-wavy--indeterminate">
            <div class="ds-progress-wavy__track-full"></div>
            <div class="ds-progress-wavy__runner"><svg class="ds-progress-wavy__svg"></svg></div>
          </div>
        </div>

        <div class="ds-jb-morph-scrim" data-agro-scrim role="status" aria-live="polite">
          <div class="ds-morph-loader ds-morph-loader--lg ds-morph-loader--contained-strong">
            <svg class="ds-morph-loader__svg" viewBox="0 0 48 48" aria-hidden="true">
              <path class="ds-morph-loader__shape" />
            </svg>
          </div>
          <strong style="font-size:13px;" data-agro-scrim-label>A processar...</strong>
        </div>

        <header class="ds-jb-toolbar">
          <span class="ds-jb-brand-glyph" title="AgroIA Angola — IA para Agricultura Angolana">${ICONS.leafMark}</span>

          <div class="ds-connected-group ds-connected-group--sm ds-jb-filter-toggle" data-agro-scope-group role="radiogroup" aria-label="Filtro de itens" data-selection="single">
            <button type="button" class="ds-connected-btn" role="radio" aria-checked="true" tabindex="0" data-value="all">Todas</button>
            <button type="button" class="ds-connected-btn" role="radio" aria-checked="false" tabindex="-1" data-value="starred">Salvas</button>
          </div>

          <div class="ds-search" data-agro-search-wrap>
            <div class="ds-search__bar">
              <input type="text" class="ds-search__input" data-agro-search-input placeholder="Pesquisar calculadoras, províncias ou biblioteca" aria-label="Pesquisar na AgroIA" />
              <button type="button" class="ds-icon-btn ds-icon-btn--standard ds-icon-btn--xs ds-search__clear" data-agro-search-clear aria-label="Limpar">${ICONS.close}</button>
              <span style="color:var(--ds-ink-secondary);display:inline-flex;">${ICONS.search}</span>
            </div>
          </div>

          <div class="ds-connected-group ds-connected-group--sm ds-jb-view-toggle" data-agro-view-group role="radiogroup" aria-label="Modo de exibição" data-selection="single">
            <button type="button" class="ds-connected-btn" role="radio" aria-checked="false" tabindex="-1" data-value="list" aria-label="Exibir em lista">${ICONS.list}</button>
            <button type="button" class="ds-connected-btn" role="radio" aria-checked="true" tabindex="0" data-value="grid" aria-label="Exibir em grade">${ICONS.grid}</button>
          </div>

          <button type="button" class="agro-provider-pill" data-agro-provider-btn title="Estado do modelo de IA">
            <span class="agro-provider-dot" data-agro-provider-dot></span>
            <span data-agro-provider-label>Gemini</span>
          </button>
        </header>

        <div class="ds-jb-scroll" data-agro-center-body></div>
      </div>

      <!-- 3. PAINEL DIREITO FLUTUANTE — INSPETOR EXPRESSIVE (.ds-jb-inspector) -->
      <aside class="ds-jb-inspector agro-insp-wide" data-agro-inspector aria-label="Inspetor de detalhes"></aside>

      <!-- 4. BOTTOM NAVIGATION BAR MOBILE -->
      <nav class="ds-nav-bar ds-jb-mobile-bar" aria-label="Navegação mobile">
        <button type="button" class="ds-nav-bar__item" data-agro-nav="calc" aria-current="page">
          <span class="ds-nav-bar__pill">${ICONS.navCalc}</span>
          <span class="ds-nav-bar__label">Cálculos</span>
        </button>
        <button type="button" class="ds-nav-bar__item" data-agro-nav="chat">
          <span class="ds-nav-bar__pill">${ICONS.navChat}</span>
          <span class="ds-nav-bar__label">Assistente</span>
        </button>
        <button type="button" class="ds-nav-bar__item" data-agro-nav="territory">
          <span class="ds-nav-bar__pill">${ICONS.navMap}</span>
          <span class="ds-nav-bar__label">Território</span>
        </button>
        <button type="button" class="ds-nav-bar__item" data-agro-nav="library">
          <span class="ds-nav-bar__pill">${ICONS.navBook}</span>
          <span class="ds-nav-bar__label">Biblioteca</span>
        </button>
      </nav>
    `;

    const asideEl = rootEl.querySelector('[data-agro-aside]');
    const centerBody = rootEl.querySelector('[data-agro-center-body]');
    const inspectorEl = rootEl.querySelector('[data-agro-inspector]');
    const searchWrap = rootEl.querySelector('[data-agro-search-wrap]');
    const searchInput = rootEl.querySelector('[data-agro-search-input]');
    const searchClear = rootEl.querySelector('[data-agro-search-clear]');
    const waveEl = rootEl.querySelector('[data-agro-wave]');
    const scrimEl = rootEl.querySelector('[data-agro-scrim]');
    const scrimLabel = rootEl.querySelector('[data-agro-scrim-label]');
    const providerDot = rootEl.querySelector('[data-agro-provider-dot]');
    const providerLabel = rootEl.querySelector('[data-agro-provider-label]');

    function toast(message, tone = 'info') {
      global.DSSnackbar?.show?.({ message, tone, duration: 2800 });
    }

    function pulseWave() {
      waveEl.classList.add('is-active');
      setTimeout(() => waveEl.classList.remove('is-active'), 460);
    }

    function showScrim(label) {
      clearTimeout(scrimTimer);
      scrimLabel.textContent = label;
      scrimEl.classList.add('is-visible');
      waveEl.classList.add('is-active');
      global.DSProgress?.refresh?.(rootEl);
    }

    function hideScrim() {
      scrimEl.classList.remove('is-visible');
      waveEl.classList.remove('is-active');
    }

    function syncNavigationUI() {
      rootEl.querySelectorAll('[data-agro-nav]').forEach((btn) => {
        if (btn.dataset.agroNav === state.tab) btn.setAttribute('aria-current', 'page');
        else btn.removeAttribute('aria-current');
      });

      const placeholders = {
        calc: 'Pesquisar ferramentas de cálculo (ex.: adubo, rega, sementes)',
        chat: 'Pesquisar nas mensagens da conversa',
        territory: 'Pesquisar províncias, capitais ou culturas de Angola',
        library: 'Pesquisar na biblioteca agrícola (BM25)...',
      };
      searchInput.placeholder = placeholders[state.tab] || 'Pesquisar na AgroIA';
    }

    function getCalcFormValues(calc) {
      if (!state.calcValues[calc.nome]) {
        const init = {};
        calc.campos.forEach((c) => {
          let def = c.default;
          if (def === null || def === undefined) {
            def = c.opcoes && c.opcoes.length ? c.opcoes[0] : '';
          }
          init[c.nome] = def === null || def === undefined ? '' : String(def);
        });
        state.calcValues[calc.nome] = init;
      }
      return state.calcValues[calc.nome];
    }

    async function executeCalculation(calc) {
      const vals = getCalcFormValues(calc);
      const payload = {};
      for (const campo of calc.campos) {
        const raw = (vals[campo.nome] ?? '').toString().trim();
        if (!raw) {
          if (campo.default !== null && campo.default !== undefined) {
            payload[campo.nome] = campo.default;
          } else if (campo.obrigatorio) {
            state.calcResults[calc.nome] = {
              ok: false,
              erro: `Parâmetro obrigatório em falta: ${campo.rotulo}.`,
            };
            renderInspectorPane();
            return;
          }
          continue;
        }
        const normalized = raw.replace(',', '.');
        if (campo.tipo === 'int') {
          const parsed = Number(normalized);
          if (!Number.isFinite(parsed)) {
            state.calcResults[calc.nome] = { ok: false, erro: `Valor inválido em «${campo.rotulo}»: ${raw}` };
            renderInspectorPane();
            return;
          }
          payload[campo.nome] = Math.trunc(parsed);
        } else if (campo.tipo === 'float') {
          const parsed = Number(normalized);
          if (!Number.isFinite(parsed)) {
            state.calcResults[calc.nome] = { ok: false, erro: `Valor inválido em «${campo.rotulo}»: ${raw}` };
            renderInspectorPane();
            return;
          }
          payload[campo.nome] = parsed;
        } else {
          payload[campo.nome] = raw;
        }
      }

      pulseWave();
      try {
        const res = await fetch('/api/calcular', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ nome: calc.nome, parametros: payload }),
        });
        const data = await res.json();
        if (!res.ok) {
          state.calcResults[calc.nome] = { ok: false, erro: data.detail || 'Erro no cálculo.' };
          toast(data.detail || 'Erro no cálculo.', 'error');
        } else {
          state.calcResults[calc.nome] = { ok: true, resultado: data.resultado, markdown: data.markdown };
          toast(`Cálculo «${calc.titulo}» concluído!`, 'success');
        }
      } catch (err) {
        state.calcResults[calc.nome] = { ok: false, erro: `Falha de ligação: ${err.message}` };
      }
      renderInspectorPane();
    }

    async function sendChatMessage(text) {
      const clean = (text || '').trim();
      if (!clean || state.chatTyping) return;
      state.chatMessages.push({ dir: 'out', text: clean });
      state.chatTyping = true;
      renderAll();

      try {
        const res = await fetch('/api/chat', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            mensagem: clean,
            provincia: state.chatContext.provincia,
            cultura: state.chatContext.cultura,
            fase: state.chatContext.fase,
            perfil: state.chatContext.perfil,
            sessao_id: state.status.sessao_id,
          }),
        });
        const data = await res.json();
        if (data.sessao_id) state.status.sessao_id = data.sessao_id;
        state.chatMessages.push({
          dir: 'in',
          text: data.markdown || data.texto || 'Sem resposta.',
          confianca: data.confianca,
          tipo: data.tipo,
          intencaoLabel: data.intencao_label || '',
          fontes: data.fontes || [],
          avisos: data.avisos || [],
        });
      } catch (err) {
        state.chatMessages.push({
          dir: 'in',
          text: `**Erro de comunicação com o servidor:** ${err.message}`,
          confianca: 'insuficiente',
          tipo: 'erro',
        });
      } finally {
        state.chatTyping = false;
        renderAll();
      }
    }

    async function clearChat() {
      pulseWave();
      try {
        const res = await fetch('/api/chat/limpar', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ sessao_id: state.status.sessao_id }),
        });
        const data = await res.json();
        state.status.sessao_id = data.sessao_id;
      } catch (_) {}
      state.chatMessages = [
        {
          dir: 'in',
          text: 'Conversa limpa. Indica a província e a cultura no painel lateral e faz a tua nova pergunta.',
          confianca: 'confirmado',
        },
      ];
      toast('Conversa limpa.');
      renderAll();
    }

    async function fetchLibrary(q) {
      pulseWave();
      const url = q ? `/api/biblioteca?q=${encodeURIComponent(q)}` : '/api/biblioteca';
      try {
        const res = await fetch(url);
        const data = await res.json();
        state.documentos = data.documentos || [];
        if (state.documentos.length && !state.documentos.some((d) => d.id === state.selectedDocId)) {
          state.selectedDocId = state.documentos[0].id;
        }
        renderAll();
      } catch (err) {
        toast(`Erro ao pesquisar biblioteca: ${err.message}`, 'error');
      }
    }

    function jumpToChatWithPrompt(promptText, contextOverrides = {}) {
      Object.assign(state.chatContext, contextOverrides);
      state.tab = 'chat';
      rootEl.classList.remove('is-inspector-open');
      pulseWave();
      renderAll();
      if (promptText) {
        sendChatMessage(promptText);
      }
    }

    /* ----------------------------------------------------------------------
       RENDERIZAÇÃO CENTRAL: CÁLCULOS (Sections + Pages idênticos ao jobseeker)
       ---------------------------------------------------------------------- */
    function renderCalcCanvas() {
      centerBody.style.padding = '';
      centerBody.innerHTML = '';

      if (state.loading || state.showSkeletons) {
        renderSkeletons('Carregando ferramentas de cálculo...');
        return;
      }

      const q = state.query.trim().toLowerCase();
      const filtered = state.calculadoras.filter((c) => {
        if (state.scopeFilter === 'starred' && !state.starred.calc.has(c.nome)) return false;
        if (!q) return true;
        return `${c.titulo} ${c.descricao} ${c.nome} ${c.categoria}`.toLowerCase().includes(q);
      });

      const sorted = [...filtered].sort((a, b) => {
        const am = a.categoria === state.selectedCalcCategory ? 0 : 1;
        const bm = b.categoria === state.selectedCalcCategory ? 0 : 1;
        return am - bm;
      });

      // ROW 1: Categorias (Sections)
      const secBlock = document.createElement('section');
      secBlock.innerHTML = `
        <div class="ds-jb-section-head">
          <h4 class="ds-jb-section-title">Áreas de Cálculo Agronómico</h4>
        </div>
        <div class="ds-jb-sections-strip" role="listbox" aria-label="Categorias de cálculo"></div>
      `;
      const stripEl = secBlock.querySelector('.ds-jb-sections-strip');

      CALC_CATEGORIES.forEach((cat) => {
        const count = state.calculadoras.filter((c) => c.categoria === cat.id).length;
        const isSel = cat.id === state.selectedCalcCategory;
        const card = document.createElement('article');
        card.className = 'ds-card ds-card--interactive ds-jb-section-card';
        card.setAttribute('role', 'option');
        card.setAttribute('tabindex', '0');
        card.setAttribute('aria-selected', String(isSel));
        card.innerHTML = `
          <div class="agro-card-art agro-card-art--${cat.art}">
            <span class="agro-card-art__badge">${count} mód.</span>
          </div>
          <span class="ds-jb-section-card__center-icon">${ICONS[cat.icon] || ICONS.navCalc}</span>
          <div class="ds-card__media-overlay">
            <div class="ds-jb-section-card__meta">
              <span class="ds-jb-section-card__name">${esc(cat.title)}</span>
              <span class="ds-jb-section-card__sub">${esc(cat.sub)}</span>
            </div>
          </div>
        `;
        card.addEventListener('click', () => {
          state.selectedCalcCategory = cat.id;
          const first = state.calculadoras.find((c) => c.categoria === cat.id);
          if (first) state.selectedCalcName = first.nome;
          pulseWave();
          renderAll();
        });
        stripEl.appendChild(card);
      });
      centerBody.appendChild(secBlock);

      // ROW 2: Ferramentas (Pages)
      const pagesBlock = document.createElement('section');
      pagesBlock.innerHTML = `
        <div class="ds-jb-section-head">
          <h4 class="ds-jb-section-title">Ferramentas de Cálculo (${sorted.length})</h4>
        </div>
      `;

      if (!sorted.length) {
        pagesBlock.appendChild(buildEmpty('Nenhuma calculadora encontrada para este filtro.'));
      } else if (state.viewMode === 'list') {
        const ul = document.createElement('div');
        ul.className = 'ds-list ds-list--outlined ds-list--divided';
        sorted.forEach((c) => {
          const row = document.createElement('div');
          row.className = 'ds-list-item ds-list-item--interactive';
          row.setAttribute('aria-selected', String(c.nome === state.selectedCalcName));
          row.setAttribute('tabindex', '0');
          row.innerHTML = `
            <span class="ds-list-item__avatar">${esc(c.titulo.slice(0, 2).toUpperCase())}</span>
            <span class="ds-list-item__content">
              <span class="ds-list-item__headline">${esc(c.titulo)}</span>
              <span class="ds-list-item__supporting">${esc(c.descricao)}</span>
            </span>
            <span class="ds-status-badge ds-status-badge--tonal ds-status-badge--xs">${c.campos.length} campos</span>
          `;
          row.addEventListener('click', () => {
            state.selectedCalcName = c.nome;
            rootEl.classList.add('is-inspector-open');
            renderAll();
          });
          ul.appendChild(row);
        });
        pagesBlock.appendChild(ul);
      } else {
        const grid = document.createElement('div');
        grid.className = 'ds-jb-pages-grid';
        sorted.forEach((c) => {
          const sel = c.nome === state.selectedCalcName;
          const isStar = state.starred.calc.has(c.nome);
          const card = document.createElement('article');
          card.className = 'ds-card ds-card--interactive ds-jb-page-card';
          card.setAttribute('tabindex', '0');
          card.setAttribute('aria-selected', String(sel));
          card.innerHTML = `
            <div class="ds-card__media" style="position:relative;">
              <div class="agro-card-art agro-card-art--${c.categoria}">
                <span class="agro-card-art__badge">${esc(c.categoria)}</span>
                <span class="agro-card-art__glyph">${ICONS.navCalc}</span>
              </div>
            </div>
            <div class="ds-jb-page-card__foot">
              <div class="ds-jb-page-card__info">
                <h5 class="ds-jb-page-card__title">${esc(c.titulo)}</h5>
                <span class="ds-jb-page-card__meta">${c.campos.length} parâmetros · Auditável</span>
              </div>
              <button type="button" class="ds-icon-btn ds-icon-btn--standard ds-icon-btn--xs" data-star-calc="${c.nome}" aria-label="Favoritar" style="width:26px;height:26px;">
                ${isStar ? ICONS.starFill : ICONS.star}
              </button>
            </div>
          `;
          card.querySelector('[data-star-calc]').addEventListener('click', (e) => {
            e.stopPropagation();
            if (state.starred.calc.has(c.nome)) state.starred.calc.delete(c.nome);
            else state.starred.calc.add(c.nome);
            renderAll();
          });
          card.addEventListener('click', () => {
            state.selectedCalcName = c.nome;
            rootEl.classList.add('is-inspector-open');
            renderAll();
          });
          grid.appendChild(card);
        });
        pagesBlock.appendChild(grid);
      }

      centerBody.appendChild(pagesBlock);
    }

    /* ----------------------------------------------------------------------
       RENDERIZAÇÃO CENTRAL: TERRITÓRIO (21 Províncias de Angola)
       ---------------------------------------------------------------------- */
    function renderTerritoryCanvas() {
      centerBody.style.padding = '';
      centerBody.innerHTML = '';

      if (state.loading || state.showSkeletons) {
        renderSkeletons('Carregando províncias de Angola...');
        return;
      }

      const q = state.query.trim().toLowerCase();
      const filtered = state.provincias.filter((p) => {
        if (state.scopeFilter === 'starred' && !state.starred.territory.has(p.nome)) return false;
        if (state.selectedRegion !== 'Todas' && p.regiao !== state.selectedRegion) return false;
        if (!q) return true;
        return `${p.nome} ${p.capital} ${p.regiao} ${p.zona_agroecologica} ${p.culturas_predominantes.join(' ')}`
          .toLowerCase()
          .includes(q);
      });

      const secBlock = document.createElement('section');
      secBlock.innerHTML = `
        <div class="ds-jb-section-head">
          <h4 class="ds-jb-section-title">Regiões Agroecológicas (Lei n.º 14/24)</h4>
        </div>
        <div class="ds-jb-sections-strip" role="listbox" aria-label="Regiões de Angola"></div>
      `;
      const stripEl = secBlock.querySelector('.ds-jb-sections-strip');

      REGIOES.forEach((reg) => {
        const count =
          reg.id === 'Todas'
            ? state.provincias.length
            : state.provincias.filter((p) => p.regiao === reg.id).length;
        const isSel = reg.id === state.selectedRegion;
        const card = document.createElement('article');
        card.className = 'ds-card ds-card--interactive ds-jb-section-card';
        card.setAttribute('role', 'option');
        card.setAttribute('tabindex', '0');
        card.setAttribute('aria-selected', String(isSel));
        card.innerHTML = `
          <div class="agro-card-art agro-card-art--${reg.art}">
            <span class="agro-card-art__badge">${count} prov.</span>
          </div>
          <span class="ds-jb-section-card__center-icon">${ICONS.navMap}</span>
          <div class="ds-card__media-overlay">
            <div class="ds-jb-section-card__meta">
              <span class="ds-jb-section-card__name">${esc(reg.title)}</span>
              <span class="ds-jb-section-card__sub">${esc(reg.sub)}</span>
            </div>
          </div>
        `;
        card.addEventListener('click', () => {
          state.selectedRegion = reg.id;
          pulseWave();
          renderAll();
        });
        stripEl.appendChild(card);
      });
      centerBody.appendChild(secBlock);

      const pagesBlock = document.createElement('section');
      pagesBlock.innerHTML = `
        <div class="ds-jb-section-head">
          <h4 class="ds-jb-section-title">Províncias de Angola (${filtered.length})</h4>
        </div>
      `;

      if (!filtered.length) {
        pagesBlock.appendChild(buildEmpty('Nenhuma província encontrada para este filtro.'));
      } else if (state.viewMode === 'list') {
        const ul = document.createElement('div');
        ul.className = 'ds-list ds-list--outlined ds-list--divided';
        filtered.forEach((p) => {
          const row = document.createElement('div');
          row.className = 'ds-list-item ds-list-item--interactive';
          row.setAttribute('aria-selected', String(p.nome === state.selectedProvinceName));
          row.setAttribute('tabindex', '0');
          row.innerHTML = `
            <span class="ds-list-item__avatar">${esc(p.nome.slice(0, 2).toUpperCase())}</span>
            <span class="ds-list-item__content">
              <span class="ds-list-item__headline">${esc(p.nome)} · ${esc(p.capital)}</span>
              <span class="ds-list-item__supporting">${esc(p.zona_agroecologica)} · ${p.precipitacao_anual_mm[0]}–${p.precipitacao_anual_mm[1]} mm</span>
            </span>
            <span class="ds-status-badge ds-status-badge--tonal ds-status-badge--xs">${esc(p.regiao)}</span>
          `;
          row.addEventListener('click', () => {
            state.selectedProvinceName = p.nome;
            rootEl.classList.add('is-inspector-open');
            renderAll();
          });
          ul.appendChild(row);
        });
        pagesBlock.appendChild(ul);
      } else {
        const grid = document.createElement('div');
        grid.className = 'ds-jb-pages-grid';
        filtered.forEach((p) => {
          const sel = p.nome === state.selectedProvinceName;
          const isStar = state.starred.territory.has(p.nome);
          const regCls = p.regiao.toLowerCase();
          const card = document.createElement('article');
          card.className = 'ds-card ds-card--interactive ds-jb-page-card';
          card.setAttribute('tabindex', '0');
          card.setAttribute('aria-selected', String(sel));
          card.innerHTML = `
            <div class="ds-card__media" style="position:relative;">
              <div class="agro-card-art agro-card-art--${regCls}">
                <span class="agro-card-art__badge">${esc(p.regiao)}</span>
                <span style="font-size:11px;font-weight:600;opacity:0.95;">${p.precipitacao_anual_mm[0]}–${p.precipitacao_anual_mm[1]} mm</span>
              </div>
            </div>
            <div class="ds-jb-page-card__foot">
              <div class="ds-jb-page-card__info">
                <h5 class="ds-jb-page-card__title">${esc(p.nome)}</h5>
                <span class="ds-jb-page-card__meta">${esc(p.capital)} · ${p.temperatura_anual_c[0]}–${p.temperatura_anual_c[1]} °C</span>
              </div>
              <button type="button" class="ds-icon-btn ds-icon-btn--standard ds-icon-btn--xs" data-star-prov="${esc(p.nome)}" aria-label="Favoritar" style="width:26px;height:26px;">
                ${isStar ? ICONS.starFill : ICONS.star}
              </button>
            </div>
          `;
          card.querySelector('[data-star-prov]').addEventListener('click', (e) => {
            e.stopPropagation();
            if (state.starred.territory.has(p.nome)) state.starred.territory.delete(p.nome);
            else state.starred.territory.add(p.nome);
            renderAll();
          });
          card.addEventListener('click', () => {
            state.selectedProvinceName = p.nome;
            rootEl.classList.add('is-inspector-open');
            renderAll();
          });
          grid.appendChild(card);
        });
        pagesBlock.appendChild(grid);
      }

      centerBody.appendChild(pagesBlock);
    }

    /* ----------------------------------------------------------------------
       RENDERIZAÇÃO CENTRAL: BIBLIOTECA AGRÍCOLA (BM25)
       ---------------------------------------------------------------------- */
    function renderLibraryCanvas() {
      centerBody.style.padding = '';
      centerBody.innerHTML = '';

      if (state.loading || state.showSkeletons) {
        renderSkeletons('A indexar biblioteca agrícola...');
        return;
      }

      const docs = state.documentos.filter((d) =>
        state.scopeFilter === 'starred' ? state.starred.library.has(d.id) : true
      );

      const block = document.createElement('section');
      block.innerHTML = `
        <div class="ds-jb-section-head">
          <h4 class="ds-jb-section-title">Biblioteca Técnica Digital (${docs.length} documentos)</h4>
        </div>
      `;

      if (!docs.length) {
        block.appendChild(buildEmpty('Sem documentos para a pesquisa actual.'));
      } else if (state.viewMode === 'list') {
        const ul = document.createElement('div');
        ul.className = 'ds-list ds-list--outlined ds-list--divided';
        docs.forEach((d) => {
          const row = document.createElement('div');
          row.className = 'ds-list-item ds-list-item--interactive';
          row.setAttribute('aria-selected', String(d.id === state.selectedDocId));
          row.setAttribute('tabindex', '0');
          row.innerHTML = `
            <span class="ds-list-item__avatar">${esc((d.area_cientifica || 'AG').slice(0, 2).toUpperCase())}</span>
            <span class="ds-list-item__content">
              <span class="ds-list-item__headline">${esc(d.titulo)}</span>
              <span class="ds-list-item__supporting">${esc(d.instituicao || d.autor || d.origem)} · ${esc(d.ano || 's/d')}</span>
            </span>
            <span class="ds-status-badge ds-status-badge--tonal ds-status-badge--xs">${esc(d.nivel_confiabilidade)}</span>
          `;
          row.addEventListener('click', () => {
            state.selectedDocId = d.id;
            rootEl.classList.add('is-inspector-open');
            renderAll();
          });
          ul.appendChild(row);
        });
        block.appendChild(ul);
      } else {
        const grid = document.createElement('div');
        grid.className = 'ds-jb-pages-grid';
        docs.forEach((d) => {
          const sel = d.id === state.selectedDocId;
          const isStar = state.starred.library.has(d.id);
          const card = document.createElement('article');
          card.className = 'ds-card ds-card--interactive ds-jb-page-card';
          card.setAttribute('tabindex', '0');
          card.setAttribute('aria-selected', String(sel));
          card.innerHTML = `
            <div class="ds-card__media" style="position:relative;">
              <div class="ds-jb-doc-art">
                <div class="ds-jb-doc-art__sheet">
                  <div class="ds-jb-doc-art__line" style="width:55%;height:4px;margin-bottom:3px;background:var(--ds-surface-strong);"></div>
                  <div class="ds-jb-doc-art__line" style="width:92%;"></div>
                  <div class="ds-jb-doc-art__line" style="width:86%;"></div>
                  <div class="ds-jb-doc-art__line" style="width:74%;"></div>
                  <div class="ds-jb-doc-art__line" style="width:82%;"></div>
                </div>
              </div>
            </div>
            <div class="ds-jb-page-card__foot">
              <div class="ds-jb-page-card__info">
                <h5 class="ds-jb-page-card__title">${esc(d.titulo)}</h5>
                <span class="ds-jb-page-card__meta">${esc(d.area_cientifica)} · ${esc(d.ano || 's/d')}</span>
              </div>
              <button type="button" class="ds-icon-btn ds-icon-btn--standard ds-icon-btn--xs" data-star-doc="${esc(d.id)}" aria-label="Favoritar" style="width:26px;height:26px;">
                ${isStar ? ICONS.starFill : ICONS.star}
              </button>
            </div>
          `;
          card.querySelector('[data-star-doc]').addEventListener('click', (e) => {
            e.stopPropagation();
            if (state.starred.library.has(d.id)) state.starred.library.delete(d.id);
            else state.starred.library.add(d.id);
            renderAll();
          });
          card.addEventListener('click', () => {
            state.selectedDocId = d.id;
            rootEl.classList.add('is-inspector-open');
            renderAll();
          });
          grid.appendChild(card);
        });
        block.appendChild(grid);
      }

      centerBody.appendChild(block);
    }

    /* ----------------------------------------------------------------------
       RENDERIZAÇÃO CENTRAL: ASSISTENTE IA (GEMINI + PAINEL DE CONTEXTO)
       ---------------------------------------------------------------------- */
    function renderChatCanvas() {
      centerBody.style.padding = '0';
      centerBody.innerHTML = '';

      const layout = document.createElement('div');
      layout.className = 'ds-jb-chat-layout is-room-active';

      // Coluna esquerda dentro do Chat: Contexto da Exploração
      const sidebar = document.createElement('div');
      sidebar.className = 'agro-chat-sidebar';

      const provOptions = ['Nenhuma', ...state.provincias.map((p) => p.nome)];
      const cultOptions = ['Nenhuma', ...(state.status.culturas || [])];
      const faseOptions = ['Não indicada', ...(state.status.fases || [])];
      const perfilOptions = state.status.perfis || ['agricultor', 'técnico', 'gestor'];

      sidebar.innerHTML = `
        <div class="agro-chat-sidebar__title">
          <span>Contexto da Exploração</span>
        </div>
        <div class="agro-field">
          <label class="agro-field__label" for="ctx-prov">Província</label>
          <select id="ctx-prov" class="agro-field__select">
            ${provOptions
              .map((o) => `<option value="${esc(o)}" ${o === state.chatContext.provincia ? 'selected' : ''}>${esc(o)}</option>`)
              .join('')}
          </select>
        </div>
        <div class="agro-field">
          <label class="agro-field__label" for="ctx-cult">Cultura</label>
          <select id="ctx-cult" class="agro-field__select">
            ${cultOptions
              .map((o) => `<option value="${esc(o)}" ${o === state.chatContext.cultura ? 'selected' : ''}>${esc(o)}</option>`)
              .join('')}
          </select>
        </div>
        <div class="agro-field">
          <label class="agro-field__label" for="ctx-fase">Fase fenológica</label>
          <select id="ctx-fase" class="agro-field__select">
            ${faseOptions
              .map((o) => `<option value="${esc(o)}" ${o === state.chatContext.fase ? 'selected' : ''}>${esc(o)}</option>`)
              .join('')}
          </select>
        </div>
        <div class="agro-field">
          <label class="agro-field__label" for="ctx-perfil">Perfil</label>
          <select id="ctx-perfil" class="agro-field__select">
            ${perfilOptions
              .map((o) => `<option value="${esc(o)}" ${o === state.chatContext.perfil ? 'selected' : ''}>${esc(o)}</option>`)
              .join('')}
          </select>
        </div>
        <button type="button" class="ds-btn ds-btn--tonal ds-btn--xs" data-agro-clear-chat style="margin-top:auto;">
          ${ICONS.trash}
          <span>Limpar conversa</span>
        </button>
      `;

      sidebar.querySelector('#ctx-prov').addEventListener('change', (e) => {
        state.chatContext.provincia = e.target.value;
        if (e.target.value !== 'Nenhuma') state.selectedProvinceName = e.target.value;
        renderInspectorPane();
      });
      sidebar.querySelector('#ctx-cult').addEventListener('change', (e) => {
        state.chatContext.cultura = e.target.value;
        renderInspectorPane();
      });
      sidebar.querySelector('#ctx-fase').addEventListener('change', (e) => {
        state.chatContext.fase = e.target.value;
        renderInspectorPane();
      });
      sidebar.querySelector('#ctx-perfil').addEventListener('change', (e) => {
        state.chatContext.perfil = e.target.value;
        renderInspectorPane();
      });
      sidebar.querySelector('[data-agro-clear-chat]').addEventListener('click', clearChat);

      // Sala de conversa
      const roomEl = document.createElement('div');
      roomEl.className = 'ds-jb-chat-room';
      roomEl.innerHTML = `
        <div style="padding:10px 16px;border-bottom:1px solid var(--ds-border-subtle);display:flex;align-items:center;justify-content:space-between;gap:8px;">
          <div style="display:flex;align-items:center;gap:8px;min-width:0;">
            <strong style="font-size:13px;">Assistente AgroIA</strong>
            <span style="font-size:11px;color:var(--ds-ink-muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">· ${esc(state.status.provedor)}</span>
          </div>
          <span class="agro-chip-tag">${esc(state.chatContext.perfil)}</span>
        </div>

        <div class="ds-jb-chat-stream" data-agro-stream></div>

        <div class="ds-chat-replies" style="padding:4px 14px;">
          <button type="button" class="ds-chip ds-chip--sm" data-agro-qmsg="densidade de milho com espaçamento 0,8 m × 0,25 m">Densidade milho 0,8 × 0,25</button>
          <button type="button" class="ds-chip ds-chip--sm" data-agro-qmsg="Qual a época de sementeira recomendada para o café?">Época do café</button>
          <button type="button" class="ds-chip ds-chip--sm" data-agro-qmsg="As folhas da minha cultura estão amareladas com manchas">Diagnóstico manchas</button>
        </div>

        <form class="ds-chat-composer" data-agro-cform style="padding:6px 14px 12px;" autocomplete="off">
          <div class="ds-chat-composer__pill">
            <input type="text" class="ds-chat-composer__input" data-agro-cinput placeholder="Faz a tua pergunta agrícola..." aria-label="Mensagem para a AgroIA" />
            <button type="submit" class="ds-icon-btn ds-icon-btn--filled ds-icon-btn--sm" style="width:30px;height:30px;" aria-label="Enviar" ${state.chatTyping ? 'disabled' : ''}>${ICONS.send}</button>
          </div>
        </form>
      `;

      const stream = roomEl.querySelector('[data-agro-stream]');
      const q = state.query.trim().toLowerCase();
      const visibleMsgs = state.chatMessages.filter((m) => (!q ? true : m.text.toLowerCase().includes(q)));

      visibleMsgs.forEach((m) => {
        const grp = document.createElement('div');
        grp.className = `ds-chat-group ${m.dir === 'out' ? 'ds-chat-group--outgoing' : 'ds-chat-group--incoming'}`;
        if (m.dir === 'in') {
          grp.innerHTML = `<span class="ds-chat-group__avatar" style="display:inline-flex;align-items:center;justify-content:center;background:var(--ds-surface-strong);color:var(--ds-ink-on-strong);font-size:11px;font-weight:700;">IA</span>`;
        }
        const st = document.createElement('div');
        st.className = 'ds-chat-group__stack';
        const bub = document.createElement('div');
        bub.className = 'ds-chat-bubble';
        bub.innerHTML = m.dir === 'out' ? esc(m.text) : renderMarkdownSimple(m.text);
        st.appendChild(bub);

        if (m.dir === 'in' && (m.intencaoLabel || m.confianca || (m.fontes && m.fontes.length))) {
          const meta = document.createElement('div');
          meta.className = 'agro-chat-meta-row';
          if (m.intencaoLabel) {
            meta.innerHTML += `<span class="agro-chip-tag">${esc(m.intencaoLabel)}</span>`;
          }
          if (m.confianca) {
            meta.innerHTML += `<span class="agro-chip-tag">Confiança: ${esc(m.confianca)}</span>`;
          }
          if (m.fontes && m.fontes.length) {
            meta.innerHTML += `<span class="agro-chip-tag">${m.fontes.length} fonte(s)</span>`;
          }
          st.appendChild(meta);
        }

        grp.appendChild(st);
        stream.appendChild(grp);
      });

      if (state.chatTyping) {
        const tp = document.createElement('div');
        tp.className = 'ds-typing-morph';
        tp.innerHTML = `
          <div class="ds-morph-loader ds-morph-loader--sm" style="--_size:20px;">
            <svg class="ds-morph-loader__svg" viewBox="0 0 48 48" aria-hidden="true"><path class="ds-morph-loader__shape" /></svg>
          </div>
          <span>Gemini está a responder...</span>
        `;
        stream.appendChild(tp);
      }

      setTimeout(() => {
        stream.scrollTop = stream.scrollHeight;
      }, 20);

      roomEl.querySelectorAll('[data-agro-qmsg]').forEach((ch) => {
        ch.addEventListener('click', () => sendChatMessage(ch.dataset.agroQmsg));
      });

      const cform = roomEl.querySelector('[data-agro-cform]');
      const cinput = roomEl.querySelector('[data-agro-cinput]');
      cform.addEventListener('submit', (e) => {
        e.preventDefault();
        const val = cinput.value;
        cinput.value = '';
        sendChatMessage(val);
      });

      layout.appendChild(sidebar);
      layout.appendChild(roomEl);
      centerBody.appendChild(layout);
    }

    function renderSkeletons(label) {
      centerBody.innerHTML = `
        <div>
          <div class="ds-jb-section-head"><h4 class="ds-jb-section-title">${esc(label)}</h4></div>
          <div class="ds-jb-pages-grid">
            ${Array.from({ length: 4 })
              .map(
                () => `
              <div class="ds-skeleton-card">
                <div class="ds-skeleton ds-skeleton--rect" style="height:88px;"></div>
                <div class="ds-skeleton ds-skeleton--heading"></div>
                <div class="ds-skeleton ds-skeleton--text" style="width:55%;"></div>
              </div>`
              )
              .join('')}
          </div>
        </div>
      `;
    }

    function buildEmpty(msg) {
      const empty = document.createElement('div');
      empty.style.cssText =
        'padding:24px;text-align:center;font-size:12.5px;color:var(--ds-ink-muted);background:var(--ds-surface-elevated);border-radius:16px;';
      empty.textContent = msg;
      return empty;
    }

    /* ----------------------------------------------------------------------
       PAINEL DIREITO FLUTUANTE — INSPETOR EXPRESSIVE (.ds-jb-inspector)
       ---------------------------------------------------------------------- */
    function renderInspectorPane() {
      if (state.tab === 'calc') {
        renderCalcInspector();
      } else if (state.tab === 'territory') {
        renderTerritoryInspector();
      } else if (state.tab === 'library') {
        renderLibraryInspector();
      } else {
        renderChatInspector();
      }
      global.DSProgress?.refresh?.(rootEl);
    }

    function renderCalcInspector() {
      const calc = state.calculadoras.find((c) => c.nome === state.selectedCalcName) || state.calculadoras[0];
      if (!calc) {
        inspectorEl.innerHTML = '<p style="font-size:12px;color:var(--ds-ink-muted);">A carregar calculadoras...</p>';
        return;
      }
      const vals = getCalcFormValues(calc);
      const calcRes = state.calcResults[calc.nome];
      const isStar = state.starred.calc.has(calc.nome);

      inspectorEl.innerHTML = `
        <div class="ds-jb-inspector__head">
          <h3 class="ds-jb-inspector__title">${esc(calc.titulo)}</h3>
          <div style="display:inline-flex;align-items:center;gap:2px;">
            <button type="button" class="ds-icon-btn ds-icon-btn--standard ds-icon-btn--xs" data-insp-star aria-label="Favoritar">
              ${isStar ? ICONS.starFill : ICONS.star}
            </button>
            <button type="button" class="ds-icon-btn ds-icon-btn--standard ds-icon-btn--xs ds-jb-inspector__close-mobile" data-insp-close aria-label="Fechar">
              ${ICONS.close}
            </button>
          </div>
        </div>

        <p style="margin:0;font-size:11.5px;line-height:1.45;color:var(--ds-ink-secondary);">${esc(calc.descricao)}</p>

        <form class="agro-calc-form" data-agro-calc-form>
          ${calc.campos
            .map((campo) => {
              const curVal = vals[campo.nome] ?? '';
              const inputId = `calc-field-${calc.nome}-${campo.nome}`;
              const inputHtml =
                campo.opcoes && campo.opcoes.length
                  ? `<select id="${inputId}" class="agro-field__select" data-calc-input="${esc(campo.nome)}">
                      ${campo.opcoes
                        .map(
                          (op) =>
                            `<option value="${esc(op)}" ${String(curVal) === String(op) ? 'selected' : ''}>${esc(op)}</option>`
                        )
                        .join('')}
                    </select>`
                  : `<input id="${inputId}" type="text" inputmode="decimal" class="agro-field__input" data-calc-input="${esc(campo.nome)}" value="${esc(curVal)}" placeholder="${campo.obrigatorio ? 'Obrigatório' : 'Opcional'}" />`;
              return `
                <div class="agro-field">
                  <label class="agro-field__label" for="${inputId}">
                    <span>${esc(campo.rotulo)}</span>
                    <span class="agro-field__unit">${esc(campo.unidade || '—')}</span>
                  </label>
                  ${inputHtml}
                  ${campo.descricao ? `<span class="agro-field__hint">${esc(campo.descricao)}</span>` : ''}
                </div>`;
            })
            .join('')}

          <div style="display:flex;gap:8px;margin-top:4px;">
            <button type="submit" class="ds-btn ds-btn--filled ds-btn--sm" style="flex:1;">Calcular</button>
            <button type="button" class="ds-btn ds-btn--tonal ds-btn--sm" data-calc-ask-ai>Explicar IA</button>
          </div>
        </form>

        <div data-agro-calc-output></div>
      `;

      const outEl = inspectorEl.querySelector('[data-agro-calc-output]');
      if (calcRes) {
        if (!calcRes.ok) {
          outEl.innerHTML = `<div class="agro-result-card is-error"><strong>Erro no cálculo</strong><span style="font-size:11.5px;">${esc(calcRes.erro)}</span></div>`;
        } else {
          const r = calcRes.resultado;
          const kpis = Object.entries(r.resultado || {})
            .map(([k, v]) => {
              const unit = (r.unidades && r.unidades[k]) || '';
              return `<div class="agro-result-kpi"><span class="agro-result-kpi__name">${esc(k.replaceAll('_', ' '))}</span><span class="agro-result-kpi__val">${esc(v)} ${esc(unit)}</span></div>`;
            })
            .join('');
          outEl.innerHTML = `
            <div class="agro-result-card">
              <div style="display:flex;align-items:center;justify-content:space-between;">
                <strong style="font-size:12px;">Resultado Auditável</strong>
                <span class="agro-chip-tag">${esc(r.confianca || 'confirmado')}</span>
              </div>
              <div class="agro-result-kpis">${kpis}</div>
              ${r.formula ? `<div class="agro-result-meta"><strong>Fórmula:</strong> <code>${esc(r.formula)}</code></div>` : ''}
              ${r.substituicao ? `<div class="agro-result-meta"><strong>Substituição:</strong> ${esc(r.substituicao)}</div>` : ''}
              ${
                r.limitacoes && r.limitacoes.length
                  ? `<div class="agro-result-meta"><strong>Limitações:</strong> ${esc(r.limitacoes.join(' '))}</div>`
                  : ''
              }
            </div>
          `;
        }
      }

      inspectorEl.querySelectorAll('[data-calc-input]').forEach((inp) => {
        inp.addEventListener('input', () => {
          vals[inp.dataset.calcInput] = inp.value;
        });
        inp.addEventListener('change', () => {
          vals[inp.dataset.calcInput] = inp.value;
        });
      });

      inspectorEl.querySelector('[data-agro-calc-form]').addEventListener('submit', (e) => {
        e.preventDefault();
        executeCalculation(calc);
      });

      inspectorEl.querySelector('[data-calc-ask-ai]').addEventListener('click', () => {
        const resumoVals = Object.entries(vals)
          .filter(([, v]) => v !== '')
          .map(([k, v]) => `${k}=${v}`)
          .join(', ');
        jumpToChatWithPrompt(`Explica o cálculo «${calc.titulo}» com os parâmetros (${resumoVals}) e que cuidados agronómicos devo ter.`);
      });

      bindCommonInspectorButtons(() => {
        if (state.starred.calc.has(calc.nome)) state.starred.calc.delete(calc.nome);
        else state.starred.calc.add(calc.nome);
        renderAll();
      });
    }

    function renderTerritoryInspector() {
      const p = state.provincias.find((x) => x.nome === state.selectedProvinceName) || state.provincias[0];
      if (!p) return;
      const isStar = state.starred.territory.has(p.nome);

      inspectorEl.innerHTML = `
        <div class="ds-jb-inspector__head">
          <h3 class="ds-jb-inspector__title">${esc(p.nome)}</h3>
          <div style="display:inline-flex;align-items:center;gap:2px;">
            <button type="button" class="ds-icon-btn ds-icon-btn--standard ds-icon-btn--xs" data-insp-star aria-label="Favoritar">
              ${isStar ? ICONS.starFill : ICONS.star}
            </button>
            <button type="button" class="ds-icon-btn ds-icon-btn--standard ds-icon-btn--xs ds-jb-inspector__close-mobile" data-insp-close aria-label="Fechar">
              ${ICONS.close}
            </button>
          </div>
        </div>

        <div class="ds-jb-map-card">
          ${buildPastelMapSvg(`${p.capital} · Região ${p.regiao}`)}
        </div>

        <div class="agro-metric-grid">
          <div class="agro-metric-box">
            <span class="agro-metric-box__label">Precipitação</span>
            <span class="agro-metric-box__val">${p.precipitacao_anual_mm[0]}–${p.precipitacao_anual_mm[1]} mm</span>
          </div>
          <div class="agro-metric-box">
            <span class="agro-metric-box__label">Temperatura</span>
            <span class="agro-metric-box__val">${p.temperatura_anual_c[0]}–${p.temperatura_anual_c[1]} °C</span>
          </div>
          <div class="agro-metric-box">
            <span class="agro-metric-box__label">Altitude</span>
            <span class="agro-metric-box__val">${p.altitude_m[0]}–${p.altitude_m[1]} m</span>
          </div>
          <div class="agro-metric-box">
            <span class="agro-metric-box__label">Confiança</span>
            <span class="agro-metric-box__val">${esc(p.confianca)}</span>
          </div>
        </div>

        <div class="ds-jb-inspector__block">
          <span class="ds-jb-inspector__label">Zona Agroecológica</span>
          <p style="margin:0;font-size:12px;color:var(--ds-ink-primary);font-weight:500;">${esc(p.zona_agroecologica)}</p>
        </div>

        <div class="ds-jb-inspector__block">
          <span class="ds-jb-inspector__label">Culturas Predominantes</span>
          <div class="agro-chat-meta-row">
            ${p.culturas_predominantes.map((c) => `<span class="agro-chip-tag">${esc(c)}</span>`).join('')}
          </div>
        </div>

        <p style="margin:0;font-size:10.5px;line-height:1.4;color:var(--ds-ink-muted);">${esc(p.observacao)}</p>

        <button type="button" class="ds-btn ds-btn--filled ds-btn--sm" data-prov-ask-ai style="margin-top:auto;">
          Consultar Gemini sobre ${esc(p.nome)}
        </button>
      `;

      inspectorEl.querySelector('[data-prov-ask-ai]').addEventListener('click', () => {
        jumpToChatWithPrompt(
          `Quais são as principais recomendações agrícolas e culturas adequadas para a província de ${p.nome}?`,
          { provincia: p.nome }
        );
      });

      bindCommonInspectorButtons(() => {
        if (state.starred.territory.has(p.nome)) state.starred.territory.delete(p.nome);
        else state.starred.territory.add(p.nome);
        renderAll();
      });
    }

    function renderLibraryInspector() {
      const d = state.documentos.find((x) => x.id === state.selectedDocId) || state.documentos[0];
      if (!d) {
        inspectorEl.innerHTML = '<p style="font-size:12px;color:var(--ds-ink-muted);">Selecione um documento.</p>';
        return;
      }
      const isStar = state.starred.library.has(d.id);

      inspectorEl.innerHTML = `
        <div class="ds-jb-inspector__head">
          <h3 class="ds-jb-inspector__title">${esc(d.titulo)}</h3>
          <div style="display:inline-flex;align-items:center;gap:2px;">
            <button type="button" class="ds-icon-btn ds-icon-btn--standard ds-icon-btn--xs" data-insp-star aria-label="Favoritar">
              ${isStar ? ICONS.starFill : ICONS.star}
            </button>
            <button type="button" class="ds-icon-btn ds-icon-btn--standard ds-icon-btn--xs ds-jb-inspector__close-mobile" data-insp-close aria-label="Fechar">
              ${ICONS.close}
            </button>
          </div>
        </div>

        <div class="agro-chat-meta-row">
          <span class="agro-chip-tag">${esc(d.area_cientifica)}</span>
          <span class="agro-chip-tag">Confiabilidade: ${esc(d.nivel_confiabilidade)}</span>
          ${d.ano ? `<span class="agro-chip-tag">${esc(d.ano)}</span>` : ''}
        </div>

        <div class="ds-jb-inspector__block">
          <span class="ds-jb-inspector__label">Fonte &amp; Instituição</span>
          <p style="margin:0;font-size:11.5px;color:var(--ds-ink-secondary);">${esc(d.instituicao || d.autor || '—')} · ${esc(d.origem)}</p>
        </div>

        <div class="ds-jb-inspector__block">
          <span class="ds-jb-inspector__label">Excerto / Resumo</span>
          <div class="agro-result-card" style="border-color:var(--ds-border-subtle);font-size:11.5px;line-height:1.5;">
            ${renderMarkdownSimple(d.trecho || 'Sem conteúdo.')}
          </div>
        </div>

        <button type="button" class="ds-btn ds-btn--filled ds-btn--sm" data-doc-ask-ai style="margin-top:auto;">
          Discutir este documento com Gemini
        </button>
      `;

      inspectorEl.querySelector('[data-doc-ask-ai]').addEventListener('click', () => {
        jumpToChatWithPrompt(`Resume os pontos práticos principais de «${d.titulo}» para um produtor em Angola.`);
      });

      bindCommonInspectorButtons(() => {
        if (state.starred.library.has(d.id)) state.starred.library.delete(d.id);
        else state.starred.library.add(d.id);
        renderAll();
      });
    }

    function renderChatInspector() {
      const provObj = state.provincias.find((p) => p.nome === state.chatContext.provincia);
      const mapTitle = provObj
        ? `${provObj.nome} · ${provObj.capital}`
        : 'Angola · 21 Províncias';

      inspectorEl.innerHTML = `
        <div class="ds-jb-inspector__head">
          <h3 class="ds-jb-inspector__title">Sessão AgroIA</h3>
          <button type="button" class="ds-icon-btn ds-icon-btn--standard ds-icon-btn--xs ds-jb-inspector__close-mobile" data-insp-close aria-label="Fechar">
            ${ICONS.close}
          </button>
        </div>

        <div class="ds-jb-map-card">
          ${buildPastelMapSvg(mapTitle)}
        </div>

        <div class="ds-jb-inspector__block">
          <span class="ds-jb-inspector__label">Modelo de Linguagem</span>
          <div class="agro-result-card" style="border-color:var(--ds-border-subtle);">
            <strong style="font-size:12px;">${esc(state.status.provedor)}</strong>
            <span style="font-size:11px;color:var(--ds-ink-muted);">
              ${state.status.llm_configurado ? 'Ligação activa com a API Google Gemini.' : 'Modo offline — defina GEMINI_API_KEY.'}
            </span>
          </div>
        </div>

        <div class="ds-jb-inspector__block">
          <span class="ds-jb-inspector__label">Contexto Activo</span>
          <div class="agro-metric-grid">
            <div class="agro-metric-box">
              <span class="agro-metric-box__label">Província</span>
              <span class="agro-metric-box__val">${esc(state.chatContext.provincia)}</span>
            </div>
            <div class="agro-metric-box">
              <span class="agro-metric-box__label">Cultura</span>
              <span class="agro-metric-box__val">${esc(state.chatContext.cultura)}</span>
            </div>
            <div class="agro-metric-box">
              <span class="agro-metric-box__label">Fase</span>
              <span class="agro-metric-box__val">${esc(state.chatContext.fase)}</span>
            </div>
            <div class="agro-metric-box">
              <span class="agro-metric-box__label">Perfil</span>
              <span class="agro-metric-box__val">${esc(state.chatContext.perfil)}</span>
            </div>
          </div>
        </div>

        <div class="ds-jb-inspector__block" style="margin-top:auto;">
          <span class="ds-jb-inspector__label">Aviso de Rigor</span>
          <p style="margin:0;font-size:11px;line-height:1.45;color:var(--ds-ink-muted);">
            A AgroIA não substitui análises laboratoriais nem técnicos agrários presenciais. Produtos fitofarmacêuticos exigem validação técnica.
          </p>
        </div>
      `;

      bindCommonInspectorButtons();
    }

    function bindCommonInspectorButtons(onStar) {
      if (onStar) {
        inspectorEl.querySelector('[data-insp-star]')?.addEventListener('click', onStar);
      }
      inspectorEl.querySelector('[data-insp-close]')?.addEventListener('click', () => {
        rootEl.classList.remove('is-inspector-open');
      });
    }

    function renderAll() {
      syncNavigationUI();
      if (state.tab === 'calc') renderCalcCanvas();
      else if (state.tab === 'territory') renderTerritoryCanvas();
      else if (state.tab === 'library') renderLibraryCanvas();
      else renderChatCanvas();

      renderInspectorPane();
      global.DSProgress?.refresh?.(rootEl);
    }

    // Eventos globais do shell
    rootEl.querySelector('[data-agro-toggle-rail]').addEventListener('click', () => {
      asideEl.classList.toggle('is-expanded');
    });

    rootEl.querySelector('[data-agro-fab]').addEventListener('click', () => {
      state.tab = 'chat';
      rootEl.classList.remove('is-inspector-open');
      pulseWave();
      renderAll();
      rootEl.querySelector('[data-agro-cinput]')?.focus();
    });

    rootEl.querySelectorAll('[data-agro-nav]').forEach((btn) => {
      btn.addEventListener('click', () => {
        state.tab = btn.dataset.agroNav;
        rootEl.classList.remove('is-inspector-open');
        pulseWave();
        renderAll();
      });
    });

    rootEl.querySelector('[data-agro-scope-group]').addEventListener('ds:change', (e) => {
      state.scopeFilter = e.detail.values[0] || 'all';
      pulseWave();
      renderAll();
    });

    rootEl.querySelector('[data-agro-view-group]').addEventListener('ds:change', (e) => {
      state.viewMode = e.detail.values[0] || 'grid';
      renderAll();
    });

    searchInput.addEventListener('input', () => {
      state.query = searchInput.value;
      searchWrap.classList.toggle('has-value', Boolean(state.query.length));
      if (state.tab === 'library') {
        clearTimeout(searchDebounce);
        searchDebounce = setTimeout(() => fetchLibrary(state.query), 240);
      } else {
        renderAll();
      }
    });

    searchClear.addEventListener('click', () => {
      state.query = '';
      searchInput.value = '';
      searchWrap.classList.remove('has-value');
      if (state.tab === 'library') fetchLibrary('');
      else renderAll();
    });

    rootEl.querySelector('[data-agro-provider-btn]').addEventListener('click', () => {
      toast(`Estado IA: ${state.status.provedor}`);
    });

    // Bootstrap inicial via API
    async function bootstrap() {
      showScrim('A carregar AgroIA Angola...');
      try {
        const [stRes, calcRes, provRes, bibRes] = await Promise.all([
          fetch('/api/status').then((r) => r.json()),
          fetch('/api/calculadoras').then((r) => r.json()),
          fetch('/api/provincias').then((r) => r.json()),
          fetch('/api/biblioteca').then((r) => r.json()),
        ]);

        state.status = stRes;
        state.calculadoras = calcRes.calculadoras || [];
        state.provincias = provRes.provincias || [];
        state.documentos = bibRes.documentos || [];

        if (state.calculadoras.length) state.selectedCalcName = state.calculadoras[0].nome;
        if (state.documentos.length) state.selectedDocId = state.documentos[0].id;

        const badge = rootEl.querySelector('[data-agro-calc-count]');
        if (badge) badge.textContent = String(state.calculadoras.length);

        providerDot.classList.toggle('is-offline', !state.status.llm_configurado);
        providerLabel.textContent = state.status.llm_configurado ? 'Gemini' : 'Offline';
      } catch (err) {
        toast(`Erro ao carregar dados: ${err.message}`, 'error');
      } finally {
        state.loading = false;
        hideScrim();
        renderAll();
      }
    }

    renderAll();
    bootstrap();
  }

  global.AgroIAApp = { mount };
})(window);
