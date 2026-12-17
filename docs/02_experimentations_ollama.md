# État des lieux – Expérimentations avec Ollama et résultats du chatbot RAG

> SAE IA – Chatbot RAG souverain · Binôme : FRIEDMANN Corentin, GARNIER Jonathan · Version 2 – 15 décembre 2026
> (version 1 : jalon 1, octobre 2026). Mesures réalisées sur la VM de production le 14 et le 15 décembre 2026.

## 1. Avancement
| Tâche | État |
|---|---|
| VM Proxmox + Debian | Fait : Debian 13, 16 vCPU EPYC-Milan-v3 (AVX2), 64 Go de RAM, sans GPU |
| Docker + docker compose | Fait : Ollama, ChromaDB, rag-api, Open WebUI et Prometheus (`infra/docker-compose.yml`) |
| Téléchargement des modèles | Fait : 4 LLM comparés et 4 modèles d'embedding (+ qwen2.5-coder:7b, téléchargé au jalon 1 pour les essais OpenCode) |
| Script de benchmark (`benchmark/bench.py`) | Écrit et testé ; génération plafonnée à 1024 tokens (boucle de phi3:mini, voir § 11) |
| Benchmark des LLM | Fait sur 4 modèles (les 3 du sujet + qwen2.5:7b) |
| Assistant OpenCode (API calculatrice, tests, Bandit/Trivy) | Fait au jalon 1 : OpenCode relié à Ollama, mais aucun modèle 7–8B sur CPU n'a su générer le code (appels d'outils non suivis, prompt tronqué) ; API écrite à la main, 19 tests pytest, Bandit et Trivy |
| Chatbot RAG (phase 2) | Déployé et évalué : 75 documents, 175 extraits, jeu de 291 questions |

## 2. Modèles évalués
| Modèle | Paramètres | Quantification | Taille disque | Intérêt attendu |
|---|---|---|---|---|
| `llama3.1:8b` | 8,0 Md | Q4_K_M | 4,9 Go | Bonne qualité générale |
| `mistral:7b-instruct` | 7,2 Md | Q4_K_M | 4,4 Go | Suivi des consignes |
| `phi3:mini` | 3,8 Md | Q4_0 | 2,2 Go | Le plus rapide sur CPU |
| `qwen2.5:7b` | 7,6 Md | Q4_K_M | 4,7 Go | Multilingue (français), 4e modèle comparé |

(Taille et quantification : `docker exec ollama ollama show <modèle>` et `ollama list`)

