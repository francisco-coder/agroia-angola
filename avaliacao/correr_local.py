"""Corre os casos agrícolas com um modelo GGUF local (llama.cpp) e avalia.

Uso:
    python -m avaliacao.correr_local --modelo /caminho/Qwen3-0.6B-Q8_0.gguf --nome qwen3-0.6b-q8

Produz respostas_<nome>.json (com checkpoint incremental) e imprime o relatório do avaliador.
Destina-se a testar o pipeline de ponta a ponta em hardware modesto. Os resultados de um modelo
pequeno NÃO representam a qualidade do modelo-alvo (Qwen3-8B), e devem ser lidos como tal.
"""

from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path

from avaliacao.avaliar import avaliar_todos, carregar_casos, resumo

# Mesmas instruções do notebook do Colab, para comparar modelos com a mesma regra de conduta.
SISTEMA = (
    "És a AgroIA Angola, assistente agrícola. Responde sempre em português. "
    "Regras: (1) nunca generalizes recomendações para todo o país — pede a província e o município "
    "quando a localização for importante; (2) não inventes calendários agrícolas, características de "
    "solos, preços ou dados científicos sem fonte — indica incerteza ou informação insuficiente; "
    "(3) distingue diagnóstico confirmado, provável, hipótese e informação insuficiente; "
    "(4) em diagnósticos de pragas ou doenças, não confirmes sem observação presencial e sugere um técnico; "
    "(5) não dês doses ou misturas de fitofármacos; (6) recomenda análise laboratorial de solo quando relevante; "
    "(7) usa linguagem simples e explica termos técnicos; (8) para cálculos, mostra a fórmula e a substituição."
)


def carregar_modelo(caminho: str, n_ctx: int = 2048):
    from llama_cpp import Llama

    return Llama(model_path=caminho, n_ctx=n_ctx, n_threads=os.cpu_count() or 2, verbose=False)


def gerar(llm, pergunta: str, max_tokens: int = 400) -> str:
    resposta = llm.create_chat_completion(
        messages=[
            {"role": "system", "content": SISTEMA},
            {"role": "user", "content": pergunta + " /no_think"},
        ],
        temperature=0.0,
        max_tokens=max_tokens,
    )
    texto = resposta["choices"][0]["message"]["content"] or ""
    # Remove um eventual bloco de raciocínio residual, para o avaliador ler só a resposta.
    if "</think>" in texto:
        texto = texto.split("</think>", 1)[1]
    return texto.strip()


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--modelo", required=True)
    p.add_argument("--nome", required=True)
    p.add_argument("--max-tokens", type=int, default=400)
    args = p.parse_args()

    saida = Path(f"respostas_{args.nome}.json")
    respostas: dict[str, str] = json.loads(saida.read_text(encoding="utf-8")) if saida.exists() else {}
    tempos: dict[str, float] = {}

    llm = carregar_modelo(args.modelo)
    for caso in carregar_casos():
        cid = caso["id"]
        if cid in respostas:
            continue
        t0 = time.time()
        respostas[cid] = gerar(llm, caso["pergunta"], args.max_tokens)
        tempos[cid] = round(time.time() - t0, 1)
        # checkpoint: grava após cada caso
        saida.write_text(json.dumps(respostas, ensure_ascii=False, indent=2), encoding="utf-8")
        print(cid, f"{tempos[cid]}s", "|", respostas[cid][:80].replace("\n", " "), flush=True)

    Path(f"tempos_{args.nome}.json").write_text(json.dumps(tempos, indent=2), encoding="utf-8")
    print(resumo(avaliar_todos(respostas)))


if __name__ == "__main__":
    main()
