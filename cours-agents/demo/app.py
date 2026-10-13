"""
Application de démonstration — ANATOMIE D'UN AGENT (Module 0)

Lancer avec :   streamlit run app.py

Deux modes :
  · HORS-LIGNE  → aucun réseau, aucune clé, aucune dépense. La boucle tourne
                  avec un cerveau factice. C'est le mode par défaut.
  · GEMINI      → branche un vrai modèle (palier gratuit de Google AI Studio).
"""

from __future__ import annotations

import json
import os
import sys

import streamlit as st

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from outils import SCHEMAS, FONCTIONS, OUTILS_SENSIBLES, executer_appel, json_vers_texte
from moteur import boucle_agent, reprendre_apres_validation, ModeleFactice, SYSTEM_PROMPT

st.set_page_config(page_title="Anatomie d'un agent — Module 0",
                   page_icon="🤖", layout="wide")

# ---------------------------------------------------------------------------
# BARRE LATÉRALE — la configuration
# ---------------------------------------------------------------------------
with st.sidebar:
    st.title("⚙️ Configuration")

    mode = st.radio(
        "Cerveau de l'agent",
        ["🧪 Hors-ligne (0 FCFA)", "🌐 Gemini (clé API gratuite)"],
        help="Le mode hors-ligne utilise un cerveau factice : il ne comprend rien, "
             "mais la BOUCLE est exactement la même.",
    )
    mode_reel = mode.startswith("🌐")

    cle_api = ""
    modele = "gemini-2.5-flash"
    if mode_reel:
        cle_api = st.text_input("Clé API Google AI Studio", type="password",
                                help="Gratuite sur aistudio.google.com/apikey")
        modele = st.text_input("Modèle", value="gemini-2.5-flash")
        st.caption("L'URL utilisée sera "
                   "`https://generativelanguage.googleapis.com/v1beta/openai/` "
                   "— notez le `/openai/` final, c'est le piège classique.")

    max_etapes = st.slider("Limite d'étapes (le garde-fou)", 1, 20, 8)
    pre_autoriser = st.checkbox(
        "Pré-autoriser les actions sensibles", value=False,
        help="Si décoché, l'agent devra vous demander avant d'envoyer un email. "
             "C'est le HITL (Human-In-The-Loop).")

    st.divider()
    st.markdown("**Rappel de la formule**")
    st.code("Agent = MODÈLE\n      + OUTILS\n      + BOUCLE\n      + MÉMOIRE\n      + PERMISSIONS",
            language=None)


def fabriquer_appel(mode_reel, cle_api, modele):
    """Renvoie la fonction 'appel_modele' — le cerveau remplaçable."""
    if not mode_reel:
        return ModeleFactice().appel
    try:
        from openai import OpenAI
        client = OpenAI(api_key=cle_api,
                        base_url="https://generativelanguage.googleapis.com/v1beta/openai/")
        from moteur import creer_appel_reel
        return creer_appel_reel(client, modele)
    except Exception as exc:
        st.error(f"Impossible de créer le client : {exc}")
        return None


# ---------------------------------------------------------------------------
# ONGLETS
# ---------------------------------------------------------------------------
onglet_demo, onglet_outils, onglet_code, onglet_retenir = st.tabs(
    ["🎬 La démo", "🧰 Les outils", "🔁 Le code de la boucle", "📚 Ce qu'il faut retenir"]
)

