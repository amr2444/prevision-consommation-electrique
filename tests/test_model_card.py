"""Livraison : la fiche du modèle existe, elle est complète et dit la même chose que le code."""
from pathlib import Path

from monprojet import __version__, config
from monprojet.data import FEATURES

FICHE = Path(__file__).resolve().parent.parent / "docs" / "model_card.md"
SECTIONS = [
    "## Ce que fait le modèle",
    "## Données",
    "## Performances",
    "## Critère d'acceptation",
    "## Comportement vérifié",
    "## Limites",
    "## Usage prévu",
]


def texte() -> str:
    return FICHE.read_text(encoding="utf-8")


def test_la_fiche_a_toutes_ses_sections():
    for section in SECTIONS:
        assert section in texte(), f"section manquante : {section}"


def test_la_fiche_donne_la_version_du_code():
    assert f"Version : {__version__}" in texte()


def test_la_fiche_donne_le_seuil_du_code():
    assert f"{config.SEUIL_GAIN_MAE:.0%}".replace("%", " %") in texte()


def test_la_fiche_cite_le_batiment_et_toutes_les_variables():
    t = texte()
    assert config.BATIMENT in t
    for variable in FEATURES:
        assert f"`{variable}`" in t, f"variable absente de la fiche : {variable}"
