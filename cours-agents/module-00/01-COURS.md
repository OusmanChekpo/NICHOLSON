# MODULE 0 — Anatomie d'un agent

> ⏱️ Durée estimée : 4 h (lecture 1 h + exercices 3 h)
> 🎯 Objectif : savoir **exactement** ce qui se passe à l'intérieur d'un agent, et être capable de le dessiner sur une feuille.

---

## 0.1 Le vocabulaire, en 10 minutes

| Mot | Ce que c'est vraiment | Analogie |
|---|---|---|
| **LLM** (modèle) | Un moteur qui prédit le mot suivant. Il ne *sait* rien de vos données. | Un cerveau très cultivé, enfermé dans une pièce sans fenêtre |
| **Token** | L'unité de facturation et de mémoire. ~1 mot = ~1,3 token en français | Les mots d'un télégramme qu'on paie à la pièce |
| **Contexte** | Tout ce que le modèle voit à un instant donné : vos instructions + l'historique + les résultats d'outils | Sa mémoire de travail (et elle est limitée) |
| **Outil / Tool** | Une fonction de **votre** code que le modèle peut demander d'exécuter | Ses mains |
| **Function calling** | Le mécanisme : le modèle ne répond pas en texte, il répond *« appelle tel outil avec tels arguments »* | Il ne fait pas le travail, il donne l'ordre |
| **Boucle agentique** | La mécanique qui enchaîne : décider → agir → observer → recommencer | Son endurance |
| **Observation** | Le résultat renvoyé par un outil, réinjecté dans le contexte | Ce qu'il voit après avoir agi |
| **HITL** | *Human-In-The-Loop* — l'agent s'arrête et demande votre accord | Le bouton « je valide » |
| **Orchestration** | Plusieurs agents spécialisés qui se répartissent le travail | Une équipe |
| **MCP** | *Model Context Protocol* — la « prise USB » standard pour brancher des outils | Un standard de branchement (on y revient au M2) |

---

## 0.2 La formule à retenir

```
        UN AGENT =  MODÈLE  +  OUTILS  +  BOUCLE  +  MÉMOIRE  +  PERMISSIONS
                    (cerveau)   (mains)   (endurance) (carnet)   (contrat)
```

**L'idée la plus importante de tout le cours :**

> Le modèle **ne fait pas** le travail. Il **décide** quel outil appeler, puis il lit le résultat et décide encore.
>
> La valeur n'est pas dans le modèle. Elle est dans **les outils que vous lui donnez** et **les limites que vous lui imposez**.

C'est pour ça que deux personnes avec le même modèle produisent des agents radicalement différents — et que la sécurité se joue au niveau des outils, pas du prompt.

---

## 0.3 La boucle — le cœur de tout

Voici **tout** un agent, en 12 lignes. Le reste n'est que du détail.

```python
def agent(objectif, max_etapes=8):
    historique = [{"role": "system", "content": SYSTEM_PROMPT},
                  {"role": "user",   "content": objectif}]

    for etape in range(1, max_etapes + 1):

        # 1. DÉCIDER — le modèle dit soit du texte, soit "appelle cet outil"
        reponse = modele(historique, outils=SCHEMAS_OUTILS)
        historique.append(reponse)

        # 2. SORTIE — s'il n'y a pas d'appel d'outil, c'est fini
        if not reponse.tool_calls:
            return {"statut": "succès", "reponse": reponse.content, "etapes": etape}

        # 3. AGIR — on exécute les outils demandés (sous permissions !)
        for appel in reponse.tool_calls:
            resultat = executer(appel.nom, appel.arguments)
            # 4. OBSERVER — le résultat retourne dans le contexte
            historique.append({"role": "tool", "tool_call_id": appel.id,
                               "content": resultat})

    return {"statut": "limite_atteinte", "reponse": None, "etapes": max_etapes}
```

**Les 4 temps de la boucle :**

