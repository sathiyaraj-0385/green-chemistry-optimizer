import streamlit as st
import pandas as pd
from additional_reactions import GENERAL_CHEMISTRY_INSTRUCTIONS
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

# Load reaction data from Excel
@st.cache_data
def load_reaction_data():
    reaction_df = pd.read_excel(
        "AI Green Chemistry Reaction Optimizer (1).xlsx",
        sheet_name="Reaction Database"
    )

    metrics_df = pd.read_excel(
        "AI Green Chemistry Reaction Optimizer (1).xlsx",
        sheet_name="Green Metrics"
    )

    reaction_df.columns = reaction_df.columns.str.strip().str.replace(r"\s+", " ", regex=True)
    
    metrics_df.columns = metrics_df.columns.str.strip().str.replace(r"\s+", " ", regex=True)
    metrics_df = metrics_df.dropna(subset=["Reaction ID"])
    metrics_df["Reaction ID"] = metrics_df["Reaction ID"].astype(str).str.strip()
    metrics_df = metrics_df.drop_duplicates(subset=["Reaction ID"], keep="first")
    metrics_lookup = metrics_df.set_index("Reaction ID").to_dict("index")

    reactions = {}

    for _, row in reaction_df.iterrows():
        rid = str(row["Reaction ID"]).strip()
        metrics = metrics_lookup.get(rid, {})

        reactions[rid] = {
            "name": row["Reaction name"],
            "reactants": row["Reactants"],
            "product": row["Product"],
            "solvent": row["Solvent"],
            "temperature": row["Temperature"],
            "time": row["Reaction Time"],
            "yield": float(row["Yield (%)"]),
            "atom_economy": float(metrics["Atom Economy (%)"]),
            "e_factor": float(metrics["E - Factor (Theoretical Values)"]),
            "pmi": float(metrics["PMI (Theoretical Values)"]),
            "catalyst": row["Catalyst"],
            "reference": row["Research Reference"]
        }

    return reactions
# Load solvent data from Excel
@st.cache_data
def load_solvent_data():
    solvent_df = pd.read_excel(
        "AI Green Chemistry Reaction Optimizer (1).xlsx",
        sheet_name="Solvent Database"
    )

    solvent_df.columns = solvent_df.columns.astype(str).str.strip()

    solvent_df = solvent_df.dropna(
        subset=["Solvent Name"]
    )

    return solvent_df

try:
    reactions = load_reaction_data()
    solvents = load_solvent_data()
except Exception as e:
    st.error("Unable to load Excel database.")
    st.error(str(e))
    st.stop()

st.header("1. Select a Reaction")

reaction_id = st.selectbox(
    "Choose Reaction ID",
    list(reactions.keys())
)

r = reactions[reaction_id]

e_factor = r["e_factor"]
pmi = r["pmi"]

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

st.info(
    f"Selected Reaction: {reaction_id} - {r['name']}"
)

st.write(f"Reported Yield: {r['yield']:.2f}%")
st.write(f"Atom Economy: {r['atom_economy']:.2f}%")

best_yield_id = max(
    reactions,
    key=lambda x: reactions[x]["yield"]
)

best_ae_id = max(
    reactions,
    key=lambda x: reactions[x]["atom_economy"]
)

st.write(f"Highest reported yield: {best_yield_id}")
st.write(f"Highest atom economy: {best_ae_id}")

st.warning(
    "Overall environmental superiority cannot be confirmed "
    "without complete energy, waste, catalyst and process data."
)

st.write("**Prototype status:** Database-based, rule-driven analysis.")
# 6. Gemini AI Chatbot
st.header("6. AI Green Chemistry Assistant")

st.write(
    "Ask questions about the selected reaction, "
    "green chemistry metrics, and reaction comparison."
)

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

for message in st.session_state.chat_history:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

user_question = st.chat_input(
    "Ask a question about green chemistry..."
)

