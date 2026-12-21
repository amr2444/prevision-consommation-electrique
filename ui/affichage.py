"""Mise en forme de la réponse de l'API pour l'interface.

Ces fonctions ne dépendent pas de Streamlit : elles se testent seules (tests/test_ui.py).
"""
import pandas as pd

NOMS_COURBES = {
    "prevision_kwh": "Prévision",
    "reel_kwh": "Consommation réelle",
    "baseline_kwh": "Baseline (J-7)",
}


def tableau_heures(reponse: dict) -> pd.DataFrame:
    """Les 24 heures de la réponse, indexées par « HH:MM », avec des noms de colonnes lisibles."""
    df = pd.DataFrame(reponse["heures"])
    df["heure"] = pd.to_datetime(df["heure"]).dt.strftime("%H:%M")
    return df.set_index("heure").rename(columns=NOMS_COURBES)[list(NOMS_COURBES.values())]


def erreurs_du_jour(tableau: pd.DataFrame) -> dict | None:
    """MAE du modèle et de la baseline sur la journée ; None si la consommation réelle manque."""
    reel = tableau["Consommation réelle"]
    if reel.isna().any():
        return None
    mae_modele = (tableau["Prévision"] - reel).abs().mean()
    mae_baseline = (tableau["Baseline (J-7)"] - reel).abs().mean()
    gain = 1 - mae_modele / mae_baseline if mae_baseline else 0.0
    return {"mae_modele": round(float(mae_modele), 1), "mae_baseline": round(float(mae_baseline), 1),
            "gain": round(float(gain), 3)}


def kwh(valeur: float) -> str:
    """27184.4 -> « 27 184 kWh » (espace comme séparateur des milliers)."""
    return f"{valeur:,.0f} kWh".replace(",", " ")


def nom_fichier_csv(reponse: dict) -> str:
    return f"prevision_{reponse['batiment']}_{reponse['date']}.csv"
