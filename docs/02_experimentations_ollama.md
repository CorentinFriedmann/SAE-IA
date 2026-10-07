# État des lieux – Premières expérimentations avec Ollama

> SAE IA – Chatbot RAG souverain · Binôme : `<Nom 1>`, `<Nom 2>` · Version 1 – `<date>`

## 1. Avancement
| Tâche | État |
|---|---|
| VM Proxmox + Debian | `<fait / en cours>` |
| Docker + docker-compose (Ollama + Open WebUI) | `<…>` |
| Téléchargement des modèles | `<…>` |
| Script de benchmark (`benchmark/bench.py`) | Écrit, `<testé / à tester>` |
| Benchmark des 3 modèles | `<…>` |
| Assistant OpenCode (API calculatrice, tests, Bandit/Trivy) | À faire |

## 2. Modèles évalués
| Modèle | Paramètres | Quantification | Taille disque | Intérêt attendu |
|---|---|---|---|---|
| `llama3.1:8b` | 8 Md | Q4_K_M | `<x Go>` | Bonne qualité générale |
| `mistral:7b-instruct` | 7 Md | Q4_K_M | `<x Go>` | Suivi des consignes |
| `phi3:mini` | 3,8 Md | Q4_K_M | `<x Go>` | Le plus rapide sur CPU |

(Taille et quantification : `docker exec ollama ollama show <modèle>`)

## 3. Protocole de mesure
- **Machine** : VM `<n>` vCPU (`<type CPU>`), 64 Go RAM, sans GPU
- **3 prompts** de longueur croissante : court, moyen, raisonnement (calcul de moyenne pondérée)
- Pour chaque modèle : déchargement, **1 exécution à froid** (avec chargement), puis **3 exécutions à chaud** par prompt
- `temperature = 0`, `seed = 42` pour la reproductibilité ; un seul modèle chargé à la fois

| Métrique | Méthode de mesure |
|---|---|
| TTFT (Time To First Token) | Délai côté client jusqu'au 1er token reçu en streaming |
| Débit (tokens/s) | `eval_count / eval_duration` renvoyés par l'API Ollama |
| Temps de chargement | `load_duration` (exécution à froid) |
| RAM | Pic de mémoire RSS des processus Ollama (psutil, toutes les 250 ms) |
| CPU | Charge moyenne et pic, en % de la machine |

## 4. Premiers résultats
*Coller ici le tableau généré par `python plot.py` (`results/bench_*.md`) et le graphique `results/bench_*.png`.*

| Modèle | TTFT chaud (s) | TTFT froid (s) | Chargement (s) | Débit (tok/s) | RAM pic (Go) | CPU moyen (%) |
|---|---|---|---|---|---|---|
| llama3.1:8b | | | | | | |
| mistral:7b-instruct | | | | | | |
| phi3:mini | | | | | | |

## 5. Observations qualitatives
Mêmes questions posées dans Open WebUI :
| Question | llama3.1:8b | mistral:7b | phi3:mini |
|---|---|---|---|
| Réponse en français correcte ? | | | |
| Exactitude du calcul de moyenne | | | |
| Hallucinations constatées | | | |

## 6. Analyse (à rédiger après les mesures)
- Rapport débit / qualité : quel modèle retenir pour le RAG ?
- Effet du démarrage à froid → intérêt de `OLLAMA_KEEP_ALIVE`
- Limite CPU : un débit inférieur à ~5 tok/s est pénible en conversation
- Influence du type de CPU Proxmox (AVX2) sur les performances `<si testé>`

## 7. Difficultés rencontrées
- `<ex. VM bloquée au démarrage : cause et résolution>`
- `<…>`

## 8. Prochaines étapes (avant le 13 octobre)
1. Finaliser le benchmark et les graphiques
2. Ajouter un 4e modèle (`qwen2.5:7b`) pour comparer
3. OpenCode : API calculatrice FastAPI → tests unitaires générés → Bandit + Trivy
4. Préparer la démo du Jalon 1
