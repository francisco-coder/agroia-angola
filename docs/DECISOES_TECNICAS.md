# Registo de decisões técnicas — AgroIA Angola

| # | Data | Decisão | Motivo | Alternativas consideradas |
|---|------|---------|--------|---------------------------|
| D1 | 2026-12-27 | Começar com **Gradio** para o protótipo | Rápido, funciona em telemóvel/tablet/computador, sem frontend separado | FastAPI + frontend React (mais trabalho inicial) |
| D2 | 2026-12-27 | **Offline-first**: sem chave de API, o sistema não inventa respostas e devolve trechos da biblioteca | Cumpre a regra "não inventar dados científicos" e não exige custos | Modelo local (custo/hardware elevados nesta fase) |
| D3 | 2026-12-27 | Camada de modelo **compatível com OpenAI** (`/chat/completions`) via `urllib` | Permite ligar qualquer fornecedor/modelo aberto servido por API (ex.: Qwen, Gemma) sem alterar o motor | SDKs específicos de fornecedor |
| D4 | 2026-12-27 | **RAG = recuperação + geração com fontes**, não fine-tuning | Regra obrigatória do projecto; fontes rastreáveis e atualizáveis | Fine-tuning (não justificado nesta fase) |
| D5 | 2026-12-27 | Recuperação por **BM25** leve (sem dependências pesadas) | Adequado a um corpus pequeno; interface `pesquisar()` permite trocar por embeddings + FAISS na Fase 3 | FAISS + embeddings desde já (ainda sem corpus que o justifique) |
| D6 | 2026-12-27 | Dados climáticos das províncias marcados `confianca="a_validar"` | Não há fonte oficial validada por província neste momento | Apresentar valores como definitivos (rejeitado) |
| D7 | 2026-12-27 | Quatro níveis de confiança: confirmado / provável / hipótese / insuficiente | Exigência da especificação (secção 7) | Escala numérica (rejeitado: falsa precisão) |
| D8 | 2026-12-27 | Cada cálculo devolve fórmula, substituição, unidades, pressupostos e limitações | Exigência da secção 8; auditabilidade | Devolver apenas o número |
| D9 | 2026-12-27 | Limpeza de correspondências por palavra inteira na deteção de intenção | Corrige falso positivo: "ola" dentro de "Angola" | Correspondência por substring (bug encontrado nos testes) |
| D10 | 2026-12-27 | Divisão territorial segundo a **Lei n.º 14/24** (21 províncias) | Divisão oficial vigente desde 5/09/2024 | Divisão anterior de 18 províncias (obsoleta) |
| D11 | 2026-12-27 | Não apresentar imagens/PDF como funcionais | Multimodalidade é Fase 5; evita afirmar capacidades inexistentes | — |

## Licenças

- Código do projecto: MIT (ficheiro `LICENSE`).
- Modelos: nenhum modelo está incorporado nesta versão. Antes de integrar um modelo, verificar a licença (Qwen e Gemma têm licenças próprias; confirmar termos de utilização comercial).
- Documentos da biblioteca-semente: resumos e referências próprias com fonte indicada; não são cópias de publicações protegidas.
| D12 | 2026-12-27 | Candidato principal **Qwen3-8B** (Apache 2.0), comparador **Gemma 4 E4B** (Apache 2.0); excluídos Qwen2.5-3B (não comercial) e Qwen2.5-72B (licença custom) | Licenças verificadas na API do Hugging Face; português declarado no Qwen3 | Gemma 3 (termos com restrições e aceitação manual) |
| D13 | 2026-12-27 | Avaliação de conduta por critérios automáticos (`avaliacao/`) antes de qualquer afirmação de qualidade | Regra 2 e 12 do projecto: não afirmar validação sem avaliação documentada | Avaliação só manual (lenta e não repetível) |