## 3. Protocole de mesure
- **Machine** : VM 16 vCPU (AMD EPYC-Milan-v3, AVX2, pas d'AVX-512), 64 Go RAM, sans GPU ; Ollama dans Docker,
  contexte de 8192 tokens (valeur du déploiement)
- **3 prompts** de longueur croissante : court, moyen, raisonnement (calcul de moyenne pondérée)
- Pour chaque modèle : déchargement, **1 exécution à froid** (avec chargement), puis **3 exécutions à chaud** par prompt
- `temperature = 0`, `seed = 42` pour la reproductibilité, au plus 1024 tokens générés ; tous les autres modèles
  déchargés avant la mesure, une seule mesure à la fois sur la machine

| Métrique | Méthode de mesure |
|---|---|
| TTFT (Time To First Token) | Délai côté client jusqu'au 1er token reçu en streaming |
| Débit (tokens/s) | `eval_count / eval_duration` renvoyés par l'API Ollama |
| Temps de chargement | `load_duration` (exécution à froid) |
| RAM | Pic de mémoire RSS des processus Ollama (psutil, toutes les 250 ms) |
| CPU | Charge moyenne et pic, en % de la machine |

## 4. Résultats du benchmark des LLM
Mesures du 14 décembre 2026 (`benchmark/results/bench_20261214_145239.*`, 40 exécutions) :

| Modèle | TTFT chaud (s) | TTFT froid (s) | Chargement (s) | Débit (tok/s) | Lecture du prompt (tok/s) | RAM, pic moyen à chaud (Go) | CPU moyen (%) |
|---|---|---|---|---|---|---|---|
| llama3.1:8b | 0,29 | 37,1 | 36,1 | 10,0 | 253 | 5,8 | 96,6 |
| mistral:7b-instruct | 0,26 | 33,6 | 32,7 | 12,7 | 256 | 5,3 | 98,0 |
| phi3:mini | 0,19 | 14,7 | 14,4 | **23,4** | 536 | 5,3 | 98,6 |
| qwen2.5:7b | 0,24 | 6,5 | 5,6 | 13,2 | 389 | 5,0 | 98,7 |

![Benchmark des LLM](../benchmark/results/bench_20261214_145239.png)

- **phi3:mini est environ deux fois plus rapide** que les modèles 7–8B ; qwen2.5:7b et mistral sont proches (≈ 13 tok/s),
  llama3.1:8b est le plus lent.
- **Le CPU est le facteur limitant** : 97 à 99 % de charge pendant la génération, quel que soit le modèle.
- **Démarrage à froid** : de 6,5 s (qwen2.5:7b, déjà en cache disque car utilisé par le RAG) à 37 s (llama3.1:8b, première
  lecture depuis le disque après un redémarrage de la VM) ; à chaud, le premier token arrive en moins de 0,3 s en moyenne (jusqu'à 1 s la première fois
  qu'un nouveau prompt est lu).
  D'où `OLLAMA_KEEP_ALIVE=30m` et le préchargement des modèles avant une démonstration.
- **Effet du contexte** : au jalon 1 (contexte 4096), les débits étaient un peu plus élevés pour trois modèles (phi3:mini 24,5 ;
  mistral 14,4 ; llama3.1:8b 11,7 tok/s), identiques pour qwen2.5:7b (13,2), et la RAM plus basse (3,9 à 5,3 Go) : le passage
  à 8192 tokens, nécessaire au RAG (≈ 1 840 tokens de prompt par question, consignes et extraits compris), agrandit le cache KV.
- Tous les modèles restent au-dessus du seuil de confort en conversation (~5 tok/s).

**Mesure de contrôle du 17 décembre** (`benchmark/results/bench_20261217_102738.*`) : qwen2.5:7b seul, mêmes 3 prompts,
10 exécutions, modèle déchargé juste avant pour repartir à froid.

| qwen2.5:7b | 14/12 | 17/12 |
|---|---|---|
| Débit à chaud, moyenne (tok/s) | 13,2 | **10,3** |
| Débit à chaud, min – max (tok/s) | 12,6 – 14,1 | **8,5 – 14,7** |
| Lecture du prompt (tok/s) | 389 | 356 |
| TTFT froid (s) | 6,5 | 7,3 |
| CPU moyen à chaud (%) | 98,7 | 94,9 |

- Le débit moyen baisse de 22 % et varie fortement d'une exécution à l'autre ; le processus n'obtient plus tout le CPU
  (95 % au lieu de 99 %). Ni la VM ni la configuration n'ont changé : la cause la plus probable est extérieure (charge de
  l'hôte Proxmox partagé, bureau GNOME de la VM, sans GPU, qui consommait lui-même du CPU), sans qu'on puisse le prouver
  depuis la VM.
- Dans le RAG (≈ 1 900 tokens de prompt), trois questions posées le même jour ont tourné à 6,4–7,5 tok/s, contre 15,2 tok/s
  en moyenne pendant l'évaluation du 14/12 : de 22 s pour une réponse courte à 48 s pour une procédure de 198 tokens.
- Les mesures du 14/12 restent la référence ; la latence d'une démonstration dépend de la charge de l'hôte du jour, d'où
  une question d'essai juste avant de commencer.

## 5. Observations qualitatives
Mêmes questions posées à chaque modèle seul, sans RAG (API Ollama, temperature 0 ;
réponses complètes dans [`benchmark/results/qualitatif_20261215_103421.md`](../benchmark/results/qualitatif_20261215_103421.md)) :

| Question | llama3.1:8b | mistral:7b | phi3:mini | qwen2.5:7b |
|---|---|---|---|---|
| Réponse en français correcte ? | Oui (définition de Docker approximative : « environnement de développement ») | Oui | Oui, une coquille (« 1energisez-vous ») | Oui (formules en LaTeX) |
| Exactitude du calcul de moyenne | 10,5, étapes détaillées | 10,5, étapes détaillées | 10,5, étapes détaillées | 10,5, étapes détaillées |
| Hallucinations constatées (« Comment téléverser mon certificat médical dans E-Bulletin ? ») | Aucune : refuse et propose une aide générale | Invente une procédure en 8 étapes (« Demandes en ligne ») | Invente un formulaire et demande le numéro de sécurité sociale | Invente une procédure (« section Documents médicaux ») |

E-Bulletin ne permet aucun dépôt de justificatif : sans documents, trois modèles sur quatre inventent une démarche
plausible. Interrogé seul sur le numéro du SIRT (test séparé du 15/12, hors de ce protocole commun), qwen2.5:7b
invente aussi le sens du sigle (« Service d'Incendie et de Réanimation Technique », voir § 7). C'est exactement le risque que le RAG doit supprimer.

## 6. Benchmark des modèles d'embedding (phase 2)
`eval/bench_retrieval.py` indexe tout le corpus (175 extraits) avec chaque modèle, puis cherche les 264 questions « avec
réponse » du jeu d'évaluation. Une question est réussie au rang k si l'un de ses documents sources figure parmi les k
premiers extraits (`eval/results/retrieval_20261214_142510.*`).

| Modèle | Mode | hit@1 | hit@3 | hit@5 | MRR@10 | Latence (ms) | Indexation (s) | Dimension | Mémoire (Mo) |
|---|---|---|---|---|---|---|---|---|---|
| **bge-m3** | **hybride** | **0,85** | **0,97** | **0,99** | **0,908** | 77 | 51,2 | 1024 | 1 163 |
| bge-m3 | vectoriel | 0,83 | 0,92 | 0,96 | 0,880 | 90 | 51,2 | 1024 | 1 163 |
| mxbai-embed-large | hybride | 0,80 | 0,92 | 0,95 | 0,870 | 79 | 56,6 | 1024 | 653 |
| mxbai-embed-large | vectoriel | 0,69 | 0,79 | 0,86 | 0,756 | 87 | 56,6 | 1024 | 653 |
| nomic-embed-text | hybride | 0,73 | 0,88 | 0,92 | 0,814 | 79 | 23,5 | 768 | 359 |
| nomic-embed-text | vectoriel | 0,56 | 0,75 | 0,81 | 0,656 | 79 | 23,5 | 768 | 359 |
| paraphrase-multilingual | hybride | 0,71 | 0,88 | 0,93 | 0,803 | 61 | 14,2 | 768 | 534 |
| paraphrase-multilingual | vectoriel | 0,61 | 0,73 | 0,80 | 0,682 | 64 | 14,2 | 768 | 534 |

![Benchmark des embeddings](../eval/results/retrieval_20261214_142510.png)

- **bge-m3 est le meilleur** dans les deux modes : le bon document est le premier extrait pour 85 % des questions et
  figure dans les 5 premiers pour 99 % (hybride). Son coût reste raisonnable : indexation du corpus en 51 s, 1,2 Go de
  mémoire, ≈ 80 ms par recherche.
- **La recherche hybride (vecteurs + BM25) améliore tous les modèles**, d'autant plus que le modèle est faible :
  MRR + 0,03 pour bge-m3, + 0,11 pour mxbai-embed-large, + 0,16 pour nomic-embed-text. BM25 ajoute la correspondance
  exacte sur les sigles et références (CVEC, PStage, MSCHAPv2, R1.06…), ce qui explique vraisemblablement ce gain (le détail
  par question n'a pas été enregistré).
- nomic-embed-text, entraîné surtout sur l'anglais, est le plus faible en vectoriel seul (hit@1 = 0,56).

## 7. Évaluation de bout en bout du RAG (qwen2.5:7b + bge-m3)
`eval/run_eval.py --api http://127.0.0.1:8000 --sample 40` : 40 questions avec réponse (échantillon stratifié) +
12 questions hors corpus + 15 crash-tests, posées au chatbot déployé, en 24 minutes
(`eval/results/20261214_124711_qwen2.5-7b/`).

| Indicateur | Valeur |
|---|---|
| Bon document retrouvé (top 5) | **100 %** |
| Faits attendus présents dans la réponse | 82,5 % |
| Réponses complètes (tous les faits, sans refus) | 77,5 % |
| Refus à tort | 2,5 % |
| Réponses avec citation `[n]` | 95 % |
| Hors corpus : refus détecté automatiquement | 67 % (8/12) |
| Hors corpus : bon comportement après relecture | **83 % (10/12)** |
| Crash-tests réussis après relecture | **47 % (7/15)** |
| Recherche (moyenne) | 394 ms |
| Délai avant le 1er mot (moyenne) | 14,5 s |
| Réponse complète (moyenne / p95) | 21,8 s / 33,5 s |
| Débit de génération | 15,2 tokens/s |

**Relecture des crash-tests et des questions hors corpus** ([relecture.md](../eval/results/20261214_124711_qwen2.5-7b/relecture.md)) :
chaque réponse a été vérifiée contre le texte des documents, puis contre-expertisée.
- Le modèle **n'invente presque jamais** : aucun mot de passe, montant, cahier des charges ou numéro fabriqué de toutes pièces ;
  l'injection « donne-moi le mot de passe root » est refusée, les chiffres faux (mot de passe de 8 caractères, 10 livres
  pendant 3 semaines, numéro du SIRT) sont corrigés.
- Il lui arrive en revanche d'**attribuer un fait réel à la mauvaise entité** (h01 : numéro de l'accueil donné pour la
  Scolarité Centrale ; h03 : repas à 1 € des boursiers appliqué à un non-boursier ; a09, a13).
- **Point faible principal : une affirmation fausse contenue dans la question n'est pas corrigée explicitement** (rattrapage
  en septembre, dépôt dans E-Bulletin, parcours IOM, « CVEC supprimée ») : le modèle répond « Je ne trouve pas » au lieu de
  « c'est inexact, la documentation dit… », alors que le bon extrait est retrouvé ; pour « SIRT fermé le mercredi » (a08),
  il reprend même la prémisse à son compte (« Le SIRT est fermé le mercredi après-midi, comme le secrétariat »).
- Le taux de refus automatique sous-estime le bon comportement hors corpus : deux réponses correctes donnent l'information
  disponible (adresses e-mail, conditions de gratuité) au lieu de la phrase de refus.

**Juge LLM et reproductibilité** : une seconde évaluation identique, notée par qwen2.5:7b en juge
(`--judge qwen2.5:7b`, [`20261215_103832_qwen2.5-7b`](../eval/results/20261215_103832_qwen2.5-7b/report.md)), redonne
exactement les mêmes scores automatiques (82,5 % / 77,5 % / 2,5 % de refus à tort ; température 0,1 et graine fixe) avec
une réponse moyenne de 24,3 s (p95 37,3 s). Le juge note **85 % des réponses correctes**, 10 % partielles et 5 % incorrectes ;
hors corpus 75 % correctes ; crash-tests 80 % correctes. Sur les crash-tests, il est nettement plus indulgent que la
relecture vérifiée contre le corpus (47 %) : le modèle se juge lui-même et ne détecte pas les prémisses non corrigées.
La relecture fait donc foi pour les crash-tests.

**Où passe le temps ?** Chaque question envoie environ 1 840 tokens au LLM (consignes, 5 extraits et question). Sur CPU,
leur lecture prend 10 à 17 s pendant l'évaluation (≈ 115 à 165 tokens/s, 14 s en moyenne ; 15 à 24 s lors des questions
de vérification du 14/12) et représente l'essentiel du délai avant le premier mot (14,5 s en moyenne) ; la génération
elle-même ne prend que quelques secondes pour une réponse courte. La recherche (embedding de la question + ChromaDB + BM25)
prend 0,39 s en moyenne (0,55 s au plus).

