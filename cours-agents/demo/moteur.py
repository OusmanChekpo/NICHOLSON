"""
LE MOTEUR — la boucle agentique.

C'est le fichier le plus important du cours. Tout le reste est du détail autour
de ces 60 lignes.

Deux "cerveaux" interchangeables :
  - ModeleFactice  → tourne SANS clé API, SANS réseau, SANS dépenser un franc.
                     Il ne "comprend" rien : il suit des règles. Mais la boucle
                     autour de lui est exactement la même.
  - creer_appel_reel → branche un vrai modèle (Gemini gratuit, OpenRouter, Ollama).

Comprendre ça, c'est comprendre que LE MODÈLE EST REMPLAÇABLE.
Ce qui compte, c'est la boucle, les outils et les permissions.
"""

from __future__ import annotations

import json
import re

from outils import SCHEMAS, executer_appel, json_vers_texte


# =============================================================================
#  1. LE CERVEAU FACTICE (mode hors-ligne, 0 FCFA)
# =============================================================================

class ModeleFactice:
    """Un faux modèle qui décide avec des règles au lieu de réfléchir.

    Il ne sert pas à être intelligent : il sert à rendre la BOUCLE visible
    sans dépenser un centime ni dépendre du réseau.
    """

    # mot-clé dans l'objectif → outil à appeler
    REGLES = [
        (r"météo|temps|température|pleut|climat", "meteo"),
        (r"calcul|combien|coûte|cout|total|prix|fois|unités?\b", "calculatrice"),
        (r"client|commande|facture|solde|crm", "chercher_client"),
        (r"fichier|document|lire|tarif", "lire_fichier"),
        (r"capital|qui est|actualité|recherche|cherche sur", "recherche_web"),
        (r"envoie|envoyer|email|mail|message à", "envoyer_email"),
    ]

    def __init__(self):
        self.compteur = 0

    # -----------------------------------------------------------------
    # Ce qu'un LLM sans outils répondrait : plausible, mais inventé.
    REPONSE_CHATBOT = (
        "Il fait généralement autour de 27 à 30 °C à Cotonou en cette saison, avec "
        "une humidité assez élevée. Pour le calcul : 3 × 15 000 = 45 000 FCFA.\n\n"
        "(⚠️ Simulation pédagogique : ce texte est *plausible* mais **non vérifié**. "
        "Aucune donnée réelle n'a été consultée — c'est précisément la limite d'un "
        "chatbot : il prédit des mots, il ne va pas chercher la vérité.)"
    )

    def appel(self, historique, schemas):
        """Reçoit l'historique, renvoie un message au format OpenAI."""
        self.compteur += 1

        # Mode CHATBOT : aucun outil disponible → une seule réponse, inventée.
        if not schemas:
            return {"role": "assistant", "content": self.REPONSE_CHATBOT,
                    "tool_calls": []}

        objectif = self._objectif(historique)
        deja_faits = self._outils_deja_appeles(historique)

        # Quels outils cet objectif demande-t-il ?
        demandes = [outil for motif, outil in self.REGLES
                    if re.search(motif, objectif, re.IGNORECASE)]

        # Y en a-t-il un qu'on n'a pas encore exécuté ?
        restants = [o for o in demandes if o not in deja_faits]

        if restants:
            outil = restants[0]
            return {
                "role": "assistant",
                "content": None,
                "tool_calls": [{
                    "id": f"call_{self.compteur}",
                    "type": "function",
                    "function": {
                        "name": outil,
                        "arguments": json.dumps(self._arguments(outil, objectif),
                                                ensure_ascii=False),
                    },
                }],
            }

        # Plus rien à appeler : on rédige la réponse finale.
        return {"role": "assistant", "content": self._reponse_finale(objectif, historique),
                "tool_calls": []}

    # -----------------------------------------------------------------
    @staticmethod
    def _objectif(historique):
        for m in historique:
            if m.get("role") == "user":
                return m.get("content") or ""
        return ""

    @staticmethod
    def _outils_deja_appeles(historique):
        noms = set()
        for m in historique:
            if m.get("role") == "assistant" and m.get("tool_calls"):
                for appel in m["tool_calls"]:
                    noms.add(appel["function"]["name"])
        return noms

    @staticmethod
    def _arguments(outil, objectif):
        """Devine les arguments — volontairement basique."""
        if outil == "meteo":
            for ville in ["cotonou", "abidjan", "dakar", "parakou"]:
                if ville in objectif.lower():
                    return {"ville": ville.capitalize()}
            return {"ville": "Cotonou"}

        if outil == "calculatrice":
            # récupère les deux premiers nombres et les multiplie
            nombres = re.findall(r"\d+(?:\s\d{3})*", objectif)
            nombres = [n.replace(" ", "") for n in nombres]
            if len(nombres) >= 2:
                return {"expression": f"{nombres[0]}*{nombres[1]}"}
            return {"expression": "0"}

        if outil == "chercher_client":
            return {"nom": objectif}

        if outil == "lire_fichier":
            m = re.search(r"([\w\-.]+\.txt)", objectif)
            return {"nom": m.group(1) if m else "tarifs.txt"}

        if outil == "recherche_web":
            return {"requete": objectif[:80]}

        if outil == "envoyer_email":
            return {"destinataire": "client@example.com",
                    "message": objectif[:200]}

        return {}

    @staticmethod
    def _reponse_finale(objectif, historique):
        """Compose la réponse à partir des observations."""
        observations = [m for m in historique if m.get("role") == "tool"]
        if not observations:
            return ("Je n'ai aucun outil adapté à cette demande, donc je ne vais pas "
                    "inventer. Donnez-moi un outil et je pourrai agir.")

        lignes = []
        for obs in observations:
            try:
                data = json.loads(obs["content"])
            except Exception:
                data = {"brut": obs["content"]}
            if data.get("__BLOQUÉ__"):
                lignes.append(f"⏸️ Action **{data['outil']}** en attente de votre "
                              f"validation : {data['motif']}.")
            elif "erreur" in data:
                lignes.append(f"⚠️ {data['erreur']}")
            else:
                lignes.append(json_vers_texte(data))
        return "\n\n".join(lignes)


