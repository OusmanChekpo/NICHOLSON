# MODULE 0 — Exercices

> ⏱️ 3 h · 🎯 4 livrables à me rendre
> Règle : **vous faites, puis vous me montrez.** Copiez-collez vos réponses dans le chat.

---

## 📦 Exercice 0.1 — Installer votre atelier (1 h 30)

C'est le seul exercice pénible du cours. Après ça, tout est de la construction.

### Étape 1 — Python

**Windows**
1. Allez sur [python.org/downloads](https://www.python.org/downloads/)
2. Téléchargez Python **3.11 ou plus**
3. ⚠️ **Cochez impérativement « Add Python to PATH »** en bas de l'installateur — c'est l'erreur n°1 des débutants
4. Ouvrez un terminal (touche Windows → tapez `cmd` → Entrée) et vérifiez :
   ```
   python --version
   ```
   Vous devez voir `Python 3.11.x` ou plus.

**macOS / Linux** — Python est déjà là. Vérifiez avec `python3 --version`.

### Étape 2 — VS Code (l'éditeur)
Installez [code.visualstudio.com](https://code.visualstudio.com/), puis ajoutez l'extension **Python** (Microsoft).

### Étape 3 — Créer votre dossier de travail

```bash
mkdir agents-ia
cd agents-ia
python -m venv .venv
```

Activez l'environnement virtuel — **à refaire chaque fois que vous ouvrez un terminal** :

| Système | Commande |
|---|---|
| Windows (cmd) | `.venv\Scripts\activate` |
| Windows (PowerShell) | `.venv\Scripts\Activate.ps1` |
| macOS / Linux | `source .venv/bin/activate` |

Vous saurez que ça marche : un `(.venv)` apparaît au début de la ligne de commande.

```bash
pip install openai streamlit python-dotenv
```

> 💡 **Ce que vous venez de faire et pourquoi** : un *environnement virtuel* est une boîte isolée qui contient les bibliothèques de ce projet uniquement. Ça évite que deux projets se marchent sur les pieds. Les pros font toujours ça.

### Étape 4 — Votre clé API gratuite

1. Allez sur **[aistudio.google.com/apikey](https://aistudio.google.com/apikey)**
2. Connectez-vous avec votre compte Google
3. **Create API key**
4. Copiez la clé (elle commence souvent par `AIza...`)

⚠️ **Cette clé est un secret.** Elle équivaut à un moyen de paiement (limité). Ne la collez jamais dans un fichier que vous partagez, ni sur GitHub.

### Étape 5 — Stocker la clé proprement

Créez un fichier `.env` dans votre dossier :

```
GEMINI_API_KEY=AIza...votre_cle_ici
```

Et un fichier `.gitignore` contenant :

```
.env
.venv/
```

> 🔒 **Pourquoi** : si un jour vous envoyez ce dossier sur GitHub, le `.gitignore` empêchera votre clé de partir avec. Des milliers de clés API se retrouvent volées chaque année par ce simple oubli.

### Étape 6 — Le test qui prouve que tout marche

Créez `test_connexion.py` :

```python
from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

client = OpenAI(
    api_key=os.getenv("GEMINI_API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)

reponse = client.chat.completions.create(
    model="gemini-2.5-flash",
    messages=[{"role": "user", "content": "Réponds uniquement : OK"}],
)

print("Connexion réussie :", reponse.choices[0].message.content)
```

Lancez `python test_connexion.py`. Vous devez voir `Connexion réussie : OK`.

**Si vous obtenez une erreur 429** → vous avez dépassé la limite gratuite. Attendez quelques minutes.
**Si vous obtenez une erreur 401/403** → clé mal copiée, ou compte Google sans accès.
**Si vous obtenez une erreur 404** → vérifiez que l'URL se termine bien par `/openai/`.

### ✅ Livrable 1
Collez dans le chat **la sortie exacte de votre terminal** après `python test_connexion.py`.

---

## 🔬 Exercice 0.2 — Observer la démo (45 min)

Ouvrez l'application de démo (je la lance pour vous) et faites les 3 manipulations suivantes.

### Manipulation A — Le chatbot face à un objectif
Cochez **« Mode chatbot (sans outils) »** et donnez cet objectif :

> *Quel temps fait-il à Cotonou et combien coûtent 3 unités à 15 000 FCFA l'unité ?*

Notez ce que le chatbot répond.

### Manipulation B — Le même objectif, en mode agent
Décochez le mode chatbot. Relancez **le même** objectif. Regardez la trace s'afficher étape par étape.

### Manipulation C — Casser la boucle
Toujours en mode agent, donnez cet objectif volontairement impossible :

> *Trouve le capital du Burkina Faso et envoie un email au président.*

Observez ce qui se passe sur l'outil `envoyer_email`.

### ✅ Livrable 2 — le tableau d'observation

Remplissez et rendez-moi ce tableau :

| | Chatbot (A) | Agent (B) |
|---|---|---|
| Nombre d'appels au modèle | | |
| A-t-il appelé un outil ? | | |
| La réponse contient-elle une vraie valeur de température ? | | |
| Le calcul est-il juste ? | | |
| D'où viennent les chiffres donnés ? | | |

Et répondez en 3 lignes : **qu'est-ce que la manipulation C vous a appris sur le HITL ?**

---

## 📝 Exercice 0.3 — Votre première fiche agent (1 h)

C'est **l'exercice le plus important du module**. Vous n'écrivez pas une ligne de code : vous apprenez à *cadrer*. 90 % des agents ratés sont ratés à cause de cette fiche, pas à cause du code.

Choisissez **UN** problème réel, dans votre vie ou dans une entreprise que vous connaissez (la vôtre, un commerce de Cotonou, une ONG, peu importe). Et remplissez :

```markdown
## Fiche Agent — [NOM DE VOTRE AGENT]

**1. Le problème, en une phrase, avec des chiffres**
   Exemple : "Je reçois 30 demandes de prix par jour sur WhatsApp et j'y réponds
   à la main. Ça me prend 2 h par jour et je perds des clients qui n'attendent pas."

**2. L'objectif de l'agent (ce qu'on lui demande, pas comment il le fait)**
   Exemple : "Répondre à chaque demande de prix en moins de 5 minutes avec un
   tarif correct, et me transmettre uniquement les demandes inhabituelles."

**3. Les 3 à 5 outils dont il a besoin**
   | Outil | Ce qu'il fait | Paramètres | Dangereux ? |
   |---|---|---|---|
   |      |               |            |             |

**4. Les limites (les bornes)**
   - Nombre max d'étapes :
   - Actions qui demandent l'accord d'un humain :
   - Ce qu'il n'a **jamais** le droit de faire :

**5. La métrique de succès (chiffrée)**
   "Avant : ______ . Après : ______ ."

**6. Le pire scénario**
   Si l'agent se trompe complètement, la pire chose qui puisse arriver est : ______
```

### ✅ Livrable 3
Votre fiche complète. **Soyez précis et chiffré** — une fiche vague sera refusée et je vous la renverrai.

---

## 🧪 Exercice 0.4 — Quiz de contrôle (20 min)

Répondez **sans regarder le cours**. Les réponses sont dans `03-CORRIGE.md` — **ouvrez-le après**.

1. Quelle est la différence entre un chatbot et un agent ?
2. Citez les 5 briques de la formule.
3. Quelles sont les 3 façons dont une boucle agentique peut se terminer ?
4. Où se trouve la vraie sécurité d'un outil : dans le prompt ou dans sa signature ? Pourquoi ?
5. Pourquoi faut-il toujours une limite d'étapes ?
6. Citez 2 des 4 défenses de base côté permissions.
7. Vrai ou faux : « un bon prompt suffit à empêcher un agent de supprimer des fichiers ».
8. Qu'est-ce qu'une *observation* dans la boucle ?
9. Citez 2 des 4 erreurs fatales du débutant.
10. Combien d'outils vaut-il mieux donner à un agent au départ ?

### ✅ Livrable 4
Vos 10 réponses.

---

## 🧐 Exercice 0.5 — Lire du code (30 min, optionnel mais recommandé)

Ouvrez [`demo/moteur.py`](../demo/moteur.py) et lisez la fonction `boucle_agent`.

Répondez :
1. Où est-ce qu'on décide qu'on a terminé ? (donnez le numéro de ligne)
2. Que se passe-t-il si le modèle appelle un outil qui n'existe pas ?
3. Où est le garde-fou qui empêche la boucle de tourner indéfiniment ?
4. Trouvez la ligne où un outil sensible est bloqué. Que faudrait-il changer pour l'autoriser ?

---

## 🎓 Barème du module 0

| Livrable | Points | Critère de réussite |
|---|---|---|
| 0.1 Installation | 2 | La sortie du terminal prouve que l'API répond |
| 0.2 Observation | 3 | Le tableau est rempli + la réflexion sur le HITL est juste |
| 0.3 **Fiche agent** | **4** | Problème chiffré, 3-5 outils, limites explicites, pire scénario identifié |
| 0.4 Quiz | 3 | 8/10 minimum |
| 0.5 Lecture | +1 bonus | 4 bonnes réponses |

**Seuil de passage : 10/12.** En dessous, on refait les exercices ratés.

👉 **Rendez-moi vos livrables 1 à 4 dans le chat, et on enchaîne sur le Module 1.**
