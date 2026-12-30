# AgroIA Angola

Plataforma de inteligência artificial para agricultura, agronomia e agronegócio em Angola.
*Inteligência Artificial ao Serviço da Agricultura Angolana.*

> **Estado: protótipo v0.1 (Fase 1 — Fundação tecnológica).**
> Ainda não inclui um modelo de linguagem integrado nem análise de imagens.

## O que funciona hoje

- **Assistente** com contexto de sessão (província, cultura, fase fenológica, perfil) e raciocínio estruturado em 12 passos, com perguntas de esclarecimento.
- **Ferramentas de cálculo** (14): densidade de plantação, sementes, germinação, necessidade de nutrientes, adubo, calagem, evapotranspiração, necessidade de rega, balanço hídrico, produtividade, perdas pós-colheita, margem bruta, ponto de equilíbrio e conversão de unidades. Cada resultado mostra fórmula, substituição, pressupostos e limitações.
- **Território**: as 21 províncias (Lei n.º 14/24). Os dados climáticos são **estimativas a validar**.
- **Biblioteca**: pesquisa BM25 sobre documentos-semente com fonte e nível de confiabilidade.
- **Interface Gradio** com separadores Assistente, Ferramentas de Cálculo, Território, Biblioteca e Sobre.

## O que ainda não funciona (e não é afirmado como funcional)

- Respostas geradas por modelo de linguagem: só com `AGROIA_LLM_API_KEY` configurada (ver abaixo). Sem chave, o assistente devolve trechos da biblioteca e indica a limitação.
- RAG com embeddings e FAISS (Fase 3).
- Análise de fotografias e documentos (Fase 5).
- Autenticação, perfis e monitorização de produção (Fases 6–7).

## Princípios

1. Nunca generalizar recomendações para todo o território; pedir a localização da exploração.
2. Não inventar calendários agrícolas nem características de solos sem fonte.
3. Distinguir diagnóstico confirmado, provável, hipótese e informação insuficiente.
4. Análise de imagens apenas com probabilidades, nunca diagnóstico definitivo.
5. Não substitui análises laboratoriais, técnicos agrários nem avaliações presenciais.

## Instalação e execução

```bash
python -m venv .venv && source .venv/bin/activate
make install-dev        # ou: pip install -e ".[dev]"
make test               # executa a suíte pytest
make ui                 # arranca a interface em http://localhost:7860
```

### Configuração (variáveis de ambiente, nunca no código)

| Variável | Função | Por omissão |
|----------|--------|-------------|
| `AGROIA_LLM_PROVIDER` | `offline` ou `api` | `offline` |
| `AGROIA_LLM_BASE_URL` | URL compatível com OpenAI | — |
| `AGROIA_LLM_API_KEY` | Chave da API (segredo) | — |
| `AGROIA_LLM_MODEL` | Nome do modelo | — |
| `AGROIA_LLM_TIMEOUT_S` | Tempo máximo do pedido | `60` |
| `AGROIA_UI_HOST` / `AGROIA_UI_PORT` | Endereço da interface | `0.0.0.0` / `7860` |

Ficheiros `.env`, chaves e credenciais estão excluídos pelo `.gitignore`.

## Estrutura

```
agroia/
  config.py          definições (variáveis de ambiente)
  models/            esquemas Pydantic e provedores de modelo
  territory/         base territorial das 21 províncias
  calc/              ferramentas de cálculo agronómico (testadas)
  knowledge/         biblioteca e recuperação BM25
  core/              sessões, raciocínio e motor principal
  ui/                interface Gradio
tests/               testes pytest
docs/                decisões técnicas e planos
```

## Testes

`make test` executa testes unitários e de integração leve de cálculos, território, conhecimento, raciocínio e motor. Os testes de cálculo verificam valores conhecidos calculados à mão.

## Licença

MIT — ver `LICENSE`.