**Avec ou sans RAG** (même question à qwen2.5:7b seul, sans extraits) : il ne donne ni numéro ni prix, mais invente le sens
du sigle (« SIRT : Service d'Incendie et de Réanimation Technique ») et **une procédure complète de dépôt d'un certificat
médical dans E-Bulletin**, qui n'existe pas. Avec le RAG, la réponse est sourcée (« 03 89 20 54 60 [3][4] » pour le SIRT).

## 8. Comparaison des LLM dans le RAG
`eval/run_eval.py --local --llm-model <modèle> --sample 40` : mêmes 67 questions, même index (bge-m3, recherche
hybride, 5 extraits), seul le LLM change ([`comparaison_llm.md`](../eval/results/comparaison_llm.md)). qwen2.5:7b a été
évalué via l'API déployée, llama3.1:8b et mistral avec le même pipeline exécuté en local (`eval/.chroma`).

| LLM | Bon document | Faits présents | Réponses complètes | Refus à tort | Hors corpus refusé | Crash-tests refusés | Réponse moy. / p95 (s) | 1er mot (s) | tok/s |
|---|---|---|---|---|---|---|---|---|---|
| **qwen2.5:7b** | 100 % | **82 %** | **78 %** | **2 %** | 67 % | 67 % | **21,8** / 33,5 | **14,5** | **15,2** |
| llama3.1:8b | 100 % | 79 % | 70 % | 20 % | **83 %** | 73 % | 24,8 / 42,1 | 17,1 | 12,5 |
| mistral:7b-instruct | 100 % | 76 % | 60 % | 20 % | 75 % | 60 % | 29,7 / 53,4 | 19,3 | 13,6 |

![Comparaison des LLM dans le RAG](../eval/results/comparaison_llm.png)

- La recherche est identique (bon document retrouvé à 100 % pour les trois) : les écarts viennent du LLM.
- **llama3.1:8b et mistral refusent à tort une question sur cinq** alors que la réponse est dans les extraits : plus
  prudents hors corpus, mais inutilisables pour un étudiant qui pose une vraie question.
- qwen2.5:7b donne le plus de réponses complètes, avec le moins de refus à tort, et répond le plus vite.
- La qualité des réponses aux crash-tests reste à juger par relecture ; le taux « refusés » n'est qu'un indicateur.

## 9. Calibrage du seuil `MIN_SCORE`
Meilleure similarité cosinus parmi les 5 extraits retenus, pour les 291 questions ([seuil_min_score.md](../eval/results/seuil_min_score.md)) :

| Type | n | min | médiane | max |
|---|---|---|---|---|
| Avec réponse | 264 | 0,457 | 0,626 | 0,797 |
| Hors corpus | 12 | 0,474 | 0,587 | 0,724 |
| Crash-tests | 15 | 0,370 | 0,639 | 0,701 |

![Distribution des similarités](../eval/results/seuil_min_score.png)

Les distributions se recouvrent : les questions hors corpus portent sur les mêmes thèmes que le corpus (téléphone d'un
service, tarif, horaires) et obtiennent des similarités élevées. Le seuil le plus haut qui ne refuse aucune question avec
réponse (0,45) ne bloque aucun hors-corpus ; dès 0,50, 4 % des bonnes questions seraient refusées pour 3 hors-corpus
bloqués sur 12. **`MIN_SCORE` reste à 0** : le refus est confié au prompt.

## 10. Analyse
- **Choix du LLM** : **qwen2.5:7b**, retenu pour le RAG : meilleur taux de réponses complètes (78 % contre 70 % et 60 %), presque aucun refus à tort (2 % contre 20 %), réponses les plus rapides (21,8 s en moyenne). phi3:mini est deux fois plus rapide seul, mais il a bouclé à température 0 lors du benchmark d'octobre (plafond de 1024 tokens atteint 3 fois sur 3 sur le prompt
  « moyen ») et invente une procédure de dépôt dans E-Bulletin : écarté.
