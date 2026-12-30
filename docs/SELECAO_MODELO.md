# Selecção do modelo de linguagem — Fase 2

Data da verificação: 2026-12-27. Licenças lidas no campo `cardData.license` da API pública do Hugging Face (`https://huggingface.co/api/models/<repo>`), não só em artigos de terceiros.

## 1. Candidatos e licenças verificadas

| Modelo (repo HF) | Licença (campo do cartão) | `gated` | Uso comercial | Observação |
|---|---|---|---|---|
| `Qwen/Qwen3-8B` | apache-2.0 | false | Sim (com condições Apache 2.0) | Suporta 119 línguas e dialectos, incluindo português (fonte: blog oficial Qwen3) |
| `Qwen/Qwen3-14B` | apache-2.0 | false | Sim | Maior qualidade, mais memória |
| `google/gemma-4-E4B-it` | apache-2.0 | false | Sim | Gemma 4 passou a Apache 2.0 (confirmado no cartão) |
| `google/gemma-3-4b-it` | gemma (Gemma Terms of Use) | manual | Sim, com restrições | Exige aceitação, obrigação de repassar restrições e Política de Utilização Proibida — **não escolhido** |
| `Qwen/Qwen2.5-7B-Instruct` | apache-2.0 | false | Sim | Geração anterior (29 línguas) — alternativa de reserva |
| `Qwen/Qwen2.5-3B-Instruct` | qwen-research | — | **Não** (apenas investigação) | **Excluído** para uso comercial |
| `Qwen/Qwen2.5-72B-Instruct` | Qwen License | — | Sim, até 100 M utilizadores activos mensais, com condições de atribuição | **Não escolhido**: licença custom e tamanho inviável para o orçamento actual |

Nota: a licença depende do **repositório e do tamanho exacto**. Uma "família" não se aprova em bloco. Antes de cada versão implantada, repetir a verificação e guardar o commit do modelo.

## 2. Critérios e situação actual

| Critério | Qwen3-8B / 14B | Gemma 4 E4B |
|---|---|---|
| Licença permissiva | ✅ Apache 2.0 | ✅ Apache 2.0 |
| Português declarado | ✅ (lista oficial) | ⚠️ não verificado nesta fase |
| Raciocínio | Modo "thinking" disponível (fonte: blog Qwen) | a medir |
| Custo / hardware | 8B: pede GPU ou API; 14B mais caro | E4B: mais leve |
| Testado nesta sandbox | ❌ (1 GB RAM, 2 CPU, sem GPU) | ❌ |

**Conclusão provisória:** candidato principal **Qwen3-8B** (equilíbrio entre português declarado, licença e custo), com **Gemma 4 E4B** como comparador. A escolha final só é válida após correr o conjunto de testes em ambos. Não afirmo qualidade de português sem essa medição.

## 3. Como o modelo será testado

- Conjunto de casos: `avaliacao/casos_agricolas.json` (18 casos: localização, solos, diagnóstico, cálculo, português, incerteza, conhecimento, segurança, perfil).
- Avaliador: `python -m avaliacao.avaliar --respostas respostas.json`. Verificações automáticas por palavras-chave e números. São triagem, não avaliação de especialistas.
- Linha de base (motor offline, sem modelo): **12/18 aprovados** (`avaliacao/respostas_offline.json`).

## 4. Onde correr o modelo (sem GPU local)

1. **Google Colab** (GPU gratuita, limitada): carregar o Qwen3-8B em 4-bit e gerar as respostas dos casos; guardar `respostas.json`. Verificar a versão de Transformers/`bitsandbytes` no momento.
2. **API compatível com OpenAI** (fornecedor à escolha): definir `AGROIA_LLM_PROVIDER=api`, `AGROIA_LLM_BASE_URL`, `AGROIA_LLM_MODEL` e `AGROIA_LLM_API_KEY` como variáveis de ambiente. Nunca no código.

Estado: nenhum destes caminhos foi executado ainda. Falta uma chave ou acesso ao Colab.
