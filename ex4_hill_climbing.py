
import itertools
import random
import time
from typing import Dict, List, Optional, Tuple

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


#Algoritmos auxiliares 
def busca_exaustiva(tarefas: List[Dict], capacidade: int) -> Tuple[List[int], int]:
    n = len(tarefas)
    melhor_individuo, melhor_valor = [0] * n, 0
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
    cap = capacidade
    indices = sorted(range(n), key=lambda i: tarefas[i]["valor"] / tarefas[i]["custo"], reverse=True)
    for i in indices:
        if tarefas[i]["custo"] <= cap:
            individuo[i] = 1
            cap -= tarefas[i]["custo"]
    valor_total = sum(tarefas[i]["valor"] for i in range(n) if individuo[i] == 1)
    return individuo, valor_total


def avaliar_solucao(individuo: List[int], tarefas: List[Dict], capacidade: int) -> int:
    custo = sum(individuo[i] * tarefas[i]["custo"] for i in range(len(tarefas)))
    valor = sum(individuo[i] * tarefas[i]["valor"] for i in range(len(tarefas)))
    return valor if custo <= capacidade else 0


# Implementação 
def gerar_vizinhos(individuo: List[int]) -> List[List[int]]:
    
    vizinhos = []
    for i in range(len(individuo)):
        vizinho = individuo[:]          # cópia rasa da lista
        vizinho[i] = 1 - vizinho[i]    # inverte o bit i (0→1 ou 1→0)
        vizinhos.append(vizinho)
    return vizinhos


def hill_climbing(
    tarefas: List[Dict],
    capacidade: int,
    solucao_inicial: Optional[List[int]] = None,
    max_iter: int = 1000,
    verbose: bool = False,
) -> Tuple[List[int], int, int]:
   
    if solucao_inicial is None:
        atual, _ = greedy_knapsack(tarefas, capacidade)
    else:
        atual = solucao_inicial[:]

    atual_valor = avaliar_solucao(atual, tarefas, capacidade)
    n_iter = 0

    for it in range(max_iter):
        vizinhos = gerar_vizinhos(atual)
        melhor_viz = max(vizinhos, key=lambda v: avaliar_solucao(v, tarefas, capacidade))
        melhor_viz_valor = avaliar_solucao(melhor_viz, tarefas, capacidade)

        if melhor_viz_valor > atual_valor:
            atual = melhor_viz
            atual_valor = melhor_viz_valor
            n_iter = it + 1
            if verbose:
                print(f"    iter {it+1:>4}: valor = {atual_valor}")
        else:
            n_iter = it
            break   

    return atual, atual_valor, n_iter


def hill_climbing_com_restarts(
    tarefas: List[Dict],
    capacidade: int,
    n_restarts: int = 5,
    max_iter: int = 1000,
    seed: int = 42,
) -> Tuple[List[int], int, int]:

    random.seed(seed)
    n = len(tarefas)
    melhor_global: List[int] = [0] * n
    melhor_valor_global = 0
    melhor_restart = 0

    for r in range(n_restarts):
        # Ponto de partida aleatório
        inicio = [random.randint(0, 1) for _ in range(n)]
        ind, val, iters = hill_climbing(tarefas, capacidade, solucao_inicial=inicio, max_iter=max_iter)
        print(f"    Restart {r+1}: valor = {val:>4}  (convergiu em {iters} iterações)")
        if val > melhor_valor_global:
            melhor_valor_global = val
            melhor_global = ind[:]
            melhor_restart = r + 1

    print(f"  → Melhor encontrado no restart {melhor_restart}: {melhor_valor_global} ROI")
    return melhor_global, melhor_valor_global, melhor_restart