if user_question:
    st.session_state.chat_history.append(
        {"role": "user", "content": user_question}
    )

    with st.chat_message("user"):
        st.markdown(user_question)

    reaction_context = f"""
    Current selected reaction ID: {reaction_id}
    Reaction details: {r}
    Theoretical E-factor: {e_factor:.4f}
    Theoretical PMI: {pmi:.4f}

    Available reaction database:
    {reactions}
    """

    conversation = "\n".join(
        [
            f'{m["role"]}: {m["content"]}'
            for m in st.session_state.chat_history[-8:]
        ]
    )

    prompt = f"""
    You are a Green Chemistry research assistant.

    Help the user understand chemical reactions,
    green chemistry principles, and reaction metrics.
Additional general chemistry knowledge:
{GENERAL_CHEMISTRY_INSTRUCTIONS}
    Use the following project data when answering:
    {reaction_context}

    Important instructions:
    
    - Explain in simple, clear language.
    - Use the selected reaction data when relevant.
    - Do not invent experimental results or references.
    - Clearly distinguish calculated values from reported values.
    - If information is unavailable, say so.
    - You may explain general chemistry concepts too.
- Never claim that data is complete unless all required metrics are available.
- Do not assume catalyst recovery or reuse unless supported by the database.
- E-factor and PMI calculated from atom economy are theoretical estimates only.
- Clearly state when information is missing or not experimentally verified.
- Calculate theoretical E-factor and PMI only using
  the formulas and values provided in the database.
- Do not state that yield is included in these
  calculations unless it actually is.
- Do not make unsupported claims about catalyst
  toxicity, biodegradability, or recyclability.
- Clearly distinguish database facts from general
  scientific knowledge.
    Conversation:
    {conversation}

    Answer the latest user question.
    """

    try:
        import time
        from google import genai

        client = genai.Client(
            api_key=st.secrets["GEMINI_API_KEY"]
        )

        with st.chat_message("assistant"):
            with st.spinner("Gemini is thinking..."):
                for attempt in range(3):
                    try:
                        response = client.models.generate_content(
                            model="gemini-3.5-flash-lite",
                            contents=prompt
                        )
                        answer = response.text
                        break
                    except Exception:
                        if attempt == 2:
                            raise
                        time.sleep(2 ** (attempt + 1))

            st.markdown(answer)

        st.session_state.chat_history.append(
            {"role": "assistant", "content": answer}
        )

    except Exception as e:
        st.error("Gemini is temporarily unavailable. Please try again later.")
        st.caption(str(e))
        # Load solvent data from Excel
solvents = pd.read_excel(
    "AI Green Chemistry Reaction Optimizer (1).xlsx",
    sheet_name="Solvent Database"
)
# 7. Solvent Database
st.header("7. Solvent Database")

st.write(
    "Explore solvent properties and compare "
    "their health, safety and environmental hazard scores."
)

st.dataframe(
    solvents,
    use_container_width=True,
    hide_index=True
)

st.subheader("Solvent Details")

selected_solvent = st.selectbox(
    "Choose a Solvent",
    solvents["Solvent Name"].tolist()
)

solvent_info = solvents[
    solvents["Solvent Name"] == selected_solvent
].iloc[0]

col1, col2, col3 = st.columns(3)

col1.metric("Health Hazard", solvent_info["Health Hazard"])
col2.metric("Safety Hazard", solvent_info["Safety Hazard"])
col3.metric("Environmental Impact", solvent_info["Environmental Impact"])

boiling_col = next(
    col for col in solvents.columns
    if str(col).strip().startswith("Boiling Point")
)
st.write("**Boiling Point:**", solvent_info[boiling_col])
st.write("**Reference:**", solvent_info["Reference"])
# 8. Material Input Data

st.header("8. Material Input Data")

material_df = pd.read_excel(
    "AI Green Chemistry Reaction Optimizer (1).xlsx",
    sheet_name="Material Input Data"
)

material_df.columns = (
    material_df.columns.astype(str).str.strip()
)

material_df["Reaction ID"] = (
    material_df["Reaction ID"].astype(str).str.strip()
)

st.write("Materials used in the selected reaction:")

selected_materials = material_df[
    material_df["Reaction ID"] == str(reaction_id)
]

st.dataframe(
    selected_materials,
    use_container_width=True,
    hide_index=True
)
# 9. Product Output Data

st.header("9. Product Output Data")

product_df = pd.read_excel(
    "AI Green Chemistry Reaction Optimizer (1).xlsx",
    sheet_name="Product Output Data"
)

product_df.columns = (
    product_df.columns.astype(str).str.strip()
)

product_df["Reaction ID"] = (
    product_df["Reaction ID"].astype(str).str.strip()
)

st.write("Product obtained from the selected reaction:")

selected_products = product_df[
    product_df["Reaction ID"] == str(reaction_id)
]

st.dataframe(
    selected_products,
    use_container_width=True,
    hide_index=True
)
