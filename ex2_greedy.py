import itertools
import time
from typing import Dict, List, Tuple

# Dados do problema ─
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


# Busca exaustiva 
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


#  Implementação 
def greedy_knapsack(
    tarefas: List[Dict],
    capacidade: int,
) -> Tuple[List[int], int]:

    n = len(tarefas)
    individuo = [0] * n
    capacidade_restante = capacidade

    indices = sorted(
        range(n),
        key=lambda i: tarefas[i]["valor"] / tarefas[i]["custo"],
        reverse=True,
    )

    for i in indices:
        if tarefas[i]["custo"] <= capacidade_restante:
            individuo[i] = 1
            capacidade_restante -= tarefas[i]["custo"]

    valor_total = sum(tarefas[i]["valor"] for i in range(n) if individuo[i] == 1)
    return individuo, valor_total


# Utilitários de exibição 
def exibir_resultado(
    label: str,
    individuo: List[int],
    valor: int,
    tarefas: List[Dict],
) -> None:
    selecionadas = [tarefas[i]["nome"] for i, b in enumerate(individuo) if b]
    custo = sum(individuo[i] * tarefas[i]["custo"] for i in range(len(tarefas)))
    print(f"\n  [{label}]")
    print(f"    Valor : {valor} ROI  |  Custo : {custo} SP")
    print(f"    Tarefas ({len(selecionadas)}): {', '.join(selecionadas)}")


def comparar(tarefas: List[Dict], capacidade: int) -> None:

    subset = tarefas[:6]
    print(f"\n  Comparando para as primeiras {len(subset)} tarefas "
          f"(2^{len(subset)} = {2**len(subset)} combinações):\n")

    t0 = time.perf_counter()
    ind_bf, val_bf = busca_exaustiva(subset, capacidade)
    t_bf = (time.perf_counter() - t0) * 1000

    t0 = time.perf_counter()
    ind_gr, val_gr = greedy_knapsack(subset, capacidade)
    t_gr = (time.perf_counter() - t0) * 1000

    exibir_resultado("Brute Force", ind_bf, val_bf, subset)
    print(f"    Tempo : {t_bf:.3f} ms")

    exibir_resultado("Greedy    ", ind_gr, val_gr, subset)
    print(f"    Tempo : {t_gr:.3f} ms")

    gap = val_bf - val_gr
    print(f"\n  Gap de qualidade (BF - Greedy) : {gap} ROI "
          f"({'Greedy achou o ótimo!' if gap == 0 else 'Greedy perdeu valor'})")


# Execução principal
if __name__ == "__main__":
    print("=" * 60)
    print("  Ex 2 — Heurística Gulosa (Greedy)")
    print("=" * 60)

    individuo, valor = greedy_knapsack(TAREFAS, CAPACIDADE)
    exibir_resultado("Greedy — 10 tarefas completas", individuo, valor, TAREFAS)

    # Verificações básicas 
    custo = sum(individuo[i] * TAREFAS[i]["custo"] for i in range(len(TAREFAS)))
    assert custo <= CAPACIDADE, " Capacidade estourada!"
    assert valor > 0,           " Valor deve ser positivo!"
    print("\n Ex 2 OK")

    #  Comparação Greedy vs Brute Force 
    print("\n" + "=" * 60)
    print("  Comparação automática: Greedy vs Brute Force")
    print("=" * 60)
    comparar(TAREFAS, CAPACIDADE)

    # DESAFIO: instância onde Greedy falha
    print("\n" + "=" * 60)
    print("  DESAFIO: instância onde Greedy falha")
    print("=" * 60)
   
    instancia_falha = [
        {"nome": "A", "custo": 6,  "valor": 9},   # ROI = 1.50  <-Greedy escolhe
        {"nome": "B", "custo": 5,  "valor": 7},   # ROI = 1.40
        {"nome": "C", "custo": 5,  "valor": 7},   # ROI = 1.40
    ]
    cap_falha = 10
    _, vg = greedy_knapsack(instancia_falha, cap_falha)
    _, vb = busca_exaustiva(instancia_falha, cap_falha)
    print(f"\n  Capacidade = {cap_falha}")
    print(f"  Greedy valor    : {vg}")
    print(f"  Brute Force valor: {vb}")
    if vb > vg:
        print("Greedy falhou — perdeu valor ao escolher A em vez de B+C!")
    else:
        print("Greedy achou o ótimo nessa instância.")
    print()