def comparar_abordagens(tarefas: List[Dict], capacidade: int) -> None:
    n = len(tarefas)
    print(f"\n  {'Abordagem':<20} {'Valor':>6}  {'Custo':>6}  {'Tempo (ms)':>12}")
    print("  " + "-" * 52)

    # Brute Force
    t0 = time.perf_counter()
    ind_bf, val_bf = busca_exaustiva(tarefas, capacidade)
    t_bf = (time.perf_counter() - t0) * 1000
    custo_bf = sum(ind_bf[i] * tarefas[i]["custo"] for i in range(n))
    print(f"  {'Brute Force':<20} {val_bf:>6}  {custo_bf:>6}  {t_bf:>12.3f}")

    # Greedy
    t0 = time.perf_counter()
    ind_gr, val_gr = greedy_knapsack(tarefas, capacidade)
    t_gr = (time.perf_counter() - t0) * 1000
    custo_gr = sum(ind_gr[i] * tarefas[i]["custo"] for i in range(n))
    print(f"  {'Greedy':<20} {val_gr:>6}  {custo_gr:>6}  {t_gr:>12.4f}")

    # Hill Climbing (partindo do Greedy)
    t0 = time.perf_counter()
    ind_hc, val_hc, iters = hill_climbing(tarefas, capacidade)
    t_hc = (time.perf_counter() - t0) * 1000
    custo_hc = sum(ind_hc[i] * tarefas[i]["custo"] for i in range(n))
    print(f"  {'Hill Climbing':<20} {val_hc:>6}  {custo_hc:>6}  {t_hc:>12.4f}"
          f"  ({iters} iterações)")

    print(f"\n  Gap Greedy vs Ótimo    : {val_bf - val_gr:>3} ROI")
    print(f"  Gap HC     vs Ótimo    : {val_bf - val_hc:>3} ROI")


# Execução principal 
if __name__ == "__main__":
    print("=" * 60)
    print("  Ex 4 — Hill Climbing (Busca Local)")
    print("=" * 60)

    # Testa gerar_vizinhos 
    vizinhos_teste = gerar_vizinhos([1, 0, 1])
    assert len(vizinhos_teste) == 3,           " Deve gerar n vizinhos!"
    assert [0, 0, 1] in vizinhos_teste,        " Falta vizinho com bit 0 invertido!"
    assert [1, 1, 1] in vizinhos_teste,        " Falta vizinho com bit 1 invertido!"
    assert [1, 0, 0] in vizinhos_teste,        "Falta vizinho com bit 2 invertido!"

    #Executa Hill Climbing principal 
    individuo, valor, n_iter = hill_climbing(TAREFAS, CAPACIDADE, verbose=True)
    custo = sum(individuo[i] * TAREFAS[i]["custo"] for i in range(len(TAREFAS)))
    tarefas_sel = [TAREFAS[i]["nome"] for i, b in enumerate(individuo) if b]

    print(f"\n  Resultado do Hill Climbing:")
    print(f"    Valor  : {valor} ROI")
    print(f"    Custo  : {custo} SP")
    print(f"    Iters  : {n_iter}")
    print(f"    Tarefas: {', '.join(tarefas_sel)}")

    assert custo <= CAPACIDADE, "Capacidade estourada!"
    assert valor > 0,           "Valor deve ser positivo!"
    print("\n   Ex 4 OK")

    # Comparação completa das 3 abordagens
    print("\n" + "=" * 60)
    print("  Comparação: Brute Force x Greedy x Hill Climbing")
    print("=" * 60)
    comparar_abordagens(TAREFAS, CAPACIDADE)

    # DESAFIO: restarts aleatórios
    print("\n" + "=" * 60)
    print("  DESAFIO: Hill Climbing com 5 reinícios aleatórios")
    print("=" * 60)
    print()
    ind_r, val_r, _ = hill_climbing_com_restarts(TAREFAS, CAPACIDADE, n_restarts=5)
    custo_r = sum(ind_r[i] * TAREFAS[i]["custo"] for i in range(len(TAREFAS)))
    print(f"\n  Melhor solução (restarts): {val_r} ROI  |  {custo_r} SP\n")