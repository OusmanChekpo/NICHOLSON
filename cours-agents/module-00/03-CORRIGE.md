# MODULE 0 — Corrigé du quiz

> 🔒 **N'ouvrez ce fichier qu'après avoir répondu aux 10 questions.**
> Le seul que vous trompez en trichant, c'est vous.

---

**1. Quelle est la différence entre un chatbot et un agent ?**

Un chatbot fait **un seul** appel au modèle et répond par du texte. Un agent fait **plusieurs** appels dans une boucle, peut **appeler des outils**, et produit un **effet** (fichier, email, base mise à jour). On lui donne un *objectif*, pas une question.

**2. Citez les 5 briques de la formule.**

`Agent = MODÈLE + OUTILS + BOUCLE + MÉMOIRE + PERMISSIONS`
(cerveau / mains / endurance / carnet / contrat)

**3. Quelles sont les 3 façons dont une boucle agentique peut se terminer ?**

1. ✅ **Succès** — le modèle répond sans appeler d'outil
2. ⏱️ **Limite atteinte** — `max_etapes` dépassé (l'agent tournait en rond)
3. 💥 **Erreur** — outil planté, API saturée (429), JSON invalide → réessayer ou abandonner proprement

**4. Où se trouve la vraie sécurité d'un outil : dans le prompt ou dans sa signature ?**

Dans sa **signature** (ses paramètres et le code qu'il exécute). Le prompt n'est qu'une intention : il peut être contourné par une instruction injectée dans un email, un fichier ou une page web que l'agent lit. Un outil `executer(commande: str)` reste dangereux même avec « NE JAMAIS SUPPRIMER » écrit en majuscules dans le prompt.

**5. Pourquoi faut-il toujours une limite d'étapes ?**

Parce qu'un agent qui n'atteint pas son but continue d'appeler le modèle indéfiniment : chaque tour coûte des tokens et du temps. Sans `max_etapes` ni plafond de budget, un agent peut tourner des heures et vider un quota. C'est le garde-fou n°1 (erreur fatale n°3).

**6. Citez 2 des 4 défenses de base côté permissions.**

Parmi : **moindre privilège** (le plus petit droit utile), **sandbox** (accès fichiers limité à un dossier, code exécuté isolé), **HITL** (validation humaine sur les actions irréversibles), **traçabilité** (chaque appel d'outil loggé).

**7. Vrai ou faux : « un bon prompt suffit à empêcher un agent de supprimer des fichiers ».**

**FAUX.** Archi-faux, et c'est l'erreur la plus coûteuse du métier. La suppression doit être rendue *impossible par la signature de l'outil*, pas déconseillée par le prompt.

**8. Qu'est-ce qu'une observation ?**

Le **résultat renvoyé par un outil**, réinjecté dans l'historique pour que le modèle le lise et décide de la suite. C'est le 3e temps de la boucle : DÉCIDER → AGIR → **OBSERVER** → recommencer.

**9. Citez 2 des 4 erreurs fatales du débutant.**

Parmi : (1) donner trop d'outils, (2) croire que le prompt est une sécurité, (3) ne pas borner la boucle, (4) construire l'agent avant d'avoir écrit le problème.

**10. Combien d'outils vaut-il mieux donner à un agent au départ ?**

**3 à 7.** Au-delà, la qualité de décision s'effondre : l'agent hésite et se trompe. Si vous en avez besoin de plus, ce n'est pas un agent unique, c'est un système multi-agents (Module 5).

---

### Auto-évaluation

- **10/10** — vous avez compris. Passez au Module 1.
- **8-9/10** — relisez la section concernée, puis passez au Module 1.
- **Moins de 8** — refaites le module 0. Ce n'est pas un échec, c'est un gain de temps : tout le reste repose sur ces 10 questions.
