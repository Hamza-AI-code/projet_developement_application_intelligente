"""TP8 · sprint 1 : la sortie structurée, testée avec un faux LLM (ni Ollama, ni réseau)."""
import json

import pytest

from maintai import llm
from maintai.llm import Incident, extraire_incident

VALIDE = '{"machine": "presse 3", "symptomes": ["surchauffe"], "urgence": 3, "temperature_c": 85}'


def faux_llm(*reponses):
    """Un LLM qui rend les réponses données, dans l'ordre, et garde les consignes reçues."""
    restantes = list(reponses)
    consignes = []

    def appeler(consigne: str) -> str:
        consignes.append(consigne)
        return restantes.pop(0)

    appeler.consignes = consignes
    return appeler


def test_une_reponse_valide_donne_un_incident():
    incident = extraire_incident("la presse 3 chauffe, 85 °C", faux_llm(VALIDE))
    assert incident == Incident(machine="presse 3", symptomes=["surchauffe"], urgence=3, temperature_c=85)


def test_le_message_du_technicien_est_dans_la_consigne():
    appel = faux_llm(VALIDE)
    extraire_incident("la presse 3 chauffe, 85 °C", appel)
    assert "la presse 3 chauffe, 85 °C" in appel.consignes[0]


def test_une_reponse_invalide_est_renvoyee_une_fois_avec_l_erreur():
    appel = faux_llm(VALIDE.replace('"urgence": 3', '"urgence": 7'), VALIDE)
    incident = extraire_incident("la presse 3 chauffe", appel)
    assert incident.urgence == 3
    assert len(appel.consignes) == 2
    assert "Réponse invalide" in appel.consignes[1]


def test_deux_reponses_invalides_donnent_une_erreur_claire():
    encadre = "```json\n" + VALIDE + "\n```"        # ce que rend qwen2.5:1.5b sans schéma imposé
    with pytest.raises(ValueError, match="JSON valide"):
        extraire_incident("la presse 3 chauffe", faux_llm(encadre, encadre))


@pytest.mark.parametrize("champ, valeur", [("symptomes", ["chauffe beaucoup"]), ("symptomes", []),
                                           ("symptomes", ["bruit", "fuite", "arret", "autre"]), ("urgence", 0),
                                           ("temperature_c", 500)])
def test_le_formulaire_refuse_les_valeurs_hors_regles(champ, valeur):
    donnees = json.loads(VALIDE) | {champ: valeur}
    with pytest.raises(ValueError):
        Incident.model_validate(donnees)


def test_la_temperature_peut_manquer():
    incident = Incident.model_validate_json('{"machine": "C2", "symptomes": ["bruit"], "urgence": 1}')
    assert incident.temperature_c is None


def test_l_appel_a_ollama_impose_le_schema_et_une_temperature_nulle(monkeypatch):
    envoye = {}

    class Reponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {"message": {"content": VALIDE}}

    def faux_post(url, json, timeout):
        envoye.update(url=url, corps=json)
        return Reponse()

    monkeypatch.setattr(llm.httpx, "post", faux_post)
    assert llm.ollama_incident("consigne") == VALIDE
    assert envoye["url"].endswith("/api/chat")
    assert envoye["corps"]["options"]["temperature"] == 0
    assert envoye["corps"]["format"] == Incident.model_json_schema()


def test_l_adresse_d_ollama_vient_de_l_environnement(monkeypatch):
    monkeypatch.setenv("MAINTAI_LLM_URL", "http://192.168.1.20:11434")
    vu = {}

    class Reponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {"message": {"content": "{}"}}

    monkeypatch.setattr(llm.httpx, "post", lambda url, json, timeout: vu.setdefault("url", url) and Reponse())
    llm.ollama("consigne")
    assert vu["url"] == "http://192.168.1.20:11434/api/chat"
def test_exercice1_un_faux_llm_ne_peut_pas_juger_l_extraction():
    """Exercice 1 : une réponse valide mais fausse passe tous les contrôles.

    Message : « fuite d'huile sous le tour T1, la flaque grandit, j'ai arrêté la machine ».
    Attendu par un humain : machine « tour T1 », urgence 3.
    Ce que rend qwen2.5:1.5b : machine « T1 », urgence 2. Le faux LLM rejoue cette réponse.
    """
    fausse_mais_valide = '{"machine": "T1", "symptomes": ["fuite"], "urgence": 2, "temperature_c": null}'
    incident = extraire_incident(
        "fuite d'huile sous le tour T1, la flaque grandit, j'ai arrêté la machine",
        faux_llm(fausse_mais_valide),
    )
    # Le test passe : Pydantic n'a rien à redire, et le faux LLM ne rend que ce qu'on lui a donné.
    assert incident.machine == "T1"
    assert incident.urgence == 2

def test_nettoyer_retire_l_encadre_json():
    encadre = "```json\n" + VALIDE + "\n```"
    assert llm.nettoyer(encadre) == VALIDE
    assert llm.nettoyer(VALIDE) == VALIDE          # un JSON déjà propre n'est pas modifié
    brut = faux_llm(encadre)("consigne")
    assert Incident.model_validate_json(llm.nettoyer(brut)).urgence == 3


def test_plusieurs_symptomes_sont_gardes():
    """Exercice 4 : « chauffe et vibre » garde les deux symptômes."""
    reponse = VALIDE.replace('["surchauffe"]', '["surchauffe", "vibration"]')
    incident = extraire_incident("la presse 3 chauffe et vibre", faux_llm(reponse))
    assert incident.symptomes == ["surchauffe", "vibration"]


def test_le_schema_envoye_a_ollama_borne_la_liste():
    """Exercice 4 : la limite de longueur part dans le schéma JSON envoyé à Ollama."""
    champ = Incident.model_json_schema()["properties"]["symptomes"]
    assert champ["type"] == "array"
    assert champ["minItems"] == 1
    assert champ["maxItems"] == 3