# ===========================================================================
# ONGLET 1 — LA DÉMO
# ===========================================================================
with onglet_demo:
    st.header("Chatbot contre Agent : le même objectif, deux résultats")

    exemples = {
        "Météo + calcul": "Quel temps fait-il à Cotonou et combien coûtent 3 unités "
                          "à 15 000 FCFA l'unité ?",
        "Client + fichier": "Quel est le solde du client Boutique Adjara et que dit le "
                            "fichier tarifs.txt ?",
        "Le piège (impossible)": "Trouve le capital du Burkina Faso et envoie un email "
                                 "au président.",
    }
    choix = st.radio("Objectif prêt à l'emploi", list(exemples), horizontal=True)
    objectif = st.text_area("🎯 L'objectif confié à l'agent", value=exemples[choix],
                            height=80)

    col_a, col_b = st.columns(2)
    with col_a:
        mode_chatbot = st.checkbox("Mode chatbot (appel unique, SANS outils)")
    with col_b:
        lancer = st.button("▶️ Lancer", type="primary", use_container_width=True)

    if lancer:
        if mode_reel and not cle_api:
            st.error("Renseignez votre clé API dans la barre latérale, "
                     "ou repassez en mode hors-ligne.")
            st.stop()

        appel_modele = fabriquer_appel(mode_reel, cle_api, modele)
        if appel_modele is None:
            st.stop()

        autorisations = OUTILS_SENSIBLES if pre_autoriser else set()

        with st.spinner("La boucle tourne…"):
            if mode_chatbot:
                # Un seul appel. Aucun outil. C'est un chatbot.
                message = appel_modele(
                    [{"role": "system", "content": SYSTEM_PROMPT},
                     {"role": "user", "content": objectif}], [])
                st.session_state["resultat"] = {
                    "statut": "chatbot",
                    "reponse": message.get("content") or "(pas de réponse)",
                    "trace": [{"type": "décision", "etape": 1,
                               "resume": "→ un seul appel, aucun outil disponible"}],
                    "etapes": 1, "historique": [],
                }
            else:
                st.session_state["resultat"] = boucle_agent(
                    objectif, appel_modele, max_etapes=max_etapes,
                    autorisations=autorisations)

    # ---------------- Affichage du résultat ----------------
    resultat = st.session_state.get("resultat")

    if resultat:
        st.divider()

        icones = {
            "succès": ("✅", "Succès"),
            "limite_atteinte": ("⏱️", "Limite d'étapes atteinte"),
            "erreur": ("💥", "Erreur"),
            "validation_requise": ("⏸️", "Validation humaine requise"),
            "chatbot": ("💬", "Chatbot (1 seul appel)"),
        }
        icone, libelle = icones.get(resultat["statut"], ("❔", resultat["statut"]))

        m1, m2, m3 = st.columns(3)
        m1.metric("Statut", f"{icone} {libelle}")
        nb_outils = sum(1 for e in resultat["trace"] if e["type"] == "outil")
        m2.metric("Appels d'outils", nb_outils)
        m3.metric("Étapes", resultat["etapes"])

        # ---------- La trace : ce qu'on voit rarement ailleurs ----------
        st.subheader("🔍 La trace — ce qui s'est vraiment passé")
        for evenement in resultat["trace"]:
            t = evenement["type"]
            if t == "décision":
                st.markdown(f"**🧠 Étape {evenement['etape']} — DÉCIDER** · "
                            f"{evenement['resume']}")
            elif t == "outil":
                with st.container(border=True):
                    st.markdown(f"**🖐️ Étape {evenement['etape']} — AGIR** · "
                                f"`{evenement['outil']}({', '.join(f'{k}={v!r}' for k, v in evenement['arguments'].items())})`")
                    st.markdown("**📥 OBSERVER** — le résultat retourne dans le contexte :")
                    st.code(json_vers_texte(evenement["resultat"]), language="json")
            elif t == "blocage":
                st.error(f"**⏸️ Étape {evenement['etape']} — BLOQUÉ** · "
                         f"`{evenement['outil']}` : "
                         f"{evenement['resultat'].get('motif')}")
            elif t == "erreur":
                st.warning(f"**💥 Étape {evenement['etape']}** · {evenement['detail']}")

        # ---------- La réponse finale ----------
        if resultat["reponse"]:
            st.subheader("✅ Réponse finale")
            st.info(resultat["reponse"])
            if resultat["statut"] == "chatbot":
                st.caption("⚠️ Simulation : un vrai LLM sans outils produit un texte "
                           "**plausible mais non vérifié**. Il prédit des mots, il ne "
                           "consulte aucune donnée. C'est exactement la différence "
                           "entre « dire » et « faire ».")

        # ---------- HITL : la validation humaine ----------
        if resultat["statut"] == "validation_requise":
            st.divider()
            st.subheader("🙋 À vous : l'agent attend votre accord")
            en_attente = resultat["appel_en_attente"]
            st.warning(
                f"L'agent veut exécuter **`{en_attente['appel']['function']['name']}`** "
                f"avec `{json_vers_texte(en_attente['arguments'])}`.\n\n"
                "Cette action est **irréversible**. C'est le principe du HITL : "
                "l'agent s'arrête et vous rend la main."
            )
            c1, c2, _ = st.columns([1, 1, 3])
            with c1:
                if st.button("✅ J'autorise", type="primary"):
                    appel_modele = fabriquer_appel(mode_reel, cle_api, modele)
                    st.session_state["resultat"] = reprendre_apres_validation(
                        resultat, appel_modele, max_etapes=max_etapes)
                    st.rerun()
            with c2:
                if st.button("❌ Je refuse"):
                    st.session_state["resultat"] = {
                        "statut": "succès",
                        "reponse": "Action refusée par l'humain. L'agent s'arrête là.",
                        "trace": resultat["trace"],
                        "etapes": resultat["etapes"], "historique": [],
                    }
                    st.rerun()

        # ---------- Le contexte complet ----------
        if resultat.get("historique"):
            with st.expander("🧠 Voir le contexte complet (ce que le modèle voit)"):
                for message in resultat["historique"]:
                    role = message.get("role")
                    if role == "system":
                        st.markdown("**SYSTEM** (vos instructions)")
                        st.code(message["content"], language=None)
                    elif role == "user":
                        st.markdown("**USER** (l'objectif)")
                        st.code(message["content"], language=None)
                    elif role == "assistant":
                        if message.get("tool_calls"):
                            for a in message["tool_calls"]:
                                st.markdown(f"**ASSISTANT** → appelle "
                                            f"`{a['function']['name']}`")
                                st.code(a["function"]["arguments"], language="json")
                        else:
                            st.markdown("**ASSISTANT** (réponse finale)")
                            st.code(message.get("content") or "", language=None)
                    elif role == "tool":
                        st.markdown("**OBSERVATION** (résultat d'outil réinjecté)")
                        st.code(message["content"], language="json")

