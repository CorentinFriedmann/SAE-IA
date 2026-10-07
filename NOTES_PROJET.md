# SAE IA – Chatbot RAG souverain (notes de cadrage)

## 1. Contexte & objectifs
- **Diplôme** : B.U.T. Réseaux & Télécommunications – 3ème année
- **Parcours** : Développement Système et Cloud (SysAdmin & Cloud)
- **Volume** : ~70 h, projet en binôme
- **Mots-clés** : Docker, Ollama, Open WebUI, RAG, ChromaDB, FastAPI, Opencode, Metrics

Pourquoi des LLM locaux (souverains) :
1. Confidentialité absolue des données métier (aucune fuite vers des API SaaS externes)
2. Maîtrise de l'infrastructure et des coûts (pas de facturation au token)
3. Intégration fine dans le Système d'Information (SI)

**But final** : concevoir, bencher, optimiser et déployer un chatbot RAG qui répond avec précision aux questions des étudiants/usagers à partir de documents de l'établissement (ex. Scolarité, Service Informatique – SIRT).

## 2. Prérequis (serveur sans GPU)
| Élément | Minimum | Pourquoi |
|---|---|---|
| Linux Debian/Ubuntu | 64 bits, noyau récent | Compatibilité des binaires |
| Docker (+ compose) | – | Ollama et Open WebUI en conteneurs |
| curl / wget | – | Téléchargements |
| git | – | Dépôt du projet |
| Python ≥ 3.9 + pip (+ virtualenv) | – | OpenCode, API, scripts |
| RAM | 4 Go (8 Go recommandés) | Cache d'inférence des modèles |
| Disque | 5 Go (~10 Go pour les gros modèles) | Modèles + dépendances |

## 3. Phase 1 – Socle infra, assistant OpenCode & benchmark (→ Jalon 1)

### 3.1 Installation d'Ollama (CPU, en conteneur)
```bash
docker run -d -v ollama:/root/.ollama -p 11434:11434 --name ollama ollama/ollama
docker exec -it ollama ollama -v   # vérification
```
Ollama détecte seul l'absence de GPU (la doc du prof suggère `export OLLAMA_NO_GPU=1`).
> ⚠️ À vérifier : une variable exportée dans `~/.bashrc` n'atteint pas le conteneur ; il faudra la passer via `-e`/`environment:` si besoin.

### 3.2 Conteneurisation « niveau production »
- `docker-compose.yml` déployant **Ollama + Open WebUI**
- Gestion GPU (NVIDIA container toolkit) **ou** CPU
- Volumes de persistance (modèles, données WebUI)

### 3.3 Benchmark des modèles (≥ 3)
Modèles proposés par M. Guillaume REHM :
| Modèle | Paramètres | Remarque |
|---|---|---|
| `llama3.1:8b` | 8 Md | ~4 Go de RAM, bonne qualité |
| `mistral:7b-instruct` | 7 Md | Optimisé consignes, faible conso |
| `phi3:mini` | 3,8 Md | Très léger, le plus rapide sur CPU |

(Autres exemples cités : `llama3.2:3b`, `qwen2.5:7b`.)
> Note : le tableau d'origine indique « M » (millions) — ce sont des **milliards** de paramètres.

Métriques à mesurer :
- Time To First Token (TTFT)
- Débit (tokens/s)
- Empreinte mémoire RAM/VRAM
- Charge CPU/GPU

### 3.4 Prise en main de l'assistant OpenCode
1. Générer un module exemple : **API Calculatrice REST** (Python/FastAPI)
2. Faire générer par l'IA la **suite complète de tests unitaires**
3. **Analyse statique + scan de vulnérabilités** (Bandit, Trivy)

### 3.5 Jalon 1 – **13 octobre** (validation obligatoire par l'enseignant)
- Démo du benchmark d'infra + de la chaîne de dev assistée
- Documentation : tests de modèles, mesures, résultats

## 4. Phase 2 – Pipeline RAG & chatbot
- Ingestion des documents de l'établissement (Scolarité, SIRT)
- Embeddings + base vectorielle **ChromaDB** (benchmark des embeddings aussi)
- API **FastAPI** (retrieval + génération via Ollama)
- Frontend du chatbot
- Optimisation / limitation des hallucinations

## 5. Livrables (dépôt Git structuré)
- `docker-compose.yml` + fichiers de configuration infra
- Rapport de benchmark d'infra (graphiques comparatifs LLM **et** embeddings)
- Code source complet : pipeline RAG, API, frontend
- `README.md` exhaustif : architecture, déploiement pas à pas, guide d'utilisation

## 6. Soutenance – 16 ou 17 décembre
- Démo en direct : 15 min de présentation + 10 min de questions
- Crash-tests d'hallucinations par le jury

## Calendrier récap
| Date | Échéance |
|---|---|
| 13 octobre | Jalon 1 : infra + benchmark + OpenCode + doc |
| 16/17 décembre | Soutenance finale + livrables |
