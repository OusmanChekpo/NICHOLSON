# 🎬 Application de démonstration — Module 0

Une app Streamlit qui fait tourner une **boucle agentique** sous vos yeux, étape par étape.

## Lancer chez vous

```bash
cd cours-agents/demo
python -m venv .venv
source .venv/bin/activate        # Windows : .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Aucune clé API n'est nécessaire : **le mode hors-ligne fonctionne immédiatement**.

## Les 4 onglets

| Onglet | Ce que vous y faites |
|---|---|
| 🎬 **La démo** | Vous donnez un objectif ; vous voyez la trace : DÉCIDER → AGIR → OBSERVER |
| 🧰 **Les outils** | Les schémas d'outils, le test d'évasion du bac à sable, le test du HITL |
| 🔁 **Le code** | Le vrai code de la boucle, avec les 3 sorties expliquées |
| 📚 **Ce qu'il faut retenir** | Le condensé du module |

## Les 3 fichiers

| Fichier | Rôle |
|---|---|
| `outils.py` | Les outils (les **mains**). Contient les défenses : sandbox, AST, HITL |
| `moteur.py` | La **boucle** + les deux cerveaux interchangeables (factice / réel) |
| `app.py` | L'interface |

## Le point pédagogique clé

Le fichier `moteur.py` contient deux cerveaux :

- `ModeleFactice` — suit des règles, ne comprend rien, **ne coûte rien, marche sans réseau**
- `creer_appel_reel(...)` — branche un vrai modèle (Gemini gratuit, OpenRouter, Ollama)

**La boucle est strictement la même pour les deux.**

C'est la démonstration concrète de l'idée centrale du cours :

> Le modèle est remplaçable. Ce qui compte, c'est la boucle, les outils et les permissions.

## Passer en mode Gemini (gratuit)

1. Clé sur [aistudio.google.com/apikey](https://aistudio.google.com/apikey)
2. Dans la barre latérale : cochez « 🌐 Gemini » et collez la clé

Le client est construit avec :

```python
OpenAI(api_key=clé, base_url="https://generativelanguage.googleapis.com/v1beta/openai/")
```

⚠️ Notez le `/openai/` à la fin de l'URL : c'est le piège n°1.