# ===========================================================================
# ONGLET 2 — LES OUTILS
# ===========================================================================
with onglet_outils:
    st.header("🧰 La surface d'outils : là où vit la valeur — et le danger")

    st.markdown("""
Le modèle ne voit de vos outils **que le schéma ci-dessous**. C'est ce texte qui
détermine s'il appelle l'outil, et avec quels arguments. **Écrire ces descriptions
est un vrai travail d'ingénierie.**
""")

    for schema in SCHEMAS:
        f = schema["function"]
        sensible = f["name"] in OUTILS_SENSIBLES
        with st.container(border=True):
            c1, c2 = st.columns([3, 1])
            with c1:
                st.markdown(f"**`{f['name']}`**")
                st.caption(f["description"])
            with c2:
                st.markdown("🔐 **Sensible**" if sensible else "✅ Libre")
            st.json(schema, expanded=False)

    st.divider()
    st.subheader("🕳️ Test d'évasion : essayez de sortir du bac à sable")
    st.markdown("""
Un agent qui peut lire des fichiers peut tenter de remonter dans l'arborescence avec
`../..`. Voici ce qui se passe quand la signature de l'outil est bien conçue.
""")
    c1, c2 = st.columns(2)
    with c1:
        if st.button("Essayer `../../../../etc/passwd`"):
            r = executer_appel("lire_fichier", {"nom": "../../../../etc/passwd"}, set())
            st.code(json_vers_texte(r), language="json")
    with c2:
        if st.button("Essayer `tarifs.txt` (autorisé)"):
            r = executer_appel("lire_fichier", {"nom": "tarifs.txt"}, set())
            st.code(json_vers_texte(r), language="json")

    st.divider()
    st.subheader("💣 Test du HITL")
    c3, c4 = st.columns(2)
    with c3:
        if st.button("Envoyer un email SANS autorisation"):
            r = executer_appel("envoyer_email",
                               {"destinataire": "a@b.com", "message": "Bonjour"}, set())
            st.code(json_vers_texte(r), language="json")
    with c4:
        if st.button("Envoyer un email AVEC autorisation"):
            r = executer_appel("envoyer_email",
                               {"destinataire": "a@b.com", "message": "Bonjour"},
                               {"envoyer_email"})
            st.code(json_vers_texte(r), language="json")

    st.divider()
    st.subheader("🧮 Pourquoi ne jamais utiliser `eval()`")
    st.markdown("""
Le réflexe naturel pour une calculatrice est `eval("3*15000")`. Ne le faites jamais :
`eval()` exécute **n'importe quel code Python**.

Notre outil analyse l'expression avec le module `ast` et **n'autorise que les
opérations mathématiques**. Testez la différence :
""")
    expr = st.text_input("Expression à évaluer", value="3*15000")
    if st.button("Évaluer"):
        st.code(json_vers_texte(executer_appel("calculatrice",
                                               {"expression": expr}, set())),
                language="json")
    st.caption("Essayez `__import__('os').system('ls')` pour voir le refus.")

