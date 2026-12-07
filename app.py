"""Dashboard de vendas: lê arquivos CSV com Pandas e exibe com Streamlit.

Rodar localmente:  streamlit run app.py
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

PASTA_DADOS = Path(__file__).parent / "dados"

# Paleta categórica validada (ordem fixa: a cor segue a entidade, nunca a posição)
CORES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
COR_PRINCIPAL = CORES[0]
CATEGORIAS = ["Eletrônicos", "Casa", "Moda", "Esporte", "Beleza"]
COR_CATEGORIA = dict(zip(CATEGORIAS, CORES))
CANAIS = ["Site", "App", "Marketplace"]
COR_CANAL = dict(zip(CANAIS, CORES))

st.set_page_config(page_title="Dashboard de Vendas · Pandas + CSV", page_icon="📊", layout="wide")


def moeda(valor: float) -> str:
    """Formata no padrão brasileiro: R$ 1.234,56"""
    return "R$ " + f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def moeda_curta(valor: float) -> str:
    """R$ 1,92 mi / R$ 350,4 mil — cabe no cartão do indicador."""
    if abs(valor) >= 1e6:
        return "R$ " + f"{valor / 1e6:.2f}".replace(".", ",") + " mi"
    if abs(valor) >= 1e4:
        return "R$ " + f"{valor / 1e3:.1f}".replace(".", ",") + " mil"
    return moeda(valor)


def inteiro(valor: float) -> str:
    return f"{valor:,.0f}".replace(",", ".")


def estilo(fig, altura=340):
    fig.update_layout(
        height=altura,
        margin=dict(l=8, r=8, t=8, b=8),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title=None),
        barcornerradius=4,
        bargap=0.25,
        hoverlabel=dict(font_size=13),
    )
    fig.update_xaxes(showgrid=False, title=None)
    fig.update_yaxes(title=None, zeroline=False)
    return fig


# ---------------------------------------------------------------- leitura dos CSV
@st.cache_data
def carregar_dados() -> pd.DataFrame:
    """Lê os três CSV, junta as tabelas e cria colunas calculadas."""
    vendas = pd.read_csv(PASTA_DADOS / "vendas.csv", parse_dates=["data"])
    produtos = pd.read_csv(PASTA_DADOS / "produtos.csv")
    clientes = pd.read_csv(PASTA_DADOS / "clientes.csv")

    base = vendas.merge(produtos, on="id_produto", how="left").merge(clientes, on="id_cliente", how="left")
    base["valor_bruto"] = base["quantidade"] * base["preco_unitario"]
    base["faturamento"] = base["valor_bruto"] * (1 - base["desconto_pct"] / 100)
    base["mes"] = base["data"].dt.to_period("M").dt.to_timestamp()
    return base


base = carregar_dados()

# ---------------------------------------------------------------- filtros
with st.sidebar:
    st.header("Filtros")
    data_min, data_max = base["data"].min().date(), base["data"].max().date()
    periodo = st.date_input("Período", value=(data_min, data_max), min_value=data_min,
                            max_value=data_max, format="DD/MM/YYYY")
    categorias = st.multiselect("Categoria", CATEGORIAS, default=CATEGORIAS)
    regioes_disp = sorted(base["regiao"].unique())
    regioes = st.multiselect("Região", regioes_disp, default=regioes_disp)
    canais = st.multiselect("Canal de venda", CANAIS, default=CANAIS)
    st.divider()
    st.caption("Fonte: `dados/vendas.csv`, `dados/produtos.csv` e `dados/clientes.csv` "
               "(dados fictícios), lidos com `pd.read_csv`.")

if isinstance(periodo, tuple) and len(periodo) == 2:
    inicio, fim = pd.Timestamp(periodo[0]), pd.Timestamp(periodo[1])
else:  # o usuário ainda está escolhendo a data final
    inicio = fim = pd.Timestamp(periodo[0] if isinstance(periodo, tuple) else periodo)

filtro_dims = (base["categoria"].isin(categorias) & base["regiao"].isin(regioes)
               & base["canal"].isin(canais))
df = base[filtro_dims & base["data"].between(inicio, fim)]

# período anterior de mesmo tamanho, para comparar nos indicadores
dias = (fim - inicio).days + 1
anterior = base[filtro_dims & base["data"].between(inicio - pd.Timedelta(days=dias),
                                                   inicio - pd.Timedelta(days=1))]

# ---------------------------------------------------------------- cabeçalho
st.title("📊 Dashboard de Vendas")
st.caption(f"Dados de {inicio:%d/%m/%Y} a {fim:%d/%m/%Y} · {inteiro(len(df))} pedidos · "
           "construída com **Pandas** + **Streamlit** a partir de arquivos CSV")

aba_painel, aba_dados, aba_explorar, aba_codigo = st.tabs(
    ["Painel", "Tabela de dados", "Explorar seu CSV", "Como o Pandas foi usado"])

# ================================================================= PAINEL
def desenhar_painel():
    if df.empty:
        st.warning("Nenhum pedido com esses filtros. Amplie o período ou as seleções.")
        return

    def variacao(atual, antes):
        if antes == 0 or pd.isna(antes):
            return None
        pct = f"{(atual / antes - 1) * 100:+.1f}".replace(".", ",")
        return f"{pct}% vs. período anterior"

    fat, fat_ant = df["faturamento"].sum(), anterior["faturamento"].sum()
    ped, ped_ant = len(df), len(anterior)
    ticket = fat / ped
    ticket_ant = fat_ant / ped_ant if ped_ant else 0
    itens, itens_ant = df["quantidade"].sum(), anterior["quantidade"].sum()

    k1, k2 = st.columns(2)
    k3, k4 = st.columns(2)
    k1.metric("Faturamento", moeda_curta(fat), variacao(fat, fat_ant), border=True,
              help=f"Valor exato: {moeda(fat)}")
    k2.metric("Pedidos", inteiro(ped), variacao(ped, ped_ant), border=True)
    k3.metric("Ticket médio", moeda(ticket), variacao(ticket, ticket_ant), border=True)
    k4.metric("Itens vendidos", inteiro(itens), variacao(itens, itens_ant), border=True)

    # --- evolução mensal
    st.subheader("Faturamento por mês")
    mensal = df.groupby("mes", as_index=False)["faturamento"].sum()
    fig = px.area(mensal, x="mes", y="faturamento", markers=True)
    fig.update_traces(line=dict(color=COR_PRINCIPAL, width=2), marker=dict(size=7),
                      fillcolor="rgba(37,125,224,0.12)",
                      hovertemplate="%{x|%b/%Y}<br><b>R$ %{y:,.2f}</b><extra></extra>")
    fig.update_layout(hovermode="x", separators=",.")
    fig.update_xaxes(tickformat="%b/%y", showspikes=True, spikemode="across",
                     spikethickness=1, spikedash="solid", spikecolor="#c2c2c2")
    fig.update_yaxes(tickprefix="R$ ", tickformat=",.0f")
    st.plotly_chart(estilo(fig, 320), width="stretch")

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Faturamento por categoria")
        por_cat = (df.groupby("categoria", as_index=False)["faturamento"].sum()
                   .sort_values("faturamento"))
        fig = px.bar(por_cat, x="faturamento", y="categoria", orientation="h",
                     color="categoria", color_discrete_map=COR_CATEGORIA, text="faturamento")
        fig.update_traces(texttemplate="R$ %{x:,.0f}", textposition="outside", cliponaxis=False,
                          hovertemplate="%{y}<br><b>R$ %{x:,.2f}</b><extra></extra>")
        fig.update_layout(showlegend=False, separators=",.")
        fig.update_xaxes(visible=False, range=[0, por_cat["faturamento"].max() * 1.25])
        st.plotly_chart(estilo(fig), width="stretch")

    with c2:
        st.subheader("Faturamento por região")
        por_reg = (df.groupby("regiao", as_index=False)["faturamento"].sum()
                   .sort_values("faturamento"))
        fig = px.bar(por_reg, x="faturamento", y="regiao", orientation="h", text="faturamento")
        fig.update_traces(marker_color=COR_PRINCIPAL, texttemplate="R$ %{x:,.0f}",
                          textposition="outside", cliponaxis=False,
                          hovertemplate="%{y}<br><b>R$ %{x:,.2f}</b><extra></extra>")
        fig.update_layout(separators=",.")
        fig.update_xaxes(visible=False, range=[0, por_reg["faturamento"].max() * 1.25])
        st.plotly_chart(estilo(fig), width="stretch")

    c3, c4 = st.columns(2)
    with c3:
        st.subheader("Pedidos por canal, mês a mês")
        canal_mes = (df.groupby(["mes", "canal"], as_index=False)
                     .agg(pedidos=("id_pedido", "count")))
        fig = px.bar(canal_mes, x="mes", y="pedidos", color="canal",
                     color_discrete_map=COR_CANAL, category_orders={"canal": CANAIS})
        fig.update_traces(marker_line_width=1, marker_line_color="rgba(255,255,255,0.9)",
                          hovertemplate="%{x|%b/%Y}<br>%{fullData.name}: <b>%{y}</b><extra></extra>")
        fig.update_layout(barcornerradius=0)
        fig.update_xaxes(tickformat="%b/%y")
        st.plotly_chart(estilo(fig), width="stretch")

    with c4:
        st.subheader("Top 10 produtos")
        top = (df.groupby(["produto", "categoria"], as_index=False)
               .agg(faturamento=("faturamento", "sum"), unidades=("quantidade", "sum"))
               .nlargest(10, "faturamento"))
        st.dataframe(
            top, hide_index=True, width="stretch", height=380,
            column_config={
                "produto": "Produto",
                "categoria": "Categoria",
                "unidades": st.column_config.NumberColumn("Unidades", format="%d"),
                "faturamento": st.column_config.ProgressColumn(
                    "Faturamento", format="R$ %d", min_value=0,
                    max_value=float(top["faturamento"].max())),
            },
        )

    st.subheader("Clientes novos x recorrentes")
    tipo = df.groupby("tipo_cliente").agg(pedidos=("id_pedido", "count"),
                                          faturamento=("faturamento", "sum"))
    t1, t2 = st.columns(2)
    for col, nome in zip((t1, t2), ("Novo", "Recorrente")):
        if nome in tipo.index:
            parte = tipo.loc[nome, "faturamento"] / tipo["faturamento"].sum() * 100
            col.metric(f"Clientes {nome.lower()}s", moeda(tipo.loc[nome, "faturamento"]),
                       f"{parte:.0f}% do faturamento · {inteiro(tipo.loc[nome, 'pedidos'])} pedidos",
                       delta_color="off", border=True)


with aba_painel:
    desenhar_painel()

# ================================================================= TABELA
with aba_dados:
    st.write(f"Tabela resultante do `merge` dos três CSV, já com os filtros aplicados "
             f"({inteiro(len(df))} linhas × {df.shape[1]} colunas).")
    colunas = ["id_pedido", "data", "produto", "categoria", "quantidade", "preco_unitario",
               "desconto_pct", "faturamento", "canal", "regiao", "uf", "tipo_cliente"]
    st.dataframe(
        df[colunas].sort_values("data", ascending=False), hide_index=True, width="stretch",
        column_config={
            "data": st.column_config.DateColumn("Data", format="DD/MM/YYYY"),
            "preco_unitario": st.column_config.NumberColumn("Preço unit.", format="R$ %.2f"),
            "faturamento": st.column_config.NumberColumn("Faturamento", format="R$ %.2f"),
            "desconto_pct": st.column_config.NumberColumn("Desconto", format="%.0f%%"),
        },
    )
    st.download_button("Baixar estes dados em CSV",
                       df[colunas].to_csv(index=False).encode("utf-8"),
                       file_name="vendas_filtradas.csv", mime="text/csv")

# ================================================================= EXPLORAR CSV
with aba_explorar:
    st.write("Envie qualquer arquivo CSV para o Pandas analisar na hora.")
    arquivo = st.file_uploader("Arquivo CSV", type=["csv"])
    e1, e2, e3 = st.columns(3)
    sep = e1.selectbox("Separador", [",", ";", "\\t", "|"], help="CSV do Excel em português costuma usar ;")
    decimal = e2.selectbox("Separador decimal", [".", ","])
    encoding = e3.selectbox("Codificação", ["utf-8", "latin-1"])

    if arquivo is not None:
        try:
            enviado = pd.read_csv(arquivo, sep="\t" if sep == "\\t" else sep,
                                  decimal=decimal, encoding=encoding)
        except Exception as erro:  # mostra o erro de leitura em vez de quebrar a página
            st.error(f"Não consegui ler o arquivo: {erro}")
        else:
            m1, m2, m3 = st.columns(3)
            m1.metric("Linhas", inteiro(enviado.shape[0]))
            m2.metric("Colunas", enviado.shape[1])
            m3.metric("Células vazias", inteiro(enviado.isna().sum().sum()))

            st.markdown("**Primeiras linhas** · `df.head(20)`")
            st.dataframe(enviado.head(20), width="stretch")

            st.markdown("**Tipos e valores ausentes** · `df.dtypes`, `df.isna().sum()`")
            st.dataframe(pd.DataFrame({"tipo": enviado.dtypes.astype(str),
                                       "vazios": enviado.isna().sum(),
                                       "valores distintos": enviado.nunique()}), width="stretch")

            numericas = enviado.select_dtypes("number").columns.tolist()
            if numericas:
                st.markdown("**Estatísticas** · `df.describe()`")
                st.dataframe(enviado.describe().T, width="stretch")

                st.markdown("**Gráfico rápido**")
                g1, g2 = st.columns(2)
                texto = [c for c in enviado.columns if c not in numericas]
                eixo_x = g1.selectbox("Agrupar por", texto or enviado.columns.tolist())
                eixo_y = g2.selectbox("Somar a coluna", numericas)
                resumo = (enviado.groupby(eixo_x, as_index=False)[eixo_y].sum()
                          .nlargest(15, eixo_y).sort_values(eixo_y))
                fig = px.bar(resumo, x=eixo_y, y=eixo_x, orientation="h")
                fig.update_traces(marker_color=COR_PRINCIPAL)
                fig.update_yaxes(type="category")
                st.plotly_chart(estilo(fig, 420), width="stretch")
    else:
        st.info("Dica: para testar, baixe a tabela na aba **Tabela de dados** e envie aqui.")

# ================================================================= CÓDIGO
with aba_codigo:
    st.markdown("""
