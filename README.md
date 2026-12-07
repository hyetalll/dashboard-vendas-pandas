# Dashboard de Vendas — Pandas + CSV + Streamlit

Dashboard interativa que lê três arquivos CSV com **Pandas**, junta as tabelas e mostra indicadores,
gráficos e tabelas com **Streamlit**. A pesquisa sobre Pandas e leitura de CSV está em [PESQUISA.md](PESQUISA.md).

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `app.py` | A dashboard (Streamlit + Pandas + Plotly) |
| `dados/vendas.csv` | 4.682 pedidos de jan/2025 a nov/2026 |
| `dados/produtos.csv` | 20 produtos em 5 categorias, com preço |
| `dados/clientes.csv` | 400 clientes com região, UF e tipo |
| `gerar_dados.py` | Script que gerou os CSV (dados fictícios) |
| `requirements.txt` | Bibliotecas que o Streamlit Cloud instala |

## O que a dashboard tem

- **Filtros** de período, categoria, região e canal de venda
- **Indicadores**: faturamento, pedidos, ticket médio e itens, com variação contra o período anterior
- **Gráficos**: faturamento mensal, por categoria, por região, pedidos por canal e top 10 produtos
- **Tabela de dados** filtrada, com botão para baixar em CSV
- **Explorar seu CSV**: envie qualquer CSV e o Pandas mostra `head()`, tipos, valores vazios, `describe()` e um gráfico
- **Como o Pandas foi usado**: o código de leitura, `merge`, `groupby` explicado

## Rodar no computador

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Publicar no Streamlit Community Cloud

1. Suba esta pasta para um repositório público no GitHub (`app.py`, `requirements.txt`, `dados/` e `.streamlit/` na raiz).
2. Entre em https://share.streamlit.io com a conta do GitHub.
3. **Create app → Deploy a public app from GitHub**: escolha o repositório, branch `main` e arquivo `app.py`.
4. Em *App URL*, escolha o endereço (ex.: `dashboard-vendas-pandas.streamlit.app`) e clique em **Deploy**.
