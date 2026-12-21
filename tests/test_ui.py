"""Interface : la mise en forme de la réponse de l'API, sans Streamlit (ui/affichage.py).

L'application elle-même est testée dans test_ui_app.py.
"""
from ui.affichage import erreurs_du_jour, kwh, nom_fichier_csv, tableau_heures


def reponse_api(reel=True) -> dict:
    heures = [{"heure": f"2017-08-15T{h:02d}:00", "prevision_kwh": 100.0 + h, "baseline_kwh": 90.0 + h,
               "reel_kwh": (110.0 + h) if reel else None} for h in range(24)]
    return {"batiment": "Hog_office_Betsy", "date": "2017-08-15", "modele": "gradient_boosting",
            "periode": "test", "total_prevu_kwh": sum(x["prevision_kwh"] for x in heures),
            "pic": {"heure": "2017-08-15T23:00", "prevision_kwh": 123.0}, "heures": heures}


# --- La mise en forme -----------------------------------------------------------------

def test_le_tableau_a_24_lignes_et_des_noms_lisibles():
    t = tableau_heures(reponse_api())
    assert len(t) == 24
    assert list(t.columns) == ["Prévision", "Consommation réelle", "Baseline (J-7)"]
    assert t.index[0] == "00:00" and t.index[-1] == "23:00"


def test_les_erreurs_du_jour_calculees_a_la_main():
    # prévision = réel - 10 à chaque heure, baseline = réel - 20 : MAE 10 et 20, gain 50 %
    assert erreurs_du_jour(tableau_heures(reponse_api())) == {"mae_modele": 10.0, "mae_baseline": 20.0,
                                                              "gain": 0.5}


def test_sans_consommation_reelle_pas_d_erreur_affichee():
    assert erreurs_du_jour(tableau_heures(reponse_api(reel=False))) is None


def test_format_des_kwh_et_du_fichier():
    assert kwh(27184.4) == "27 184 kWh"
    assert nom_fichier_csv(reponse_api()) == "prevision_Hog_office_Betsy_2017-08-15.csv"
