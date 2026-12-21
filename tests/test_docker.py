"""Livraison : l'image et docker compose, vérifiés sans lancer Docker.

docker build tourne dans la CI ; ici on vérifie ce qui ferait échouer le lancement
sur une machine propre (secret copié, mauvaise adresse, versions différentes...).
"""
import re
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parent.parent
yaml = pytest.importorskip("yaml")


def lire(nom: str) -> str:
    return (RACINE / nom).read_text(encoding="utf-8")


def versions(nom: str) -> dict:
    """{bibliothèque: version} pour chaque ligne « nom==version » d'un fichier requirements."""
    paires = re.findall(r"^([A-Za-z0-9_.\-\[\]]+)==([^\s#]+)", lire(nom), flags=re.MULTILINE)
    return dict(paires)


def compose() -> dict:
    return yaml.safe_load(lire("docker-compose.yml"))


def test_l_image_ne_contient_ni_secret_ni_donnees():
    ignore = lire(".dockerignore").split()
    for chemin in (".env", "data/", "models/", ".git/", ".venv/"):
        assert chemin in ignore
    assert ".env" not in re.findall(r"^COPY\s+(\S+)", lire("Dockerfile"), flags=re.MULTILINE)


def test_l_api_ecoute_toutes_les_interfaces():
    assert '"0.0.0.0"' in lire("Dockerfile")
    assert "--server.address=0.0.0.0" in compose()["services"]["ui"]["command"]


def test_l_application_ne_tourne_pas_en_root():
    assert re.search(r"^USER\s+(?!root)\w+", lire("Dockerfile"), flags=re.MULTILINE)


def test_l_image_a_les_memes_versions_que_le_developpement():
    image, dev = versions("requirements-docker.txt"), versions("requirements.txt")
    assert image, "requirements-docker.txt doit figer ses versions avec =="
    for bibliotheque, version in image.items():
        assert dev.get(bibliotheque) == version, f"{bibliotheque} : versions différentes"


def test_l_image_n_embarque_pas_les_outils_de_developpement():
    for outil in ("pytest", "jupyter", "dvc", "ruff"):
        assert outil not in versions("requirements-docker.txt")


def test_compose_monte_le_modele_en_lecture_seule_et_lit_le_secret_dans_env():
    api = compose()["services"]["api"]
    assert api["env_file"] == ".env"
    assert "./models:/app/models:ro" in api["volumes"]
    assert "./data:/app/data:ro" in api["volumes"]


def test_l_interface_attend_que_l_api_soit_prete():
    services = compose()["services"]
    assert "/health" in " ".join(services["api"]["healthcheck"]["test"])
    assert services["ui"]["depends_on"]["api"]["condition"] == "service_healthy"
    assert services["ui"]["environment"]["API_URL"] == "http://api:8000"
