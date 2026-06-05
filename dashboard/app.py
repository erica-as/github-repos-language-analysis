import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
from streamlit_option_menu import option_menu

# ── Configuração da página ────────────────────────────────────────────────────
st.set_page_config(
    page_title="GitHub Repos — Análise por Linguagem",
    page_icon="📊",
    layout="wide",
)

LANG_COLORS = {
    "JavaScript": "#F7DF1E",
    "TypeScript": "#3178C6",
    "Python":     "#3776AB",
    "Go":         "#00ADD8",
}

# ── Carregamento dos dados ────────────────────────────────────────────────────
@st.cache_data
def load_data() -> pd.DataFrame:
    path = Path("data/repos.csv")
    if not path.exists():
        st.error("❌ Arquivo `data/repos.csv` não encontrado. "
                 "Execute `python scripts/collect.py` ou `python scripts/generate_sample_data.py` primeiro.")
        st.stop()
    df = pd.read_csv(path, parse_dates=["created_at", "updated_at"])
    df["age_years"] = (df["age_days"] / 365).round(1)
    return df


df = load_data()
languages = sorted(df["language"].unique())

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.image("https://github.githubassets.com/images/modules/logos_page/GitHub-Mark.png", width=60)
    st.title("Filtros")
    selected_langs = st.multiselect(
        "Linguagens", languages, default=languages
    )
    min_stars = st.slider("Mínimo de Stars", 0, int(df["stars"].quantile(0.95)), 0, step=100)
    st.markdown("---")
    st.caption("LAB04 · Laboratório de Experimentação de Software · PUC Minas")

df_f = df[df["language"].isin(selected_langs) & (df["stars"] >= min_stars)]

# ── Header ────────────────────────────────────────────────────────────────────
st.title("📊 Análise de Repositórios GitHub por Linguagem")
st.markdown(
    "Dashboard produzido para o **LAB04** da disciplina *Laboratório de Experimentação de Software* — PUC Minas.  \n"
    "Compara repositórios em **JavaScript, TypeScript, Python e Go** nas dimensões de "
    "**popularidade**, **atividade** e **maturidade**."
)

# ── Abas de Navegação ─────────────────────────────────────────────────────────
selected_tab = option_menu(
    menu_title=None,
    options=["Visão Geral", "Análise Detalhada"],
    icons=["bar-chart-line", "search"],
    orientation="horizontal",
)

