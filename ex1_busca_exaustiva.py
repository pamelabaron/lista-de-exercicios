
import itertools
import time
from typing import Dict, List, Tuple

# Dados do problema
TAREFAS = [
    {"nome": "Auth OAuth2",          "custo": 8,  "valor": 40},
    {"nome": "Dashboard métricas",   "custo": 13, "valor": 55},
    {"nome": "Exportar CSV",         "custo": 5,  "valor": 20},
    {"nome": "Refactor serviço X",   "custo": 20, "valor": 35},
    {"nome": "API notificações",     "custo": 10, "valor": 60},
    {"nome": "Upgrade deps",         "custo": 3,  "valor": 15},
    {"nome": "Testes E2E checkout",  "custo": 8,  "valor": 50},
    {"nome": "Rate limiting",        "custo": 6,  "valor": 45},
    {"nome": "Docs OpenAPI",         "custo": 4,  "valor": 25},
    {"nome": "Cache Redis",          "custo": 12, "valor": 70},
]

CAPACIDADE = 40


# Implementação 
def busca_exaustiva(
    tarefas: List[Dict],
    capacidade: int,
) -> Tuple[List[int], int]:

    n = len(tarefas)
    melhor_individuo = [0] * n
    melhor_valor = 0

    # itertools.product([0,1], repeat=n) gera todas as 2^n combinações binárias
    for combo in itertools.product([0, 1], repeat=n):
        custo_total = sum(combo[i] * tarefas[i]["custo"] for i in range(n))
        valor_total = sum(combo[i] * tarefas[i]["valor"] for i in range(n))

        if custo_total <= capacidade and valor_total > melhor_valor:
            melhor_valor = valor_total
            melhor_individuo = list(combo)

    return melhor_individuo, melhor_valor


# Utilitário de exibição
def exibir_resultado(individuo: List[int], valor: int, tarefas: List[Dict]) -> None:
    tarefas_selecionadas = [tarefas[i]["nome"] for i, bit in enumerate(individuo) if bit]
    custo_total = sum(individuo[i] * tarefas[i]["custo"] for i in range(len(tarefas)))
    print(f"\n  Valor total  : {valor} ROI")
    print(f"  Custo total  : {custo_total} SP")
    print(f"  Tarefas ({len(tarefas_selecionadas)}) :")
    for t in tarefas_selecionadas:
        print(f"    • {t}")


# Execução principal 
if __name__ == "__main__":
    print("=" * 60)
    print("  Ex 1 — Busca Exaustiva (Brute Force)")
    print("=" * 60)
    print(f"\n  n = {len(TAREFAS)} tarefas  →  2^n = {2**len(TAREFAS):,} combinações")

    t0 = time.perf_counter()
    individuo, valor = busca_exaustiva(TAREFAS, CAPACIDADE)
    elapsed = (time.perf_counter() - t0) * 1000

    exibir_resultado(individuo, valor, TAREFAS)
    print(f"\n  Tempo de execução: {elapsed:.2f} ms")

    # Verificação
    custo = sum(individuo[i] * TAREFAS[i]["custo"] for i in range(len(TAREFAS)))
    assert custo <= CAPACIDADE,       "Capacidade estourada!"
    assert valor > 0,                 "Valor deve ser positivo!"
    assert valor == 250, f" Valor esperado 250, obtido {valor}"
    print("\n  Ex 1 OK\n")

    # DESAFIO: teste com n=20
    print("-" * 60)
    print("  DESAFIO: executando com 20 tarefas")
    import random
    random.seed(42)
    tarefas20 = TAREFAS + [
        {"nome": f"Tarefa extra {i}", "custo": random.randint(1, 10), "valor": random.randint(5, 50)}
        for i in range(10)
    ]
    print(f"  2^20 = {2**20:,} combinações")
    t0 = time.perf_counter()
    _, v20 = busca_exaustiva(tarefas20, CAPACIDADE)
    print(f"  Concluído em {(time.perf_counter()-t0)*1000:.0f} ms  |  valor = {v20}")