```
   ┌──────────────────────────────────────────────────────┐
   │                                                      │
   ▼                                                      │
DÉCIDER ──► AGIR ──► OBSERVER ──► (assez ?) ──► non ──────┘
   │                                  │
   │                                  └──► oui ──► RÉPONDRE
   │
   └── si le modèle ne sait plus quoi faire ──► ÉCHEC (et ce n'est pas grave)
```

### Les trois façons dont une boucle se termine

Un débutant ne prévoit que la première. Un pro les prévoit toutes les trois.

1. ✅ **Succès** — le modèle produit une réponse sans appeler d'outil
2. ⏱️ **Limite atteinte** — `max_etapes` dépassé. L'agent tournait en rond. **Il faut le détecter et le signaler**, pas attendre indéfiniment.
3. 💥 **Erreur** — l'outil a planté, l'API a renvoyé une 429 (trop de requêtes), le JSON est invalide. **Il faut réessayer ou abandonner proprement.**

> 📌 Retenez : **un agent sans limite d'étapes est une facture sans plafond.** C'est le garde-fou numéro 1.

---

## 0.4 Les cinq briques, en détail

### 🧠 1. Le MODÈLE — le cerveau
Il reçoit tout l'historique et décide. Il n'a **aucun accès** à vos données, à internet, à l'heure qu'il est, sauf si vous les lui donnez dans le contexte ou via un outil.

Conséquence pratique : si votre agent doit « savoir » quelque chose, ça passe par un outil ou par le contexte. Jamais par magie.

### 🖐️ 2. Les OUTILS — les mains (et le danger)
Un outil, c'est 3 choses :

```python
{
  "type": "function",
  "function": {
    "name": "chercher_client",                 # le nom
    "description": "Cherche un client par nom dans le CRM",   # QUAND s'en servir
    "parameters": {                            # AVEC QUOI
      "type": "object",
      "properties": {"nom": {"type": "string", "description": "Nom du client"}},
      "required": ["nom"]
    }
  }
}
```

Le modèle choisit l'outil **en lisant la description**. Une description floue = un outil mal utilisé. **Écrire les descriptions d'outils est un vrai travail d'ingénierie.**

> ⚠️ Règle d'or, on y reviendra au M2 et M6 : **la sécurité d'un outil est dans sa signature (ses paramètres), pas dans le prompt.**
> Un outil `executer_commande(commande: str)` restera dangereux même si vous écrivez en majuscules dans le prompt « NE JAMAIS SUPPRIMER DE FICHIERS ».

### 🔁 3. La BOUCLE — l'endurance
C'est ce qui distingue un agent d'un chatbot. Un chatbot fait **un** appel. Un agent en fait **N** jusqu'à ce que le travail soit fait.

Regardez la différence dans la démo (`demo/app.py`) — c'est exactement ça que vous allez voir tourner.

### 📓 4. La MÉMOIRE — le carnet
Deux sortes, à ne pas confondre :

| | Court terme | Long terme |
|---|---|---|
| C'est | L'historique de la conversation en cours | Ce qui survit d'une exécution à l'autre |
| Support | La variable `historique` | Fichier JSON, base SQLite, base vectorielle |
| Risque | Sature le contexte → coût et oubli | **Empoisonnement** : une mauvaise info écrite une fois est relue à chaque exécution |

