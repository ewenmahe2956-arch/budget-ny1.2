import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os

# Mois et catégories (comme ton document)
months = ["Mars", "Avril", "Mai", "Juin", "Juillet", "Août", "Septembre", "Octobre", "Novembre", "Décembre"]
revenues_cat = ["Salaire", "CAF", "Chomage"]
expenses_cat = ["Loyer", "Électricité", "Internet", "Assurance automobile", "Forfait tel", 
                "Apple", "Netflix", "Disney +", "Courses", "Essence", "Grosse depense"]

# Fichier CSV pour sauvegarder les données (persistant)
DATA_FILE = "budget_data.csv"

# Charger ou initialiser les données
if os.path.exists(DATA_FILE):
    df = pd.read_csv(DATA_FILE, index_col=0)
else:
    # DataFrame vide au départ
    data = {m: {cat: 0.0 for cat in revenues_cat + expenses_cat} for m in months}
    df = pd.DataFrame(data).T  # Transposé pour avoir mois en lignes
    df.index.name = "Mois"

st.title("Gestion Budget Mensuel - Objectif New York 1500 €")

# Sélection du mois
selected_month = st.selectbox("Choisis le mois à modifier", months)

# Revenus
st.subheader("Revenus")
revenues = {}
col1, col2 = st.columns(2)
for i, cat in enumerate(revenues_cat):
    with (col1 if i < len(revenues_cat)/2 else col2):
        revenues[cat] = st.number_input(cat, value=float(df.at[selected_month, cat]), step=0.01, key=f"rev_{cat}_{selected_month}")

# Dépenses
st.subheader("Dépenses")
expenses = {}
col3, col4 = st.columns(2)
for i, cat in enumerate(expenses_cat):
    with (col3 if i < len(expenses_cat)/2 else col4):
        expenses[cat] = st.number_input(cat, value=float(df.at[selected_month, cat]), step=0.01, key=f"exp_{cat}_{selected_month}")

# Bouton sauvegarde
if st.button("Enregistrer ce mois"):
    for cat, val in revenues.items():
        df.at[selected_month, cat] = val
    for cat, val in expenses.items():
        df.at[selected_month, cat] = val
    df.to_csv(DATA_FILE)
    st.success(f"Données pour {selected_month} enregistrées ! 🎉")

# Calculs
df["Total Revenus"] = df[revenues_cat].sum(axis=1)
df["Total Dépenses"] = df[expenses_cat].sum(axis=1)
df["Bénéfice/Perte"] = df["Total Revenus"] - df["Total Dépenses"]
df["Mise Livret A (50%)"] = df["Bénéfice/Perte"] * 0.5

# Cumul
initial = -1925.35  # du document
cumul = [initial]
for m in months:
    cumul.append(cumul[-1] + df.at[m, "Mise Livret A (50%)"])
df["Cumul Économies"] = cumul[1:]  # sans le initial

objectif = 1500.0
progress = df["Cumul Économies"].iloc[-1]
reste = objectif - progress

st.subheader("Résumé")
st.dataframe(df[["Total Revenus", "Total Dépenses", "Bénéfice/Perte", "Mise Livret A (50%)", "Cumul Économies"]].style.format("€{:.2f}"))

st.metric("Cumul actuel", f"€{progress:.2f}", delta=f"€{reste:.2f} restant pour 1500 €")

# Graphique 1 : Barres mensuelles + ligne cumul (Plotly = interactif)
fig1 = go.Figure()

fig1.add_trace(go.Bar(
    x=months,
    y=df["Mise Livret A (50%)"],
    name="Mise Livret A mensuelle",
    marker_color="royalblue"
))

fig1.add_trace(go.Scatter(
    x=months,
    y=df["Cumul Économies"],
    name="Cumul Économies",
    mode="lines+markers",
    line=dict(color="red", width=3),
    yaxis="y2"
))

fig1.add_hline(y=objectif, line_dash="dash", line_color="green", annotation_text="Objectif 1500 €")

fig1.update_layout(
    title="Progression vers New York",
    xaxis_title="Mois",
    yaxis_title="Montant mensuel (€)",
    yaxis2=dict(title="Cumul (€)", overlaying="y", side="right"),
    legend=dict(x=0.01, y=0.99),
    height=500
)

st.plotly_chart(fig1, use_container_width=True)

# Graphique 2 : Dépenses par catégorie (pie chart pour un mois)
st.subheader(f"Dépenses détaillées - {selected_month}")
month_exp = df.loc[selected_month, expenses_cat]
if month_exp.sum() > 0:
    fig2 = px.pie(values=month_exp, names=month_exp.index, title=f"Répartition dépenses {selected_month}")
    st.plotly_chart(fig2, use_container_width=True)
else:
    st.info("Pas de dépenses enregistrées ce mois.")