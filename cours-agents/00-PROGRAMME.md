# 🎓 PROGRAMME — Maîtriser les agents IA

**Élève :** vous · **Professeur :** moi · **Durée :** 6 semaines · **Budget :** 0 FCFA

---

## 1. Votre profil (figé au démarrage)

| Paramètre | Valeur | Conséquence |
|---|---|---|
| Niveau | Débutant complet + orientation no-code | Code réduit au **strict minimum vital** ; le reste en assemblage (n8n + Streamlit) |
| Objectif | **Vendre en prestation** + **créer un produit** | Chaque agent construit sert aux deux : livrable client + brique produit |
| Temps | 10–15 h / semaine | 2 modules par semaine, 6 semaines |
| Budget API | **0 FCFA** | Uniquement des paliers gratuits |
| Support | Fichiers Markdown + app Streamlit exécutable | Dossier `cours-agents/` + démo vivante |

---

## 2. La pile technique retenue (vérifiée pour le Bénin)

### 🧠 Le modèle — Google AI Studio, Gemini 2.5 Flash
- ✅ **Le Bénin est dans la liste officielle des régions supportées** ([source](https://ai.google.dev/gemini-api/docs/available-regions))
- ✅ Gratuit, **sans carte bancaire** ([source](https://creditforstartups.com/pricing/gemini-api-pricing))
- ✅ ~15 requêtes/min, ~1 500 requêtes/jour, fenêtre de contexte 1 M tokens
- ✅ Gère le **function calling** (les appels d'outils) — indispensable pour un agent
- ⚠️ Depuis le 1er avril 2026, les modèles **Pro** ont quitté le gratuit. On reste sur Flash / Flash-Lite.
- ⚠️ **Sur le palier gratuit, vos données peuvent servir à améliorer les produits Google.**

> 🔒 **Règle absolue du cours : jamais une donnée client réelle sur le palier gratuit.**
> C'est aussi votre premier argument commercial : quand vous vendrez, vous facturerez le passage en offre payante (ou en modèle local) précisément pour ça.

### 🔄 Les bascules (gratuites aussi)
| Besoin | Solution | Limite gratuite |
|---|---|---|
| Tester d'autres modèles | **OpenRouter** (`https://openrouter.ai/api/v1`) | 20 req/min, ~50 req/jour |
| Travailler hors ligne | **Ollama** (modèle local) | Gratuit mais **inutile sous 8 Go de RAM** |
| Orchestration visuelle | **n8n Community** auto-hébergé | Illimité, gratuit |
| Interface | **Streamlit** | Déjà dans votre dépôt |

### 🧩 Un seul SDK pour tout : `openai`
Bonne nouvelle : presque tout le monde parle le même langage maintenant. **Un seul code, on change juste l'adresse.**

```python
from openai import OpenAI

client = OpenAI(
    api_key="VOTRE_CLÉ",
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",  # Gemini
    # base_url="https://openrouter.ai/api/v1",                            # OpenRouter
    # base_url="http://localhost:11434/v1",                               # Ollama
)
```

> ⚠️ Piège connu : pour Gemini, l'adresse se termine par **`/openai/`**. Sans ça, rien ne marche
> ([source](https://flatkey.ai/blog/gemini-api-openai-compatible-router)).

---

## 3. ⚖️ Le point juridique à connaître AVANT de vendre

Vous voulez vendre des agents. Retenez ceci, ça vous évitera un mauvais réveil :

n8n est sous **Sustainable Use License** (fair-code) :
- ✅ **Autorisé** : construire des workflows et vendre votre **prestation de service** à des clients
- ✅ **Autorisé** : automatiser vos propres processus internes
- ❌ **Interdit** : héberger n8n et **revendre l'accès** (SaaS, marque blanche) — licence commerciale requise
- ❌ **Interdit** : héberger durablement les données/identifiants de vos clients **sur votre propre instance** à vous → licence Enterprise

**Traduction pour votre business :**
> Vous pouvez vendre votre *travail* (construire un agent). Vous ne pouvez pas vendre *l'hébergement* de l'outil avec lequel vous l'avez construit.
> Pour un client, la bonne pratique = **l'instance n8n tourne chez lui**, pas chez vous.

([source 1](https://nordflux.de/en/guides/the-n8n-sustainable-use-license-explained) · [source 2](https://connectsafely.ai/articles/n8n-cloud-pricing-guide))

---

## 4. Le planning — 6 semaines

| Semaine | Modules | Vous saurez faire |
|---|---|---|
| **1** | **M0** Anatomie d'un agent · **M1** Votre premier agent | Faire tourner une boucle agentique et appeler un outil |
| **2** | **M2** La surface d'outils · **M3** Mémoire, erreurs, reprise | Concevoir des outils sûrs ; un agent qui ne boucle pas dans le vide |
| **3** | **M4** Prompts & garde-fous · **M5** Multi-agents | Un agent prévisible ; plusieurs agents qui coopèrent |
| **4** | **M6** 🔴 **RED TEAM** | Attaquer votre propre agent et le casser volontairement |
| **5** | **M7** 🔵 **BLUE TEAM** · **M8** Déploiement & coûts | Le sécuriser, le logger, le déployer sans surprise de facture |
| **6** | **M9** Vendre & packager · **M10** 🎯 Projet final | Un devis, une offre, **3 agents réels** en portfolio |

---

## 5. Les règles du jeu

1. **Un module = un livrable.** Pas de livrable → pas de module suivant.
2. **Chaque agent commence par une fiche écrite** (nom, objectif, outils, limites, métrique). Un agent qu'on ne peut pas décrire en 10 lignes n'existe pas.
3. **Vous soumettez, je corrige.** Copiez-collez votre travail dans le chat. Je note et j'explique.
4. **Zéro dépense.** Si un exercice exige de payer, dites-le-moi : j'ai raté quelque chose.
5. **Interdiction de tricher avec vous-même** : le corrigé du quiz est dans le module. Lisez-le *après* avoir répondu.

## 6. Ce que vous aurez à la fin

- **3 agents réels**, déployés, documentés, avec leurs traces d'exécution
- **1 fiche Red/Blue Team** par agent (attaques testées + défenses)
- **1 grille de prix** et **1 modèle de devis** pour vendre
- **1 portfolio GitHub** présentable à un client

---

➡️ **Commencez par [`module-00/01-COURS.md`](./module-00/01-COURS.md)**
