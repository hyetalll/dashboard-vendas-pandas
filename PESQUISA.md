# Pesquisa: Pandas e leitura de arquivos CSV em Python

## 1. O que é o Pandas

**Pandas** é a biblioteca de código aberto mais usada em Python para **manipulação e análise de dados em tabela**.
O nome vem de *"panel data"* (dados em painel, termo da econometria). Foi criada por **Wes McKinney** em 2008,
no fundo de investimentos AQR, e hoje é mantida pela comunidade e patrocinada pelo NumFOCUS.

Ela é construída sobre o **NumPy** (cálculo numérico) e se integra com Matplotlib, Plotly, Scikit-learn,
Streamlit e praticamente todo o ecossistema de ciência de dados.

Instalação:

```bash
pip install pandas
```

Importação (a convenção é usar o apelido `pd`):

```python
import pandas as pd
```

## 2. As duas estruturas principais

| Estrutura | O que é | Analogia |
|---|---|---|
| `Series` | Uma coluna de dados com um índice (rótulos) | Uma coluna do Excel |
| `DataFrame` | Uma tabela com linhas e colunas, cada coluna é uma `Series` | Uma planilha inteira |

```python
precos = pd.Series([10.5, 22.0, 7.9], name="preco")

df = pd.DataFrame({
    "produto": ["Caneta", "Caderno", "Lápis"],
    "preco": [10.5, 22.0, 7.9],
    "estoque": [120, 45, 300],
})
```

## 3. Operações mais usadas

| Objetivo | Código |
|---|---|
| Primeiras / últimas linhas | `df.head()`, `df.tail()` |
| Tamanho da tabela | `df.shape` → `(linhas, colunas)` |
| Tipos de cada coluna | `df.dtypes`, `df.info()` |
| Estatísticas (média, mínimo, máximo...) | `df.describe()` |
| Selecionar coluna | `df["preco"]` ou `df[["produto", "preco"]]` |
| Filtrar linhas | `df[df["preco"] > 10]` |
| Selecionar por rótulo / posição | `df.loc[0, "preco"]`, `df.iloc[0, 1]` |
| Criar coluna calculada | `df["total"] = df["preco"] * df["estoque"]` |
| Ordenar | `df.sort_values("preco", ascending=False)` |
| Agrupar e resumir | `df.groupby("categoria")["total"].sum()` |
| Juntar tabelas (como PROCV / JOIN) | `pd.merge(vendas, produtos, on="id_produto")` |
| Tabela dinâmica | `df.pivot_table(index="mes", columns="regiao", values="total", aggfunc="sum")` |
| Valores ausentes | `df.isna().sum()`, `df.dropna()`, `df.fillna(0)` |
| Contar ocorrências | `df["regiao"].value_counts()` |
| Datas | `df["data"].dt.year`, `df["data"].dt.to_period("M")` |
| Exportar | `df.to_csv("saida.csv", index=False)`, `df.to_excel(...)` |

## 4. O que é um arquivo CSV

**CSV** (*Comma-Separated Values*, "valores separados por vírgula") é um arquivo de texto puro em que:

- cada **linha** é um registro;
- os **campos** são separados por um delimitador (vírgula `,` no padrão internacional; no Brasil é comum o
  **ponto e vírgula `;`**, porque a vírgula é usada como separador decimal);
- a primeira linha normalmente traz o **cabeçalho** (nomes das colunas).

```
id_pedido,data,id_cliente,id_produto,quantidade
1,2025-01-02,C0042,P007,3
2,2025-01-02,C0187,P013,1
```

É o formato mais simples para trocar dados entre sistemas, Excel, bancos de dados e Python.

## 5. Como consumir um CSV com Pandas

### Leitura básica

```python
df = pd.read_csv("dados/vendas.csv")
```

### Parâmetros mais importantes do `pd.read_csv`