Toda a dashboard parte de **três arquivos CSV** lidos com o Pandas:

```python
import pandas as pd

vendas   = pd.read_csv("dados/vendas.csv", parse_dates=["data"])   # 1 linha por pedido
produtos = pd.read_csv("dados/produtos.csv")                       # catálogo e preços
clientes = pd.read_csv("dados/clientes.csv")                       # região, UF e tipo
```

**Juntar as tabelas** (equivalente a um PROCV / JOIN):

```python
base = (vendas
        .merge(produtos, on="id_produto", how="left")
        .merge(clientes, on="id_cliente", how="left"))
```

**Criar colunas calculadas:**

```python
base["faturamento"] = base["quantidade"] * base["preco_unitario"] * (1 - base["desconto_pct"] / 100)
base["mes"] = base["data"].dt.to_period("M").dt.to_timestamp()
```

**Filtrar** conforme a barra lateral:

```python
df = base[base["categoria"].isin(categorias)
          & base["regiao"].isin(regioes)
          & base["data"].between(inicio, fim)]
```

**Agrupar e resumir** para cada gráfico:

```python
df.groupby("mes")["faturamento"].sum()                       # linha mensal
df.groupby("categoria")["faturamento"].sum().sort_values()   # barras por categoria
df.groupby(["produto", "categoria"]).agg(
    faturamento=("faturamento", "sum"), unidades=("quantidade", "sum")
).nlargest(10, "faturamento")                                 # top 10
```

`@st.cache_data` guarda o resultado da leitura, então os CSV são lidos uma única vez.
""")