> Le risque **ASI06 Memory Poisoning** du Top 10 OWASP Agentic vient de là : un prompt injecté qui atterrit en mémoire longue ne dure pas le temps d'une conversation — il dure **pour toujours**.
> ([source](https://www.promptfoo.dev/docs/red-team/owasp-agentic-ai/))

### 🔐 5. Les PERMISSIONS — le contrat de confiance
La question que personne ne pose au début et qui revient toujours à la fin :

> **Au nom de qui l'agent agit-il, et avec quels droits ?**

Un agent qui lit une base de données avec le compte administrateur peut détruire la base. Ce n'est pas un bug de l'agent — c'est un bug de conception.

Les 4 défenses de base (détail au M7) :
1. **Moindre privilège** — l'agent reçoit le plus petit droit utile
2. **Sandbox** — exécution du code dans un bac à sable, accès fichiers limité à un dossier
3. **HITL** — validation humaine obligatoire sur les actions irréversibles (envoyer, payer, supprimer)
4. **Traçabilité** — chaque appel d'outil est loggé

---

## 0.5 Chatbot vs Agent : la différence en une phrase

| | Chatbot | Agent |
|---|---|---|
| Entrée | Une question | **Un objectif** |
| Nombre d'appels au modèle | 1 | N (borné) |
| Accès au monde | Aucun | Des outils |
| Sortie | Du texte | **Un effet** (un fichier écrit, un email parti, une base mise à jour) |
| Risque principal | Dire une bêtise | **Faire une bêtise** |

---

## 0.6 Les 5 qualités d'un bon agent

Un agent « intelligent » qui n'a pas ces 5 qualités est un jouet dangereux.

| Qualité | Ça veut dire | Comment la mesurer |
|---|---|---|
| **Prévisible** | Pas créatif là où il ne faut pas | 20 exécutions sur la même entrée → même résultat |
| **Récupérable** | Il gère l'erreur au lieu de planter | On coupe le réseau : il réessaie, puis abandonne proprement |
| **Borné** | Limites d'étapes, de temps, de coût, de droits | Il existe un chiffre maximal de dépense par exécution |
| **Observable** | On peut rejouer et comprendre | Une trace complète : chaque décision + chaque appel d'outil |
| **Utile** | Il résout un problème qu'on peut chiffrer | « Avant : 2 h/jour. Après : 10 min. » |

---

## 0.7 🚫 Les 4 erreurs fatales du débutant

Celles-là, vous allez les faire si je ne vous les dis pas maintenant.

**1. Donner trop d'outils.**
Un agent avec 25 outils passe son temps à hésiter et se trompe de plus en plus. **3 à 7 outils bien choisis** valent mieux que 25. Si vous en avez besoin de plus, ce n'est pas un agent, c'en est plusieurs (M5).

**2. Croire que le prompt est une sécurité.**
Non. Le prompt est une *intention*, pas une *barrière*. Un utilisateur malin — ou un email piégé que votre agent lit — contourne un prompt en une phrase. La sécurité est dans le code.

**3. Ne pas borner la boucle.**
Une boucle sans `max_etapes` ni plafond de coût, c'est un agent qui peut tourner 3 heures et vider votre quota. Toujours les deux : **étapes ET budget**.

**4. Construire l'agent avant d'avoir écrit le problème.**
« Je veux un agent IA » n'est pas un cahier des charges. « Je veux que les 40 demandes de devis reçues chaque semaine par WhatsApp soient triées, qualifiées et répondues sous 2 h » en est un.

---

## 0.8 Ce que vous devez savoir faire en sortant de ce module

- [ ] Expliquer la différence chatbot / agent à quelqu'un en 30 secondes
- [ ] Réciter la formule « Modèle + Outils + Boucle + Mémoire + Permissions »
- [ ] Dessiner la boucle agentique de mémoire, avec ses 3 sorties
- [ ] Écrire la fiche d'un agent réel (nom, objectif, 3 outils, limites, métrique)
- [ ] Dire pourquoi un prompt n'est pas une sécurité

---

## 0.9 Pour aller plus loin (lecture facultative)

- [MIT Sloan — Agentic AI, explained](https://mitsloan.mit.edu/ideas-made-to-matter/agentic-ai-explained) : la vision économique, très clair
- [OWASP Top 10 for Agentic Applications](https://www.promptfoo.dev/docs/red-team/owasp-agentic-ai/) : les 10 risques. Lisez juste les noms pour l'instant, on les travaillera au M6.

---

➡️ **Exercices : [`02-EXERCICES.md`](./02-EXERCICES.md)**
