"""Tests de comportement du modèle : ce qu'il a appris, et pas seulement si le code tourne.

Le faux bâtiment de conftest.py est un bureau occupé en semaine de 7 h à 19 h.
Un modèle qui a appris quelque chose d'utile doit le retrouver.
"""
from datetime import date

import pytest

from monprojet.predict import Previsionniste

MARDI = date(2017, 8, 15)
SAMEDI = date(2017, 8, 19)
JOURNEE = range(9, 17)      # 9 h à 16 h : bureau occupé
NUIT = range(0, 5)          # 0 h à 4 h : bureau vide


@pytest.fixture(scope="module")
def prev(metriques):
    return Previsionniste.charger()


def moyenne(res: dict, heures) -> float:
    valeurs = [h["prevision_kwh"] for h in res["heures"] if int(h["heure"][11:13]) in heures]
    return sum(valeurs) / len(valeurs)


def test_un_jour_ouvre_consomme_plus_le_jour_que_la_nuit(prev):
    res = prev.prevoir(MARDI)
    assert moyenne(res, JOURNEE) > moyenne(res, NUIT) * 1.3


def test_un_samedi_consomme_moins_qu_un_jour_ouvre(prev):
    assert moyenne(prev.prevoir(SAMEDI), JOURNEE) < moyenne(prev.prevoir(MARDI), JOURNEE)


def test_le_pic_tombe_pendant_les_heures_de_bureau(prev):
    pic = prev.prevoir(MARDI)["pic"]["heure"]
    assert 7 <= int(pic[11:13]) <= 19


def test_la_meme_demande_donne_la_meme_prevision(prev):
    assert prev.prevoir(MARDI) == prev.prevoir(MARDI)


def test_l_ordre_des_colonnes_de_l_historique_ne_change_rien(prev):
    # prevoir() doit choisir les variables par leur nom, pas par leur position
    inverse = prev.historique[list(reversed(prev.historique.columns))]
    autre = Previsionniste(prev.modele, prev.features, inverse, prev.nom_modele)
    assert autre.prevoir(MARDI) == prev.prevoir(MARDI)


def test_les_previsions_restent_plausibles(prev):
    maximum = prev.historique["consommation_kwh"].max()
    for jour in (MARDI, SAMEDI, date(2017, 12, 25)):
        for h in prev.prevoir(jour)["heures"]:
            assert 0 <= h["prevision_kwh"] <= 1.5 * maximum
