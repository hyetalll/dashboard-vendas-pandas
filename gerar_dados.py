"""Gera os arquivos CSV de exemplo usados pela dashboard (dados fictícios).

Rode uma vez:  python gerar_dados.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
pasta = Path(__file__).parent / "dados"
pasta.mkdir(exist_ok=True)

# ---------- produtos.csv ----------
catalogo = {
    "Eletrônicos": [("Fone Bluetooth", 189.9), ("Smartwatch", 459.0), ("Caixa de Som", 249.9),
                    ("Carregador Turbo", 89.9), ("Mouse sem Fio", 119.9)],
    "Casa": [("Jogo de Panelas", 329.0), ("Luminária LED", 99.9), ("Cafeteira", 279.0),
             ("Organizador", 59.9)],
    "Moda": [("Tênis Casual", 299.9), ("Mochila", 179.9), ("Óculos de Sol", 149.9),
             ("Relógio Clássico", 389.0)],
    "Esporte": [("Garrafa Térmica", 79.9), ("Tapete de Yoga", 129.9), ("Halteres 5kg", 159.9)],
    "Beleza": [("Kit Skincare", 199.9), ("Perfume 100ml", 349.0), ("Secador de Cabelo", 219.9),
               ("Escova Alisadora", 169.9)],
}
linhas = []
i = 1
for categoria, itens in catalogo.items():
    for nome, preco in itens:
        linhas.append({"id_produto": f"P{i:03d}", "produto": nome,
                       "categoria": categoria, "preco_unitario": preco})
        i += 1
produtos = pd.DataFrame(linhas)
produtos.to_csv(pasta / "produtos.csv", index=False)

# ---------- clientes.csv ----------
estados = {
    "Sudeste": ["SP", "RJ", "MG", "ES"],
    "Sul": ["PR", "SC", "RS"],
    "Nordeste": ["BA", "PE", "CE", "MA", "PB", "RN"],
    "Centro-Oeste": ["DF", "GO", "MT", "MS"],
    "Norte": ["PA", "AM", "TO", "RO"],
}
peso_regiao = {"Sudeste": 0.45, "Sul": 0.17, "Nordeste": 0.22, "Centro-Oeste": 0.09, "Norte": 0.07}
n_clientes = 400
regioes = rng.choice(list(peso_regiao), size=n_clientes, p=list(peso_regiao.values()))
clientes = pd.DataFrame({
    "id_cliente": [f"C{k:04d}" for k in range(1, n_clientes + 1)],
    "regiao": regioes,
    "uf": [rng.choice(estados[r]) for r in regioes],
    "tipo_cliente": rng.choice(["Novo", "Recorrente"], size=n_clientes, p=[0.4, 0.6]),
})
clientes.to_csv(pasta / "clientes.csv", index=False)

# ---------- vendas.csv ----------
datas = pd.date_range("2025-01-01", "2026-11-30", freq="D")
# tendência de crescimento + sazonalidade (pico em novembro/dezembro)
base = np.linspace(4, 8, len(datas))
sazonal = 1 + 0.6 * np.isin(datas.month, [11, 12]) + 0.15 * (datas.day_of_week >= 5)
pedidos_por_dia = rng.poisson(base * sazonal)

peso_cat = {"Eletrônicos": 1.5, "Casa": 1.0, "Moda": 1.2, "Esporte": 0.7, "Beleza": 1.0}
p_prod = produtos["categoria"].map(peso_cat).to_numpy()
p_prod = p_prod / p_prod.sum()

registros = []
pid = 1
for dia, n in zip(datas, pedidos_por_dia):
    for _ in range(n):
        registros.append({
            "id_pedido": pid,
            "data": dia.date().isoformat(),
            "id_cliente": rng.choice(clientes["id_cliente"]),
            "id_produto": rng.choice(produtos["id_produto"], p=p_prod),
            "quantidade": int(rng.choice([1, 1, 1, 2, 2, 3, 4])),
            "desconto_pct": float(rng.choice([0, 0, 0, 5, 10, 15])),
            "canal": rng.choice(["Site", "App", "Marketplace"], p=[0.5, 0.3, 0.2]),
        })
        pid += 1
vendas = pd.DataFrame(registros)
vendas.to_csv(pasta / "vendas.csv", index=False)

print(f"produtos: {len(produtos)} | clientes: {len(clientes)} | vendas: {len(vendas)}")
