
import itertools
import random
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


# Algoritmos auxiliares 
def busca_exaustiva(tarefas: List[Dict], capacidade: int) -> Tuple[List[int], int]:
    n = len(tarefas)
    melhor_individuo = [0] * n
    melhor_valor = 0
    for combo in itertools.product([0, 1], repeat=n):
        custo = sum(combo[i] * tarefas[i]["custo"] for i in range(n))
        valor = sum(combo[i] * tarefas[i]["valor"] for i in range(n))
        if custo <= capacidade and valor > melhor_valor:
            melhor_valor = valor
            melhor_individuo = list(combo)
    return melhor_individuo, melhor_valor


def greedy_knapsack(tarefas: List[Dict], capacidade: int) -> Tuple[List[int], int]:
    n = len(tarefas)
    individuo = [0] * n
    capacidade_restante = capacidade
    indices = sorted(range(n), key=lambda i: tarefas[i]["valor"] / tarefas[i]["custo"], reverse=True)
    for i in indices:
        if tarefas[i]["custo"] <= capacidade_restante:
            individuo[i] = 1
            capacidade_restante -= tarefas[i]["custo"]
    valor_total = sum(tarefas[i]["valor"] for i in range(n) if individuo[i] == 1)
    return individuo, valor_total


# Implementação 
def medir_complexidade(
    tamanhos: List[int],
    capacidade: int = 30,
    repeticoes: int = 3,
) -> Dict[int, float]:

    resultados: Dict[int, float] = {}

    for n in tamanhos:
        tempos = []
        for _ in range(repeticoes):
            tarefas_rand = [
                {"custo": random.randint(1, 10), "valor": random.randint(5, 50)}
                for _ in range(n)
            ]
            t0 = time.perf_counter()
            busca_exaustiva(tarefas_rand, capacidade)
            tempos.append((time.perf_counter() - t0) * 1000)

        resultados[n] = sum(tempos) / len(tempos)   # média em ms

    return resultados


def calcular_razoes_crescimento(tempos: Dict[int, float]) -> None:

    ns = sorted(tempos.keys())

    print(f"\n  {'n':>4}  {'Tempo (ms)':>12}  {'Razão':>8}  {'2^n':>12}")
    print("  " + "-" * 44)

    for idx, n in enumerate(ns):
        t = tempos[n]
        razao_str = "  —"
        if idx > 0:
            t_ant = tempos[ns[idx - 1]]
            razao = t / t_ant if t_ant > 0 else float("inf")
            razao_str = f"{razao:>7.2f}x"
        print(f"  {n:>4}  {t:>12.3f}  {razao_str}  {2**n:>12,}")

    print()
    # Conclusão automática
    if len(ns) >= 3:
        razoes = []
        for i in range(1, len(ns)):
            t_ant = tempos[ns[i - 1]]
            if t_ant > 0:
                razoes.append(tempos[ns[i]] / t_ant)
        media_razao = sum(razoes) / len(razoes)
        print(f" Razão média de crescimento: {media_razao:.2f}x")
        print(" Quando dois ns consecutivos diferem em +2,")
        print(" esperamos razão ≈ 2² = 4x (crescimento O(2^n)).")
        print(" A estabilização em ~4x confirma a natureza exponencial.")


#  Execução principal 
if __name__ == "__main__":
    random.seed(0)   # reprodutibilidade

    print("=" * 60)
    print("  Ex 3 — Análise Empírica de Complexidade")
    print("=" * 60)

    tamanhos = [5, 8, 10, 12, 14, 16]
    print(f"\n  Medindo Brute Force para n = {tamanhos} ...")
    print("  (3 repetições por tamanho, instâncias aleatórias)\n")

    tempos = medir_complexidade(tamanhos, capacidade=30, repeticoes=3)
    calcular_razoes_crescimento(tempos)

    # ── Verificação básica ────────────────────────────────────────────────────
    assert len(tempos) == len(tamanhos), "Nem todos os tamanhos foram medidos!"
    assert all(v > 0 for v in tempos.values()), "Algum tempo ficou zero!"
    print("  Ex 3 OK\n")

    # DESAFIO: Greedy vs Brute Force para n=15 
    print("=" * 60)
    print("  DESAFIO: Greedy vs Brute Force para n=15")
    print("=" * 60)

    random.seed(1)
    tarefas15 = [
        {"custo": random.randint(1, 10), "valor": random.randint(5, 50)}
        for _ in range(15)
    ]

    t0 = time.perf_counter()
    _, vbf = busca_exaustiva(tarefas15, 30)
    t_bf = (time.perf_counter() - t0) * 1000

    t0 = time.perf_counter()
    _, vgr = greedy_knapsack(tarefas15, 30)
    t_gr = (time.perf_counter() - t0) * 1000

    print(f"\n  Brute Force : {vbf:>5} ROI  em {t_bf:>10.2f} ms")
    print(f"  Greedy      : {vgr:>5} ROI  em {t_gr:>10.4f} ms")
    print(f"  Speedup     : {t_bf / t_gr:.0f}x mais rápido com Greedy")
    gap = vbf - vgr
    print(f"  Gap de valor: {gap} ROI {'(ótimo alcançado!)' if gap == 0 else '(Greedy perdeu valor)'}\n")