# =============================================================================
#  2. LE VRAI CERVEAU (Gemini gratuit / OpenRouter / Ollama)
# =============================================================================

def creer_appel_reel(client, modele):
    """Fabrique une fonction d'appel compatible avec la même boucle."""

    def appel(historique, schemas):
        reponse = client.chat.completions.create(
            model=modele,
            messages=historique,
            tools=schemas,
            tool_choice="auto",
        )
        message = reponse.choices[0].message
        appels = []
        for tc in (message.tool_calls or []):
            appels.append({
                "id": tc.id,
                "type": "function",
                "function": {"name": tc.function.name, "arguments": tc.function.arguments},
            })
        return {"role": "assistant",
                "content": message.content or "",
                "tool_calls": appels}

    return appel


# =============================================================================
#  3. LA BOUCLE — le cœur du cours
# =============================================================================

SYSTEM_PROMPT = """Tu es un agent qui agit, pas un assistant qui bavarde.

Règles :
1. Utilise tes outils pour obtenir des FAITS. Ne devine jamais une valeur.
2. Si un outil renvoie une erreur, essaie autre chose ou dis-le. N'invente pas.
3. Si une action est irréversible (envoyer, payer, supprimer), demande l'accord
   d'un humain.
4. Quand tu as ce qu'il faut, réponds de façon courte et factuelle."""


