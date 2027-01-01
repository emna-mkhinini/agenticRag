# Interface : streamlit run app.py
import uuid

import streamlit as st

from src.agent import creer_agent, poser_question
from src.traces import lire_etapes

NOMS_OUTILS = {
    "rechercher_sql": "Base de données",
    "rechercher_documents": "Documents PDF",
    "rechercher_web": "Web",
    "demander_conseiller": "Agent conseiller",
}

st.set_page_config(page_title="UniGuide", page_icon="🎓")


# L'agent est cree une seule fois
@st.cache_resource(show_spinner="Chargement de l'agent...")
def charger_agent():
    return creer_agent()


def nouvelle_conversation():
    st.session_state.conversation = str(uuid.uuid4())
    st.session_state.historique = []


# Affiche ce que l'agent a fait pour trouver la reponse
def afficher_etapes(etapes):
    if not etapes:
        return

    with st.expander("Étapes de l'agent"):
        for etape in etapes:
            if "action" in etape:
                nom = NOMS_OUTILS.get(etape["action"], etape["action"])
                recherche = etape["recherche"].get("question", "")
                st.markdown(f"**Recherche : {nom}**")
                st.write(recherche)
            else:
                st.code(etape["resultat"], language=None, wrap_lines=True)


if "conversation" not in st.session_state:
    nouvelle_conversation()

with st.sidebar:
    st.header("UniGuide")
    st.write("L'assistant cherche dans trois sources :")
    st.write("- Base de données (étudiants fictifs)")
    st.write("- Documents PDF officiels")
    st.write("- Web")
    st.button("Nouvelle conversation", on_click=nouvelle_conversation)

st.title("🎓 UniGuide")
st.caption("Assistant sur les études universitaires en Tunisie")

agent = charger_agent()

for echange in st.session_state.historique:
    with st.chat_message(echange["role"]):
        st.markdown(echange["texte"])
        afficher_etapes(echange["etapes"])

question = st.chat_input("Pose ta question")

if question:
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Recherche en cours..."):
            messages = poser_question(
                agent, question, st.session_state.conversation
            )

        reponse = messages[-1].content
        etapes = lire_etapes(messages)

        st.markdown(reponse)
        afficher_etapes(etapes)

    st.session_state.historique += [
        {"role": "user", "texte": question, "etapes": []},
        {"role": "assistant", "texte": reponse, "etapes": etapes},
    ]