import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

JAUNE = "#F7B801"
BLEU = "#4CC9F0"
PALETTE = [JAUNE, BLEU, "#F72585", "#7209B7", "#4361EE"]
JOURS = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"]

st.set_page_config(page_title="NYC Taxi Dashboard", page_icon="🚕", layout="wide")

st.markdown(
    """
    <style>
    .block-container {padding-top: 2rem;}
    div[data-testid="stMetric"] {
        background: #1A1F2B;
        border-left: 5px solid #F7B801;
        padding: 14px 18px;
        border-radius: 10px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def fmt(x):
    return f"{x:,.0f}".replace(",", " ")


def style(fig, hauteur=380):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=hauteur,
        margin=dict(l=10, r=10, t=50, b=10),
        legend=dict(orientation="h", y=-0.2),
    )
    return fig


@st.cache_data
def charger():
    df = pd.read_csv("outputs/cube.csv", parse_dates=["date"])
    df["jour"] = df["date"].dt.dayofweek.map(dict(enumerate(JOURS)))
    return df


cube = charger()

# ---------- Filtres (barre latérale) ----------
st.sidebar.title("🚕 Filtres")
d_min, d_max = cube["date"].min().date(), cube["date"].max().date()
periode = st.sidebar.date_input(
    "Période", value=(d_min, d_max), min_value=d_min, max_value=d_max
)
if len(periode) != 2:
    st.info("Choisis une date de fin dans le calendrier.")
    st.stop()

h1, h2 = st.sidebar.slider("Heures de départ", 0, 23, (0, 23))
tous_modes = sorted(cube["mode_paiement"].unique())
modes = st.sidebar.multiselect("Mode de paiement", tous_modes, default=tous_modes)
toutes_tranches = sorted(cube["tranche"].unique())
tranches = st.sidebar.multiselect("Distance", toutes_tranches, default=toutes_tranches)

masque_date = (cube["date"] >= pd.Timestamp(periode[0])) & (
    cube["date"] <= pd.Timestamp(periode[1])
)
periode_df = cube[masque_date]
f = periode_df[
    periode_df["heure"].between(h1, h2)
    & periode_df["mode_paiement"].isin(modes)
    & periode_df["tranche"].isin(tranches)
]
if f.empty:
    st.warning("Aucune course avec ces filtres. Élargis la sélection.")
    st.stop()

# ---------- En-tête et chiffres clés ----------
st.title("🚕 Taxis jaunes de New York")
st.caption("Janvier 2025 · 3,2 millions de courses nettoyées avec Apache Spark · Source : NYC TLC")

n = f["nb_courses"].sum()
prix = f["sum_fare"].sum() / n
dist = f["sum_dist"].sum() / n
carte = f[f["mode_paiement"] == "Carte"]
tip = carte["sum_tip_pct"].sum() / carte["nb_courses"].sum() if not carte.empty else None

k1, k2, k3, k4 = st.columns(4)
k1.metric("Courses", fmt(n))
k2.metric("Prix moyen", f"{prix:.2f} $")
k3.metric("Distance moyenne", f"{dist:.2f} miles")
k4.metric("Pourboire (carte)", f"{tip:.1f} %" if tip is not None else "—")

# ---------- Onglets ----------
tab1, tab2, tab3 = st.tabs(["📈 Affluence", "💵 Prix", "🎁 Pourboires"])

with tab1:
    st.subheader("Quand les taxis sont-ils les plus demandés ?")

    nbj = periode_df.groupby("jour")["date"].nunique().reindex(JOURS)
    chaleur = f.groupby(["jour", "heure"])["nb_courses"].sum().reset_index()
    chaleur["moy"] = chaleur["nb_courses"] / chaleur["jour"].map(nbj)
    pivot = chaleur.pivot(index="jour", columns="heure", values="moy").reindex(JOURS)
    fig = px.imshow(
        pivot,
        aspect="auto",
        color_continuous_scale="YlOrBr",
        title="Courses par jour et par heure (moyenne par jour de la semaine)",
        labels=dict(x="Heure", y="", color="Courses"),
    )
    st.plotly_chart(style(fig, 420))

    a, b = st.columns(2)
    with a:
        par_heure = f.groupby("heure")["nb_courses"].sum().reset_index()
        fig = px.bar(
            par_heure, x="heure", y="nb_courses",
            title="Courses par heure de départ",
            labels={"heure": "Heure", "nb_courses": "Courses"},
            color_discrete_sequence=[JAUNE],
        )
        st.plotly_chart(style(fig))
    with b:
        j = f.groupby("jour")["nb_courses"].sum().reindex(JOURS)
        moy = pd.DataFrame({"jour": JOURS, "courses_par_jour": (j / nbj).values})
        fig = px.bar(
            moy, x="jour", y="courses_par_jour",
            title="Courses par jour (corrigé du nombre de jours)",
            labels={"jour": "", "courses_par_jour": "Courses par jour"},
            color_discrete_sequence=[BLEU],
        )
        st.plotly_chart(style(fig))

    quotidien = f.groupby("date")["nb_courses"].sum().reset_index()
    fig = px.area(
        quotidien, x="date", y="nb_courses",
        title="Évolution quotidienne",
        labels={"date": "", "nb_courses": "Courses"},
        color_discrete_sequence=[JAUNE],
    )
    st.plotly_chart(style(fig, 300))

with tab2:
    st.subheader("Combien coûte une course ?")
    a, b = st.columns(2)

    with a:
        h = f.groupby("heure").agg(
            n=("nb_courses", "sum"), fare=("sum_fare", "sum"), d=("sum_dist", "sum")
        ).reset_index()
        h["prix_moyen"] = h["fare"] / h["n"]
        h["distance_moyenne"] = h["d"] / h["n"]
        fig = go.Figure()
        fig.add_bar(x=h["heure"], y=h["prix_moyen"], name="Prix moyen ($)", marker_color=JAUNE)
        fig.add_scatter(
            x=h["heure"], y=h["distance_moyenne"], name="Distance moyenne (miles)",
            yaxis="y2", line=dict(color=BLEU, width=3),
        )
        fig.update_layout(
            title="Prix et distance moyens par heure",
            yaxis=dict(title="Prix ($)"),
            yaxis2=dict(title="Distance (miles)", overlaying="y", side="right"),
        )
        st.plotly_chart(style(fig, 420))

    with b:
        t = f.groupby("tranche").agg(n=("nb_courses", "sum"), fare=("sum_fare", "sum")).reset_index()
        t["prix_moyen"] = t["fare"] / t["n"]
        fig = px.bar(
            t, x="tranche", y="prix_moyen", text_auto=".1f",
            title="Prix moyen selon la distance",
            labels={"tranche": "", "prix_moyen": "Prix moyen ($)"},
            color="n", color_continuous_scale="YlOrBr",
        )
        fig.update_layout(coloraxis_colorbar_title="Courses")
        st.plotly_chart(style(fig, 420))

    st.info(
        "Le prix dépend surtout de la distance (corrélation de 0,95 mesurée avec Spark), "
        "et la distance dépend de l'heure : les courses de 4 h à 6 h du matin sont les plus longues."
    )

with tab3:
    st.subheader("Qui donne le plus de pourboire ?")
    st.warning(
        "Les pourboires en espèces ne sont pas enregistrés dans les données : "
        "ils apparaissent à 0 $. Seuls les paiements par carte donnent le vrai niveau."
    )
    a, b = st.columns(2)

    with a:
        g = f.groupby("mode_paiement").agg(
            n=("nb_courses", "sum"), t=("sum_tip_pct", "sum")
        ).reset_index()
        g["pourboire_pct"] = g["t"] / g["n"]
        fig = px.bar(
            g, x="mode_paiement", y="pourboire_pct", color="mode_paiement",
            text_auto=".1f", color_discrete_sequence=PALETTE,
            title="Pourboire moyen (% du prix) par mode de paiement",
            labels={"mode_paiement": "", "pourboire_pct": "Pourboire (%)"},
        )
        fig.update_layout(showlegend=False)
        st.plotly_chart(style(fig, 400))

    with b:
        fig = px.pie(
            g, names="mode_paiement", values="n", hole=0.55,
            color_discrete_sequence=PALETTE,
            title="Répartition des modes de paiement",
        )
        st.plotly_chart(style(fig, 400))

    if carte.empty:
        st.info("Sélectionne « Carte » dans les filtres pour voir le pourboire par heure.")
    else:
        th = carte.groupby("heure").agg(n=("nb_courses", "sum"), t=("sum_tip_pct", "sum")).reset_index()
        th["pct"] = th["t"] / th["n"]
        fig = px.line(
            th, x="heure", y="pct", markers=True,
            title="Pourboire moyen par heure (paiements par carte)",
            labels={"heure": "Heure", "pct": "Pourboire (%)"},
        )
        fig.update_traces(line_color=JAUNE, line_width=3)
        st.plotly_chart(style(fig, 320))

st.caption("Pipeline : Parquet brut → nettoyage Spark (−6,98 %) → cube agrégé → Streamlit + Plotly")
