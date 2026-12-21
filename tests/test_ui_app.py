"""Interface : l'application ui/app.py exécutée par AppTest, comme Streamlit, sans navigateur.

httpx est remplacé par un faux : aucune API réelle n'est appelée.
"""
from pathlib import Path

import httpx
import pytest
from test_ui import reponse_api

from ui.affichage import kwh

AppTest = pytest.importorskip("streamlit.testing.v1").AppTest
APP = str(Path(__file__).resolve().parent.parent / "ui" / "app.py")


class FausseReponse:
    def __init__(self, code: int, corps: dict):
        self.status_code = code
        self._corps = corps

    def json(self) -> dict:
        return self._corps


SANTE = {"status": "ok", "modele_charge": True, "premiere_date": "2016-01-08", "derniere_date": "2017-12-31"}


def test_api_injoignable_un_message_clair(monkeypatch):
    def refuse(*args, **kwargs):
        raise httpx.ConnectError("refusé")

    monkeypatch.setattr(httpx, "get", refuse)
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert "injoignable" in at.error[0].value


def test_sans_cle_le_bouton_est_desactive(monkeypatch):
    monkeypatch.setattr(httpx, "get", lambda *a, **k: FausseReponse(200, SANTE))
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert at.button[0].disabled
    assert "clé API" in at.info[0].value


def test_une_prevision_affiche_le_total_et_l_erreur_du_jour(monkeypatch):
    monkeypatch.setattr(httpx, "get", lambda *a, **k: FausseReponse(200, SANTE))
    monkeypatch.setattr(httpx, "post", lambda *a, **k: FausseReponse(200, reponse_api()))
    at = AppTest.from_file(APP, default_timeout=30).run()
    at.sidebar.text_input[1].input("une-cle").run()
    at.button[0].click().run()
    assert not at.exception
    valeurs = {m.label: m.value for m in at.metric}
    assert valeurs["Total prévu"] == kwh(reponse_api()["total_prevu_kwh"])
    assert valeurs["Erreur moyenne (MAE) du jour"] == "10.0 kWh"


def test_une_mauvaise_cle_est_signalee(monkeypatch):
    monkeypatch.setattr(httpx, "get", lambda *a, **k: FausseReponse(200, SANTE))
    refus = FausseReponse(401, {"detail": "Clé API absente ou invalide"})
    monkeypatch.setattr(httpx, "post", lambda *a, **k: refus)
    at = AppTest.from_file(APP, default_timeout=30).run()
    at.sidebar.text_input[1].input("mauvaise").run()
    at.button[0].click().run()
    assert "401" in at.error[0].value
