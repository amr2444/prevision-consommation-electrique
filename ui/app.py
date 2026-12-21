"""Interface Streamlit : la courbe de consommation prévue pour un jour choisi.

Lancement : python -m streamlit run ui/app.py
(l'API doit tourner : uvicorn monprojet.api.main:app --env-file .env)
"""
import os
import sys
from datetime import date
from pathlib import Path

import httpx
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))   # pour trouver affichage.py, où que l'on lance
from affichage import erreurs_du_jour, kwh, nom_fichier_csv, tableau_heures  # noqa: E402

st.set_page_config(page_title="Prévision de consommation", page_icon="⚡", layout="wide")
st.title("Prévision de la consommation électrique")

with st.sidebar:
    url = st.text_input("URL de l'API", os.getenv("API_URL", "http://localhost:8000"))
    cle = st.text_input("Clé API", type="password")
    st.caption("La clé est celle du fichier .env de l'API. Elle n'est jamais affichée.")


def sante(url: str) -> dict | None:
    """Pas de cache : si l'API démarre après l'interface, un simple rechargement suffit."""
    try:
        return httpx.get(f"{url}/health", timeout=5).json()
    except (httpx.HTTPError, ValueError):
        return None


etat = sante(url)
if etat is None:
    st.error("API injoignable : l'API est-elle lancée, et l'URL est-elle juste ?")
    st.stop()
if not etat["modele_charge"]:
    st.warning("L'API tourne, mais aucun modèle n'est chargé : lancez `python -m monprojet.train`.")
    st.stop()

premiere = date.fromisoformat(etat["premiere_date"])
derniere = date.fromisoformat(etat["derniere_date"])
jour = st.date_input(
    "Jour à prévoir",
    value=date(2017, 8, 15) if premiere <= date(2017, 8, 15) <= derniere else derniere,
    min_value=premiere,
    max_value=derniere,
)
st.caption("Les dates à partir du 1er juillet 2017 n'ont pas servi à l'entraînement (période de test).")

if not cle:
    st.info("Entrez la clé API dans la barre de gauche pour lancer une prévision.")

if st.button("Prévoir", type="primary", disabled=not cle):
    try:
        r = httpx.post(f"{url}/v1/prevision", json={"date": jour.isoformat()},
                       headers={"X-API-Key": cle}, timeout=30)
    except httpx.HTTPError:
        st.error("API injoignable.")
        st.stop()
    if r.status_code == 401:
        st.error("Clé API refusée (401) : vérifiez la clé dans la barre de gauche.")
        st.stop()
    if r.status_code != 200:
        st.warning(f"L'API a refusé la demande (erreur {r.status_code}) : {r.json().get('detail')}")
        st.stop()

    res = r.json()
    courbes = tableau_heures(res)
    erreurs = erreurs_du_jour(courbes)

    c1, c2, c3 = st.columns(3)
    c1.metric("Total prévu", kwh(res["total_prevu_kwh"]))
    c2.metric("Pic prévu", kwh(res["pic"]["prevision_kwh"]), f"à {res['pic']['heure'][-5:]}",
              delta_color="off")
    if erreurs is not None:
        c3.metric("Erreur moyenne (MAE) du jour", f"{erreurs['mae_modele']:.1f} kWh",
                  f"baseline : {erreurs['mae_baseline']:.1f} kWh", delta_color="off")

    if res["periode"] != "test":
        st.info("Ce jour a servi à l'entraînement : la prévision paraît meilleure qu'en conditions réelles.")

    st.subheader(f"{res['batiment']} · {res['date']} · modèle : {res['modele']}")
    st.line_chart(courbes, y_label="kWh", x_label="heure")
    with st.expander("Tableau heure par heure"):
        st.dataframe(courbes, use_container_width=True)
    st.download_button("Télécharger la prévision (CSV)", courbes.to_csv().encode("utf-8"),
                       file_name=nom_fichier_csv(res), mime="text/csv")
