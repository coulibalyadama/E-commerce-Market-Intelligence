
import os
import requests
import streamlit as st

from frontend.charting import build_bar_chart

API_URL = os.getenv("API_URL", "http://localhost:8000").rstrip("/")

st.set_page_config(
    page_title="E-commerce Market Intelligence",
    page_icon="📊",
    layout="wide"
)


@st.cache_data(ttl=300)
def load_ebay_categories() -> list[str]:
    response = requests.get(f"{API_URL}/categories", timeout=10)
    response.raise_for_status()
    return response.json()


@st.cache_data(ttl=60)
def load_category_performance(category: str) -> list[dict]:
    response = requests.get(
        f"{API_URL}/category-performance",
        params={"category": category},
        timeout=10
    )
    response.raise_for_status()
    return response.json()


def render_chat_message(message: dict) -> None:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# ---------- STYLE ET CONFIGURATION ----------

st.title("📊 E-commerce Market Intelligence")
st.caption("AI-powered market analysis and business intelligence")

# Vérification de l'API
try:
    response = requests.get(f"{API_URL}/health", timeout=5)
    api_available = response.status_code == 200
except requests.RequestException:
    api_available = False

selected_category = None

with st.sidebar:
    st.header("Configuration")

    if api_available:
        st.success("Agent API connected")
    else:
        st.error("Agent API unavailable")

    st.divider()
    st.subheader("Analyse d'une catégorie eBay")

    if api_available:
        try:
            categories = load_ebay_categories()
        except requests.RequestException as error:
            st.error(f"Impossible de charger les catégories eBay : {error}")
        else:
            if categories:
                selected_category = st.selectbox(
                    "Catégorie",
                    categories
                )
            else:
                st.info("Aucune catégorie eBay disponible.")

    st.divider()

    st.subheader("Suggested questions")

    examples = [
        "Quelles sont les cinq catégories les plus chères ?",
        "Quels produits présentent les plus fortes variations de prix ?"
    ]
    if selected_category:
        examples.insert(
            1,
            f"Analyse les performances de la catégorie {selected_category}."
        )

    for question in examples:
        if st.button(question, use_container_width=True):
            st.session_state.pending_question = question

    st.divider()
    st.caption("Market Analyst Agent")


if selected_category:
    st.divider()
    st.subheader(f"Performances eBay — {selected_category}")

    try:
        category_rows = load_category_performance(selected_category)
    except requests.RequestException as error:
        st.error(f"Impossible de charger les métriques : {error}")
    else:
        if not category_rows:
            st.info("Aucune métrique disponible pour cette catégorie.")
        else:
            currencies = sorted({
                row["currency"]
                for row in category_rows
                if row.get("currency")
            })

            if currencies:
                currency = st.selectbox(
                    "Devise",
                    currencies,
                    key="category_currency"
                )
                metrics = next(
                    row for row in category_rows
                    if row["currency"] == currency
                )

                columns = st.columns(5)
                columns[0].metric(
                    "Produits uniques",
                    metrics["unique_products"]
                )
                columns[1].metric(
                    "Observations",
                    metrics["observation_count"]
                )
                columns[2].metric(
                    "Prix moyen",
                    f"{metrics['average_price']:.2f} {currency}"
                )
                columns[3].metric(
                    "Prix minimum",
                    f"{metrics['minimum_price']:.2f} {currency}"
                )
                columns[4].metric(
                    "Prix maximum",
                    f"{metrics['maximum_price']:.2f} {currency}"
                )

                st.altair_chart(
                    build_bar_chart(
                        {
                            "Indicateur": [
                                "Minimum",
                                "Moyenne",
                                "Maximum"
                            ],
                            "Prix": [
                                metrics["minimum_price"],
                                metrics["average_price"],
                                metrics["maximum_price"]
                            ]
                        },
                        "Indicateur",
                        "Prix",
                        f"Prix ({currency})"
                    ),
                    width="stretch"
                )


# ---------- HISTORIQUE DE CONVERSATION ----------

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    render_chat_message(message)


# ---------- ENVOI D'UNE QUESTION ----------

question = st.chat_input("Pose une question sur ton marché e-commerce...")

if "pending_question" in st.session_state:
    question = st.session_state.pop("pending_question")

if question:
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Analyzing market data..."):
            try:
                response = requests.post(
                    f"{API_URL}/chat",
                    json={"question": question},
                    timeout=180
                )
                response.raise_for_status()

                result = response.json()
                answer = result["answer"]
                st.markdown(answer)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

            except requests.RequestException as error:
                error_message = f"Unable to contact the agent API: {error}"
                st.error(error_message)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": error_message
                })

# ---------- ACTIONS ----------

if st.session_state.messages:
    if st.sidebar.button("Clear conversation"):
        st.session_state.messages = []
        st.rerun()
