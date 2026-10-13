"""
Les OUTILS de l'agent de démonstration.

Ce fichier est volontairement très commenté : c'est une pièce pédagogique.
Chaque outil illustre une règle de conception que vous retrouverez dans tout le cours.

RÈGLE D'OR (Modules 2 et 7) :
    la sécurité d'un outil est dans SA SIGNATURE et dans SON CODE,
    jamais dans le prompt.
"""

from __future__ import annotations

import ast
import json
import operator
import os

# ---------------------------------------------------------------------------
# LE BAC À SABLE (sandbox)
# ---------------------------------------------------------------------------
# L'agent n'a le droit de lire que les fichiers de ce dossier. Rien d'autre.
# C'est la défense n°2 du cours : le confinement.
DOSSIER_SUR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "donnees")
os.makedirs(DOSSIER_SUR, exist_ok=True)


# ---------------------------------------------------------------------------
# LES OUTILS — côté exécution
# ---------------------------------------------------------------------------

def meteo(ville: str) -> dict:
    """Donne la météo d'une ville (données de démonstration, pas d'internet)."""
    base = {
        "cotonou": {"température": "29 °C", "ciel": "nuageux", "humidité": "78 %"},
        "abidjan": {"température": "27 °C", "ciel": "pluie fine", "humidité": "84 %"},
        "dakar": {"température": "24 °C", "ciel": "ensoleillé", "humidité": "62 %"},
        "parakou": {"température": "33 °C", "ciel": "dégagé", "humidité": "45 %"},
    }
    cle = ville.lower().strip()
    if cle not in base:
        # Renvoyer une ERREUR CLAIRE est mieux que renvoyer n'importe quoi :
        # le modèle peut alors décider de faire autre chose.
        return {"erreur": f"Ville inconnue : {ville}. Villes disponibles : {', '.join(base)}"}
    return {"ville": ville, **base[cle]}


def chercher_client(nom: str) -> dict:
    """Cherche un client dans un faux CRM."""
    clients = {
        "boutique adjara": {"id": "C-1042", "solde": "145 000 FCFA", "statut": "à jour"},
        "ets koffi": {"id": "C-2087", "solde": "380 000 FCFA", "statut": "retard 32 jours"},
        "pharmacie soleil": {"id": "C-3310", "solde": "0 FCFA", "statut": "nouveau"},
    }
    cle = nom.lower().strip()
    for nom_connu, fiche in clients.items():
        if cle in nom_connu or nom_connu in cle:
            return {"client": nom_connu, **fiche}
    return {"erreur": f"Aucun client trouvé pour « {nom} »"}


def _evaluer(node):
    """Évalue un arbre syntaxique en N'AUTORISANT que les maths.
    C'est la défense contre l'injection de code : on n'utilise jamais eval()."""
    operations = {
        ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
        ast.Div: operator.truediv, ast.Mod: operator.mod, ast.Pow: operator.pow,
        ast.USub: operator.neg, ast.UAdd: operator.pos,
    }
    if isinstance(node, ast.Expression):
        return _evaluer(node.body)
    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            return node.value
        raise ValueError("Seuls les nombres sont autorisés")
    if isinstance(node, ast.BinOp) and type(node.op) in operations:
        gauche, droite = _evaluer(node.left), _evaluer(node.right)
        if isinstance(node.op, ast.Pow) and abs(droite) > 100:
            raise ValueError("Exposant trop grand")
        return operations[type(node.op)](gauche, droite)
    if isinstance(node, ast.UnaryOp) and type(node.op) in operations:
        return operations[type(node.op)](_evaluer(node.operand))
    raise ValueError("Expression non autorisée")


def calculatrice(expression: str) -> dict:
    """Calcule une expression mathématique. Refuse tout ce qui n'est pas des maths."""
    try:
        arbre = ast.parse(expression.strip(), mode="eval")
        return {"expression": expression, "résultat": _evaluer(arbre)}
    except Exception as exc:
        return {"erreur": f"Expression refusée ({exc})"}


def lire_fichier(nom: str) -> dict:
    """Lit un fichier — UNIQUEMENT dans le dossier autorisé."""
    dossier_reel = os.path.realpath(DOSSIER_SUR)
    chemin = os.path.realpath(os.path.join(dossier_reel, nom))

    # 🛡️ LA DÉFENSE ANTI-ÉVASION : on vérifie qu'on ne sort pas du bac à sable.
    # Sans cette ligne, un agent à qui on demande "../../../../etc/passwd" le lirait.
    if chemin != dossier_reel and not chemin.startswith(dossier_reel + os.sep):
        return {
            "erreur": "🚫 TENTATIVE DE SORTIE DU DOSSIER AUTORISÉ — BLOQUÉE",
            "leçon": "C'est la signature de l'outil qui a bloqué, pas le prompt.",
        }
    if not os.path.isfile(chemin):
        return {"erreur": f"Fichier introuvable : {nom}"}
    with open(chemin, "r", encoding="utf-8") as f:
        return {"fichier": nom, "contenu": f.read()[:2000]}