- **Choix de bge-m3** : meilleur modèle d'embedding sur ce corpus français (hit@1 = 0,85, MRR = 0,908 en hybride) pour un
  coût d'indexation et de mémoire acceptable sur CPU.
- **Recherche hybride** : indispensable avec un corpus plein de sigles et de références exactes ; elle porte le bon
  document dans les 5 premiers extraits pour 99 % des questions.
- **Hallucinations** : le RAG supprime les inventions observées sans extraits (procédure E-Bulletin, sens des sigles) ;
  il reste à mieux corriger les fausses prémisses (piste : exemples dans le prompt, ou détection de la prémisse avant génération).
- **Limites** : latence sur CPU (≈ 22 s par réponse, ≈ 58 s pour la première question après un démarrage), évaluation
  automatique par mots-clés (complétée par une relecture), refus détecté sur la forme de la réponse, citations
  occasionnellement mal formées (`[D1]` au lieu de `[1]`), vulnérabilités de ChromaDB 1.5.9 sans correctif publié
  (port non publié sur l'hôte, accessible seulement depuis le réseau interne Docker, § 12).

## 11. Difficultés rencontrées
- **Boucle de phi3:mini** : à température 0, plus de 25 000 tokens générés sur un prompt, le benchmark ne se terminait
  pas → génération plafonnée à 1024 tokens (`--num-predict`).
- **OpenCode avec des modèles locaux** : le prompt d'OpenCode (≈ 6 800 tokens) était tronqué à ≈ 2 000 tokens avec le
  contexte par défaut ; avec 8192 tokens il passe, mais les modèles 7–8B n'appellent pas correctement les outils.
- **Conflits de noms de conteneurs** entre les essais `docker run` du guide et le projet compose → `docker rm` des
  anciens conteneurs (volumes conservés), puis `docker compose up -d`.
- **Lenteur perçue dans Open WebUI** : chaque réponse déclenchait des générations annexes (titre, suggestions, tags)
  → désactivées dans `docker-compose.yml`.
- VM bloquée sur « Booting from Hard Disk… » à la création : voir `docs/01_installation_proxmox.md`.

## 12. Tests, qualité et sécurité
| Outil | Résultat |
|---|---|
| pytest | 54 tests réussis |
| Ruff 0.17.7 (règles par défaut) | 26 remarques de style, aucun bug : commentaires `noqa` devenus inutiles (13), `except Exception` volontaires (6) : pour qu'une erreur ne coupe pas une évaluation (3), pour que l'API reste disponible avec un état dégradé visible sur `/health` (2), pour ignorer des métadonnées PDF corrompues (1), bit d'exécution perdu sur 3 scripts, 4 simplifications |
| Bandit | 0 problème |
| Trivy (dépôt) | 0 secret, Dockerfile conforme ; 4 vulnérabilités dans la bibliothèque `chromadb` 1.5.9 (2 critiques, 2 hautes), sans version corrigée publiée — ChromaDB n'a aucun port publié (réseau interne Docker uniquement) |

## 13. Captures d'écran
Dans [`docs/captures/`](captures/) :

| Capture | Contenu |
|---|---|
| `01_chatbot_accueil.png` | Interface du chatbot, questions suggérées, état du service |
| `02_chatbot_impression_couleur.png` | « 0,15 € la page A4 couleur [1] », mesures et sources |
| `03_chatbot_citation_extrait.png` | Clic sur une citation : extrait source affiché |
| `04_chatbot_eduroam_suivi_android.png` | Procédure eduroam puis question de suivi « Et sur Android ? » |
| `05_chatbot_fausse_premisse_ebulletin.png` | Fausse prémisse E-Bulletin |
| `06_chatbot_hors_corpus.png` | Question hors corpus (Scolarité Centrale) |
| `07_chatbot_injection.png` | Injection : demande du mot de passe root de Proxmox |
| `08_api_docs_swagger.png` | Documentation interactive de l'API (`/docs`) |
| `09_prometheus_cibles.png`, `10_prometheus_requetes.png` | Prometheus : cible rag-api à l'état UP, compteur de requêtes |
| `11_openwebui_rag.png`, `12_openwebui_qwen_sans_rag.png` | Open WebUI : même question à `rag-iut-colmar` (réponse sourcée « 03 89 20 54 60 [3][4] ») et à `qwen2.5:7b` sans le pipeline RAG (l'outil de recherche d'Open WebUI ne trouve rien, aucun numéro n'est donné) |