| Parâmetro | Para que serve | Exemplo |
|---|---|---|
| `sep` | Delimitador dos campos | `sep=";"` (CSV brasileiro do Excel) |
| `decimal` | Separador decimal | `decimal=","` |
| `thousands` | Separador de milhar | `thousands="."` |
| `encoding` | Codificação do texto | `encoding="utf-8"` ou `"latin-1"` (arquivos antigos do Windows) |
| `parse_dates` | Converte colunas em data | `parse_dates=["data"]` |
| `dayfirst` | Datas no formato dia/mês/ano | `dayfirst=True` |
| `usecols` | Lê só algumas colunas | `usecols=["data", "total"]` |
| `dtype` | Força o tipo de uma coluna | `dtype={"cep": str}` (não perde zeros à esquerda) |
| `index_col` | Define a coluna de índice | `index_col="id_pedido"` |
| `na_values` | Textos que significam "vazio" | `na_values=["-", "N/A"]` |
| `nrows` | Lê só as N primeiras linhas | `nrows=1000` |
| `chunksize` | Lê arquivos enormes em pedaços | `for parte in pd.read_csv(..., chunksize=100_000):` |

Exemplo de um CSV exportado do Excel em português:

```python
df = pd.read_csv(
    "relatorio.csv",
    sep=";",
    decimal=",",
    thousands=".",
    encoding="latin-1",
    parse_dates=["Data"],
    dayfirst=True,
)
```

### Ler de uma URL ou de um upload

`read_csv` aceita um caminho local, uma **URL** (`pd.read_csv("https://.../arquivo.csv")`) ou um
**objeto de arquivo** (como o que o `st.file_uploader` do Streamlit devolve).

### Fluxo típico depois de ler

```python
vendas   = pd.read_csv("dados/vendas.csv", parse_dates=["data"])
produtos = pd.read_csv("dados/produtos.csv")
clientes = pd.read_csv("dados/clientes.csv")

# 1. Inspecionar
vendas.info()
vendas.describe()

# 2. Juntar as tabelas
base = (vendas
        .merge(produtos, on="id_produto")
        .merge(clientes, on="id_cliente"))

# 3. Criar colunas
base["faturamento"] = base["quantidade"] * base["preco_unitario"]
base["mes"] = base["data"].dt.to_period("M").dt.to_timestamp()

# 4. Resumir
por_categoria = base.groupby("categoria")["faturamento"].sum().sort_values()
por_mes = base.groupby("mes")["faturamento"].sum()
```

### Erros comuns e como resolver

| Sintoma | Causa provável | Solução |
|---|---|---|
| Tudo em uma coluna só | Delimitador errado | `sep=";"` |
| `UnicodeDecodeError` / acentos quebrados | Arquivo não está em UTF-8 | `encoding="latin-1"` |
| Números lidos como texto | Vírgula decimal | `decimal=","` e `thousands="."` |
| Datas como texto | Coluna não convertida | `parse_dates=[...]`, `dayfirst=True` |
| Zeros à esquerda somem (CEP, CPF) | Coluna lida como número | `dtype={"cep": str}` |

## 6. Streamlit (onde a dashboard é publicada)

**Streamlit** é uma biblioteca Python que transforma um script em **aplicativo web interativo** sem precisar de
HTML, CSS ou JavaScript. Cada widget (`st.selectbox`, `st.date_input`, `st.file_uploader`...) devolve um valor
para o script, e a página é recalculada a cada interação. `@st.cache_data` guarda o resultado da leitura dos CSV
para não reler o arquivo a cada clique.

A publicação gratuita é feita no **Streamlit Community Cloud** (share.streamlit.io): o código fica num repositório
do GitHub e o Streamlit gera um link público do tipo `https://<nome>.streamlit.app`.

## Referências

- Documentação oficial do Pandas: https://pandas.pydata.org/docs/
- Guia de I/O (`read_csv`): https://pandas.pydata.org/docs/user_guide/io.html#io-read-csv-table
- 10 minutes to pandas: https://pandas.pydata.org/docs/user_guide/10min.html
- Documentação do Streamlit: https://docs.streamlit.io/
- Deploy no Community Cloud: https://docs.streamlit.io/deploy/streamlit-community-cloud