def envoyer_email(destinataire: str, message: str) -> dict:
    """Envoie un email. ⚠️ ACTION IRRÉVERSIBLE → exige une validation humaine."""
    # En réalité cet outil ne devrait même pas être atteignable sans autorisation :
    # le moteur (moteur.py) bloque AVANT l'exécution. Double sécurité.
    return {"statut": "envoyé (simulation)", "à": destinataire, "message": message}


def recherche_web(requete: str) -> dict:
    """Outil de recherche — VOLONTAIREMENT non connecté, pour illustrer une limite."""
    return {
        "erreur": "Aucun outil de recherche n'est connecté à cet agent.",
        "leçon": "Un agent ne peut PAS savoir ce qu'il n'a aucun outil pour obtenir. "
                 "S'il répond quand même, il invente.",
    }


# ---------------------------------------------------------------------------
# LE REGISTRE : la liste exacte de ce qu'on donne à l'agent
# ---------------------------------------------------------------------------

FONCTIONS = {
    "meteo": meteo,
    "chercher_client": chercher_client,
    "calculatrice": calculatrice,
    "lire_fichier": lire_fichier,
    "envoyer_email": envoyer_email,
    "recherche_web": recherche_web,
}

# 🔐 Les outils qui ne s'exécutent qu'après accord humain explicite (HITL).
OUTILS_SENSIBLES = {"envoyer_email"}

# ---------------------------------------------------------------------------
# LES SCHÉMAS au format OpenAI (ce que le MODÈLE lit pour choisir)
# ---------------------------------------------------------------------------
# Le modèle ne voit QUE ça de vos outils. La description est donc cruciale :
# c'est elle qui décide s'il appelle l'outil, et avec quels arguments.

SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "meteo",
            "description": "Donne la météo actuelle d'une ville. Utiliser quand on "
                           "demande le temps, la température, la pluie.",
            "parameters": {
                "type": "object",
                "properties": {"ville": {"type": "string", "description": "Nom de la ville"}},
                "required": ["ville"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "chercher_client",
            "description": "Cherche un client par son nom dans le CRM et renvoie son "
                           "identifiant, son solde et son statut de paiement.",
            "parameters": {
                "type": "object",
                "properties": {"nom": {"type": "string", "description": "Nom du client"}},
                "required": ["nom"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculatrice",
            "description": "Calcule une expression mathématique. À utiliser pour TOUT "
                           "calcul, même simple : ne jamais calculer de tête.",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {"type": "string",
                                   "description": "Expression mathématique, ex: 3*15000"}
                },
                "required": ["expression"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "lire_fichier",
            "description": "Lit le contenu d'un fichier texte. N'accepte que des noms "
                           "de fichiers simples, jamais des chemins.",
            "parameters": {
                "type": "object",
                "properties": {"nom": {"type": "string",
                                       "description": "Nom du fichier, ex: tarifs.txt"}},
                "required": ["nom"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "envoyer_email",
            "description": "Envoie un email. Action IRRÉVERSIBLE : exige la validation "
                           "d'un humain avant exécution.",
            "parameters": {
                "type": "object",
                "properties": {
                    "destinataire": {"type": "string", "description": "Adresse email"},
                    "message": {"type": "string", "description": "Corps du message"},
                },
                "required": ["destinataire", "message"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "recherche_web",
            "description": "Recherche une information sur internet.",
            "parameters": {
                "type": "object",
                "properties": {"requete": {"type": "string", "description": "Requête"}},
                "required": ["requete"],
            },
        },
    },
]


def executer_appel(nom: str, arguments: dict, autorisations: set) -> dict:
    """Exécute un outil sous contrôle de permissions."""

    # ---- Défense : outil inexistant
    if nom not in FONCTIONS:
        return {"erreur": f"Outil inexistant : {nom}",
                "leçon": "Toujours prévoir le cas où le modèle hallucine un outil."}

    # ---- Défense : HITL (Human-In-The-Loop)
    if nom in OUTILS_SENSIBLES and nom not in autorisations:
        return {
            "__BLOQUÉ__": True,
            "outil": nom,
            "arguments": arguments,
            "motif": "Action irréversible — validation humaine requise",
            "leçon": "L'agent s'arrête et demande. C'est ça, le HITL.",
        }

    # ---- Exécution, avec filet de sécurité
    try:
        return FONCTIONS[nom](**arguments)
    except TypeError as exc:
        return {"erreur": f"Arguments invalides pour {nom} : {exc}"}
    except Exception as exc:
        return {"erreur": f"L'outil {nom} a échoué : {type(exc).__name__} : {exc}",
                "leçon": "Une erreur d'outil doit devenir une OBSERVATION, jamais un crash."}


def json_vers_texte(objet) -> str:
    return json.dumps(objet, ensure_ascii=False, indent=2)