def boucle_agent(objectif, appel_modele, max_etapes=8, autorisations=None,
                 historique_initial=None):
    """La boucle agentique complète.

    Retourne un dict avec : statut, reponse, trace, etapes, historique,
    et éventuellement appel_en_attente (validation humaine).
    """

    autorisations = set(autorisations or [])
    trace = []

    historique = list(historique_initial) if historique_initial else [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": objectif},
    ]

    # ╔══════════════════════════════════════════════════════════════════╗
    # ║  LA BOUCLE. C'est tout. Tout le reste du cours est autour d'elle. ║
    # ╚══════════════════════════════════════════════════════════════════╝
    for etape in range(1, max_etapes + 1):

        # --- 1. DÉCIDER -------------------------------------------------
        try:
            message = appel_modele(historique, SCHEMAS)
        except Exception as exc:
            trace.append({"type": "erreur", "etape": etape,
                          "detail": f"{type(exc).__name__} : {exc}"})
            return {"statut": "erreur", "reponse": None, "trace": trace,
                    "etapes": etape, "historique": historique}

        historique.append(message)
        appels = message.get("tool_calls") or []

        if appels:
            trace.append({"type": "décision", "etape": etape,
                          "resume": f"→ appelle {len(appels)} outil(s) : "
                                    f"{', '.join(a['function']['name'] for a in appels)}"})
        else:
            trace.append({"type": "décision", "etape": etape, "resume": "→ répond (fin)"})

        # --- 2. SORTIE : plus rien à faire, c'est terminé ---------------
        if not appels:
            return {"statut": "succès", "reponse": message.get("content"),
                    "trace": trace, "etapes": etape, "historique": historique}

        # --- 3. AGIR + 4. OBSERVER --------------------------------------
        for appel in appels:
            nom = appel["function"]["name"]
            try:
                arguments = json.loads(appel["function"]["arguments"] or "{}")
            except json.JSONDecodeError:
                arguments = {}

            resultat = executer_appel(nom, arguments, autorisations)

            # ⏸️ HITL : l'outil est sensible et l'humain n'a pas encore validé
            if isinstance(resultat, dict) and resultat.get("__BLOQUÉ__"):
                trace.append({"type": "blocage", "etape": etape, "outil": nom,
                              "arguments": arguments, "resultat": resultat,
                              "appel": appel})
                return {"statut": "validation_requise", "reponse": None,
                        "trace": trace, "etapes": etape, "historique": historique,
                        "appel_en_attente": {"appel": appel, "arguments": arguments}}

            trace.append({"type": "outil", "etape": etape, "outil": nom,
                          "arguments": arguments, "resultat": resultat})

            historique.append({
                "role": "tool",
                "tool_call_id": appel.get("id", f"call_{etape}"),
                "content": json_vers_texte(resultat),
            })

    # --- La borne de sécurité : on n'est jamais arrivé au bout ----------
    trace.append({"type": "erreur", "etape": max_etapes,
                  "detail": f"Limite de {max_etapes} étapes atteinte — arrêt forcé."})
    return {"statut": "limite_atteinte", "reponse": None, "trace": trace,
            "etapes": max_etapes, "historique": historique}


def reprendre_apres_validation(resultat, appel_modele, max_etapes=8, autorisations=None):
    """Reprend la boucle après que l'humain a validé une action sensible."""
    autorisations = set(autorisations or [])
    trace_precedente = list(resultat.get("trace", []))
    en_attente = resultat["appel_en_attente"]
    historique = list(resultat["historique"])
    nom = en_attente["appel"]["function"]["name"]
    autorisations.add(nom)

    resultat_outil = executer_appel(nom, en_attente["arguments"], autorisations)
    historique.append({
        "role": "tool",
        "tool_call_id": en_attente["appel"].get("id", "call_hitl"),
        "content": json_vers_texte(resultat_outil),
    })

    # On relance la boucle avec l'historique enrichi
    nouveau = boucle_agent(
        objectif="(reprise après validation humaine)",
        appel_modele=appel_modele,
        max_etapes=max_etapes,
        autorisations=autorisations,
        historique_initial=historique,
    )
    # On garde la trace d'avant la validation : l'historique doit être complet.
    nouveau["trace"] = trace_precedente + [
        {"type": "outil", "etape": 0, "outil": nom,
         "arguments": en_attente["arguments"], "resultat": resultat_outil}
    ] + nouveau["trace"]
    return nouveau