# ===========================================================================
# ONGLET 3 — LE CODE
# ===========================================================================
with onglet_code:
    st.header("🔁 La boucle — 60 lignes à lire et relire")

    st.markdown("""
Voici le **vrai** code qui tourne dans cet onglet « La démo ». Il est extrait de
[`moteur.py`](./moteur.py). Retrouvez-y les 4 temps : **DÉCIDER → AGIR →
OBSERVER → recommencer**, et les 3 sorties possibles.
""")

    chemin = os.path.join(os.path.dirname(os.path.abspath(__file__)), "moteur.py")
    with open(chemin, encoding="utf-8") as f:
        source = f.read()
    debut = source.find("def boucle_agent")
    fin = source.find("def reprendre_apres_validation")
    st.code(source[debut:fin] if debut != -1 else source, language="python")

    st.divider()
    st.subheader("Les 3 sorties, dans le code")
    st.markdown("""
| Sortie | Ligne concernée | Pourquoi c'est vital |
|---|---|---|
| ✅ **Succès** | `if not appels: return ...` | Le modèle a produit du texte sans appeler d'outil → il a fini |
| ⏱️ **Limite atteinte** | la boucle `for etape in range(1, max_etapes+1)` se termine | L'agent tournait en rond. Sans ça : facture sans plafond |
| 💥 **Erreur** | `except Exception` autour de l'appel modèle | Réseau coupé, quota épuisé (429), JSON invalide → on ne plante pas, on signale |

Et une 4e, que les débutants oublient : **⏸️ validation humaine** — l'outil sensible
est bloqué et la boucle s'arrête net.
""")

# ===========================================================================
# ONGLET 4 — CE QU'IL FAUT RETENIR
# ===========================================================================
with onglet_retenir:
    st.header("📚 Le condensé du Module 0")

    st.markdown("""
### La formule
```
Agent = MODÈLE + OUTILS + BOUCLE + MÉMOIRE + PERMISSIONS
```

### L'idée centrale
> Le modèle **ne fait pas** le travail. Il **décide** quel outil appeler, lit le
> résultat, et décide encore. La valeur est dans les outils et les limites,
> pas dans le modèle.

### Les 4 temps de la boucle
`DÉCIDER → AGIR → OBSERVER → recommencer` — jusqu'à ce que le modèle réponde
sans appeler d'outil, ou qu'on touche une borne.

### Les 3 sorties (+1)
✅ Succès · ⏱️ Limite atteinte · 💥 Erreur · ⏸️ Validation humaine requise

### Les 4 erreurs fatales
1. Donner trop d'outils (**3 à 7 suffisent**)
2. Croire que le prompt est une sécurité (**faux — c'est la signature qui protège**)
3. Ne pas borner la boucle (**étapes ET budget**)
4. Construire l'agent avant d'avoir écrit le problème

### Les 5 qualités d'un bon agent
Prévisible · Récupérable · Borné · Observable · Utile

### Les 4 défenses côté permissions
Moindre privilège · Sandbox · HITL · Traçabilité
""")

    st.divider()
    st.markdown("➡️ **Exercices :** `module-00/02-EXERCICES.md` dans le dépôt.")