# ── Conteúdo da Aba: Visão Geral ──────────────────────────────────────────────
if selected_tab == "Visão Geral":
    st.header("Caracterização do Dataset")

    # KPIs
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total de repositórios", f"{len(df_f):,}")
    k2.metric("Linguagens analisadas", df_f["language"].nunique())
    k3.metric("Mediana de Stars", f"{int(df_f['stars'].median()):,}")
    k4.metric("Mediana de Idade (anos)", f"{df_f['age_years'].median():.1f}")

    # Distribuição por linguagem
    st.subheader("Distribuição de repositórios por linguagem")
    col1, col2 = st.columns(2)
    with col1:
        counts = df_f["language"].value_counts().reset_index()
        counts.columns = ["Linguagem", "Qtd. Repositórios"]
        fig = px.bar(
            counts, x="Linguagem", y="Qtd. Repositórios",
            color="Linguagem", color_discrete_map=LANG_COLORS,
            text="Qtd. Repositórios", title="Quantidade de Repositórios por Linguagem",
        )
        fig.update_traces(textposition="outside")
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        fig = px.pie(
            counts, names="Linguagem", values="Qtd. Repositórios",
            color="Linguagem", color_discrete_map=LANG_COLORS,
            title="Proporção de Repositórios por Linguagem",
            hole=0.4,
        )
        st.plotly_chart(fig, use_container_width=True)

    # Distribuição de Stars
    st.subheader("Distribuição de Stars por linguagem")
    fig = px.box(
        df_f, x="language", y="stars", color="language",
        color_discrete_map=LANG_COLORS, points="outliers",
        labels={"language": "Linguagem", "stars": "Número de Stars"},
        title="Distribuição de Stars por Linguagem (Mediana + Outliers)",
    )
    fig.update_layout(showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

    # Distribuição de idade
    st.subheader("Distribuição de idade dos repositórios")
    fig = px.histogram(
        df_f, x="age_years", color="language",
        color_discrete_map=LANG_COLORS, barmode="overlay",
        opacity=0.7, nbins=30,
        labels={"age_years": "Idade (anos)", "language": "Linguagem"},
        title="Histograma de Idade dos Repositórios por Linguagem",
    )
    st.plotly_chart(fig, use_container_width=True)

    # Tabela resumo
    st.subheader("Resumo estatístico por linguagem")
    summary = (
        df_f.groupby("language")
        .agg(
            Repositórios=("name", "count"),
            Mediana_Stars=("stars", "median"),
            Mediana_Forks=("forks", "median"),
            Mediana_Issues=("open_issues", "median"),
            Mediana_Idade_Anos=("age_years", "median"),
        )
        .reset_index()
        .rename(columns={"language": "Linguagem"})
    )
    summary[["Mediana_Stars", "Mediana_Forks", "Mediana_Issues"]] = \
        summary[["Mediana_Stars", "Mediana_Forks", "Mediana_Issues"]].astype(int)
    st.dataframe(summary, use_container_width=True, hide_index=True)

# ── Conteúdo da Aba: Análise Detalhada ────────────────────────────────────────
if selected_tab == "Análise Detalhada":

    # RQ1
    st.subheader("RQ1 · Repositórios de quais linguagens tendem a ser mais populares?")
    st.markdown(
        "_Métricas: número de **stars** (reconhecimento) e **forks** (reutilização). "
        "Utilizamos a **mediana** como medida de tendência central por ser robusta a outliers._"
    )
    rq1_col1, rq1_col2 = st.columns(2)
    with rq1_col1:
        med_stars = (
            df_f.groupby("language")["stars"]
            .median().reset_index()
            .rename(columns={"stars": "Mediana de Stars", "language": "Linguagem"})
            .sort_values("Mediana de Stars", ascending=False)
        )
        fig = px.bar(
            med_stars, x="Linguagem", y="Mediana de Stars",
            color="Linguagem", color_discrete_map=LANG_COLORS,
            text="Mediana de Stars",
            title="RQ1 — Mediana de Stars por Linguagem",
            labels={"Mediana de Stars": "Mediana de Stars"},
        )
        fig.update_traces(texttemplate="%{text:,.0f}", textposition="outside")
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    with rq1_col2:
        med_forks = (
            df_f.groupby("language")["forks"]
            .median().reset_index()
            .rename(columns={"forks": "Mediana de Forks", "language": "Linguagem"})
            .sort_values("Mediana de Forks", ascending=False)
        )
        fig = px.bar(
            med_forks, x="Linguagem", y="Mediana de Forks",
            color="Linguagem", color_discrete_map=LANG_COLORS,
            text="Mediana de Forks",
            title="RQ1 — Mediana de Forks por Linguagem",
        )
        fig.update_traces(texttemplate="%{text:,.0f}", textposition="outside")
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    fig = px.scatter(
        df_f, x="stars", y="forks", color="language",
        color_discrete_map=LANG_COLORS,
        hover_name="name", opacity=0.6,
        log_x=True, log_y=True,
        labels={"stars": "Stars (escala log)", "forks": "Forks (escala log)", "language": "Linguagem"},
        title="RQ1 — Relação entre Stars e Forks (escala logarítmica)",
    )
    st.plotly_chart(fig, use_container_width=True)
    with st.expander("💡 Interpretação — RQ1"):
        st.markdown(
            "O gráfico de barras mostra a mediana de stars e forks por linguagem. "
            "A mediana foi escolhida pois a distribuição de stars é fortemente assimétrica (poucos repositórios "
            "concentram a maioria das estrelas). O scatter plot confirma a correlação positiva entre stars e forks "
            "em todas as linguagens."
        )

    # RQ2
    st.subheader("RQ2 · Repositórios de quais linguagens apresentam maior nível de atividade?")
    st.markdown(
        "_Métricas: número de **issues abertas** (demanda ativa). "
        "Utilizamos a **mediana** como medida de tendência central._"
    )
    rq2_col1, rq2_col2 = st.columns(2)
    with rq2_col1:
        med_issues = (
            df_f.groupby("language")["open_issues"]
            .median().reset_index()
            .rename(columns={"open_issues": "Mediana de Issues Abertas", "language": "Linguagem"})
            .sort_values("Mediana de Issues Abertas", ascending=False)
        )
        fig = px.bar(
            med_issues, x="Linguagem", y="Mediana de Issues Abertas",
            color="Linguagem", color_discrete_map=LANG_COLORS,
            text="Mediana de Issues Abertas",
            title="RQ2 — Mediana de Issues Abertas por Linguagem",
        )
        fig.update_traces(texttemplate="%{text:,.0f}", textposition="outside")
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    with rq2_col2:
        fig = px.violin(
            df_f, x="language", y="open_issues", color="language",
            color_discrete_map=LANG_COLORS,
            box=True, points="outliers",
            labels={"language": "Linguagem", "open_issues": "Issues Abertas"},
            title="RQ2 — Distribuição de Issues Abertas por Linguagem",
        )
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    # Radar chart
    st.subheader("Visão geral — Perfil comparativo por linguagem (radar)")
    metrics = ["stars", "forks", "open_issues", "age_days"]
    labels  = ["Stars", "Forks", "Issues Abertas", "Idade (dias)"]
    radar_df = df_f.groupby("language")[metrics].median()
    radar_norm = (radar_df - radar_df.min()) / (radar_df.max() - radar_df.min() + 1e-9)
    fig = go.Figure()
    for lang in radar_norm.index:
        vals = radar_norm.loc[lang].tolist()
        vals += [vals[0]]
        fig.add_trace(go.Scatterpolar(
            r=vals, theta=labels + [labels[0]],
            fill="toself", name=lang,
            line_color=LANG_COLORS.get(lang),
        ))
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 1])),
        title="Perfil Comparativo Normalizado por Linguagem",
        showlegend=True,
    )
    st.plotly_chart(fig, use_container_width=True)
    with st.expander("💡 Interpretação — RQ2"):
        st.markdown(
            "O gráfico de barras e o violin plot mostram a mediana e a distribuição de issues abertas por linguagem. "
            "O radar chart oferece uma visão holística, normalizando todas as métricas para comparação direta entre linguagens."
        )

# ── Rodapé ────────────────────────────────────────────────────────────────────
st.markdown("---")
st.caption(
    "Fonte: GitHub REST API · "
    "Laboratório de Experimentação de Software — PUC Minas · "
    "Professor João Paulo Carneiro Aramuni"
)
