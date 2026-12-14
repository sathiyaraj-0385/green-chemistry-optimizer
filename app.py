import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Green Chemistry Optimizer",
    page_icon="🌿",
    layout="wide"
)

st.title("🌿 AI-Powered Green Chemistry Optimizer")
st.write(
    "A data-based prototype for comparing selected chemical "
    "reactions using green chemistry metrics."
)

reactions = {
    "R001": {
        "name": "Direct Esterification",
        "reactants": "Acetic acid + 2-Phenylethanol",
        "product": "2-Phenylethyl acetate + Water",
        "solvent": "Solvent-free",
        "temperature": "80 °C",
        "time": "30 min",
        "yield": 99.0,
        "atom_economy": 90.12,
        "catalyst": "Zirconocene complex 1",
        "reference": "Tang et al., Green Chemistry, 2017"
    },
    "R002": {
        "name": "Esterification",
        "reactants": "Benzoic acid + Ethanol",
        "product": "Ethyl benzoate + Water",
        "solvent": "Solvent-free",
        "temperature": "Room Temperature",
        "time": "30 min",
        "yield": 96.0,
        "atom_economy": 89.29,
        "catalyst": "Chitosan-IL6",
        "reference": "Kakati and Awasthi, RSC Advances, 2024"
    }
}

st.header("1. Select a Reaction")

reaction_id = st.selectbox(
    "Choose Reaction ID",
    ["R001", "R002"]
)

r = reactions[reaction_id]

e_factor = (100 - r["atom_economy"]) / r["atom_economy"]
pmi = 100 / r["atom_economy"]

st.header("2. Reaction Details")

col1, col2 = st.columns(2)

with col1:
    st.write("**Reaction Name:**", r["name"])
    st.write("**Reactants:**", r["reactants"])
    st.write("**Product:**", r["product"])
    st.write("**Solvent:**", r["solvent"])

with col2:
    st.write("**Temperature:**", r["temperature"])
    st.write("**Reaction Time:**", r["time"])
    st.write("**Catalyst:**", r["catalyst"])
    st.write("**Reference:**", r["reference"])

st.header("3. Green Chemistry Metrics")

m1, m2, m3, m4 = st.columns(4)

m1.metric("Yield", f'{r["yield"]:.2f}%')
m2.metric("Atom Economy", f'{r["atom_economy"]:.2f}%')
m3.metric("E-Factor (theoretical)", f"{e_factor:.2f}")
m4.metric("PMI (theoretical)", f"{pmi:.2f}")

st.caption(
    "E-Factor and PMI shown here are theoretical reaction-only "
    "estimates derived from atom economy. They are not full-process "
    "measurements. Energy and waste data are not yet available."
)

st.header("4. Reaction Comparison")

comparison = pd.DataFrame({
    "Reaction ID": ["R001", "R002"],
    "Yield (%)": [99.0, 96.0],
    "Atom Economy (%)": [90.12, 89.29]
})

st.dataframe(comparison, use_container_width=True)

st.bar_chart(
    comparison.set_index("Reaction ID"),
    stack=False
)

st.header("5. Rule-Based Recommendation")

if reaction_id == "R001":
    st.success(
        "R001 has higher yield and atom economy in the available data. "
        "However, it operates at 80 °C."
    )
else:
    st.info(
        "R002 operates at room temperature, which may offer an "
        "energy-saving advantage. Its yield and atom economy are "
        "slightly lower than R001."
    )

st.warning(
    "Overall environmental superiority cannot be confirmed without "
    "complete energy, waste, catalyst and process data."
)

st.write("**Prototype status:** Database-based, rule-driven analysis.")
