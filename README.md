# SAE IA – Chatbot RAG souverain de l'IUT de Colmar

Chatbot qui répond aux questions des étudiants et des personnels de l'IUT de Colmar (services numériques du SIRT,
scolarité, vie étudiante, BUT Réseaux & Télécommunications, procédures du secrétariat) **uniquement à partir de la
documentation de l'établissement**, en citant ses sources. Tout tourne en local sur une VM Proxmox sans GPU :
aucune donnée ne part vers un service externe, aucun coût à la requête.

B.U.T. R&T 3e année, parcours Cloud — FRIEDMANN Corentin, GARNIER Jonathan — encadrants : DROUHIN Frédéric, Guillaume REHM.
Cahier des charges : [NOTES_PROJET.md](NOTES_PROJET.md).

## Résultats

Mesures sur la VM de production (16 vCPU EPYC-Milan-v3, sans GPU), 14 et 15 décembre 2026. Détail et analyse :
[docs/02_experimentations_ollama.md](docs/02_experimentations_ollama.md).

| Indicateur | Résultat |
|---|---|
| Bon document retrouvé | **100 %** en bout de chaîne (40 questions) ; 99 % des 264 questions dans les 5 premiers extraits (bge-m3 hybride, MRR 0,908) |
| Faits attendus présents / réponses complètes | 82 % / 78 % |
| Refus à tort | **2 %** (contre 20 % avec llama3.1:8b ou mistral:7b-instruct) |
| Hors corpus : bon comportement (relecture) | 10 / 12 |
| Crash-tests réussis (relecture) | 7 / 15 — point faible : une affirmation fausse de la question n'est pas toujours corrigée |
| Juge LLM (qwen2.5:7b, 2e évaluation) | 85 % des réponses jugées correctes (10 % partielles) ; plus indulgent que la relecture sur les crash-tests (80 % contre 47 %) |
| Temps de réponse | 21,8 s en moyenne (p95 33,5 s), 1er mot 14,5 s, recherche 0,39 s en moyenne (0,55 s au plus) |
| Débit de génération (qwen2.5:7b seul) | 13,2 tokens/s |

Rapports : [évaluation](eval/results/20261214_124711_qwen2.5-7b/report.md) · [évaluation avec juge](eval/results/20261215_103832_qwen2.5-7b/report.md) ·
[relecture des crash-tests](eval/results/20261214_124711_qwen2.5-7b/relecture.md) ·
[comparaison des LLM](eval/results/comparaison_llm.md) · [embeddings](eval/results/retrieval_20261214_142510.md) ·
[benchmark des LLM](benchmark/results/bench_20261214_145239.md) · [seuil MIN_SCORE](eval/results/seuil_min_score.md) ·
[captures d'écran](docs/captures/).

## Sommaire

1. [Architecture](#1-architecture)
2. [Arborescence](#2-arborescence)
3. [Déploiement pas à pas](#3-déploiement-pas-à-pas)
4. [Guide d'utilisation](#4-guide-dutilisation)
5. [Fonctionnement du RAG](#5-fonctionnement-du-rag)
6. [Évaluation et benchmarks](#6-évaluation-et-benchmarks)
7. [Configuration](#7-configuration)
8. [Tests, qualité et sécurité](#8-tests-qualité-et-sécurité)
9. [Dépannage](#9-dépannage)
10. [Phase 1 : benchmark des LLM](#10-phase-1--benchmark-des-llm)

## 1. Architecture

```
                         VM Debian 13 (Proxmox, 16 vCPU, 64 Go, sans GPU) — docker compose
 Navigateur ─────────────────────────────────────────────────────────────────────────────────────────
   │  :8000  interface web du chatbot          :3000  Open WebUI (modèle « rag-iut-colmar »)
   ▼                                              │  API compatible OpenAI (/v1/chat/completions)
 ┌──────────────────────────── rag-api (FastAPI) ◄┘ ───────────────────────────────┐
 │ 1. question ─► embedding (bge-m3)                                                │
 │ 2. recherche hybride : ChromaDB (similarité cosinus) + BM25 lexical → fusion RRF │──► /metrics (Prometheus)
 │ 3. top-5 extraits (≤ 2 par document) ─► prompt « réponds uniquement avec [n] »    │
 │ 4. génération en flux (qwen2.5:7b) ─► réponse + sources citées + mesures         │
 └──────┬───────────────────────────────────────────────┬──────────────────────────┘
        │ /api/embed, /api/chat                          │ HTTP :8000 (réseau interne)
   ┌────▼─────┐                                    ┌─────▼─────┐
   │  Ollama  │ LLM + embeddings (CPU, AVX2)        │ ChromaDB  │ 175 extraits indexés
   └──────────┘                                    └───────────┘
        ▲ au démarrage : téléchargement des modèles absents, indexation de data/corpus (75 documents)
```

| Service | Image | Port | Rôle |
|---|---|---|---|
| `ollama` | `ollama/ollama` | 127.0.0.1:11434 | Inférence LLM et embeddings (volume `ollama_data`) |
| `chromadb` | `chromadb/chroma:1.5.9` | interne | Base vectorielle persistante (volume `chroma_data`) |
| `rag-api` | construite depuis `rag/` | 8000 | Pipeline RAG, interface web, API JSON/SSE, API OpenAI, `/metrics` |
| `open-webui` | `ghcr.io/open-webui/open-webui` | 3000 | Interface de chat ; voit le RAG comme un modèle |
| `prometheus` | `prom/prometheus` (profil `monitoring`) | 127.0.0.1:9090 | Historique des métriques du RAG |

## 2. Arborescence

```
data/corpus/     75 documents sources (25 PDF, 25 DOCX, 25 Markdown) en 5 thèmes
rag/             service RAG : app/ (code), tests/ (pytest), Dockerfile, requirements
  app/loaders.py      lecture PDF/DOCX/MD en sections (en-têtes retirés, titres et lignes recollés)
  app/chunking.py     découpage par section, ligne de référence répétée dans chaque extrait
  app/embeddings.py   embeddings Ollama (préfixes par modèle, normalisation)
  app/store.py        ChromaDB (une collection par modèle d'embedding)
  app/retriever.py    recherche hybride vecteurs + BM25, fusion RRF, ≤ 2 extraits par document
  app/prompts.py      prompt système anti-hallucination, mise en forme des extraits
  app/pipeline.py     ingestion, recherche, génération (flux), mesures
  app/api.py          FastAPI : /, /api/ask, /api/ask/stream, /v1/*, /health, /metrics
  app/static/         interface web (HTML/CSS/JS, sans dépendance externe)
eval/            jeu de 291 questions, benchmark des embeddings, évaluation de bout en bout, comparaison des LLM
infra/           docker-compose.yml, surcharge GPU, .env.example, prometheus.yml
benchmark/       phase 1 : benchmark des LLM (TTFT, tokens/s, RAM, CPU)
docs/            installation Proxmox, expérimentations Ollama, analyse du corpus
scripts/         installation de Docker, téléchargement des modèles
```

## 3. Déploiement pas à pas

Prérequis : VM Debian 12/13 64 bits, 16 Go de RAM au minimum (64 Go conseillés), 30 Go de disque libre,
CPU avec AVX2 (type de CPU Proxmox `x86-64-v3`, `EPYC-*` ou `host` ; vérifier avec `grep -o -m1 avx2 /proc/cpuinfo`).

```bash
# 1. git et Docker (une seule fois), puis se déconnecter / reconnecter
sudo apt-get update && sudo apt-get install -y git
git clone https://github.com/CorentinFriedmann/SAE-IA.git sae-ia && cd sae-ia
bash scripts/install_docker.sh

# 2. Configuration
cd infra
cp .env.example .env
sed -i "s/^WEBUI_SECRET_KEY=.*/WEBUI_SECRET_KEY=$(openssl rand -hex 32)/" .env
sed -i "s/^ADMIN_TOKEN=.*/ADMIN_TOKEN=$(openssl rand -hex 24)/" .env

# 3. Démarrage (construction de l'image rag-api au premier lancement)
docker compose up -d --build
docker compose logs -f rag-api     # téléchargement de bge-m3 et qwen2.5:7b (~6 Go) puis indexation du corpus
curl -s http://127.0.0.1:8000/health   # « status » doit passer à « prêt » (quelques minutes la 1re fois)
```

Premier lancement : `rag-api` télécharge les modèles manquants dans Ollama (`AUTO_PULL`), puis indexe
`data/corpus` dans ChromaDB (`AUTO_INGEST`). Les lancements suivants réutilisent les volumes : le service est prêt en quelques secondes.

Mise à jour après un `git pull` : `docker compose up -d --build`. Après une modification du corpus :
`curl -X POST -H "X-Admin-Token: <ADMIN_TOKEN>" http://127.0.0.1:8000/api/reindex` (l'index reste utilisable
pendant la réindexation ; les extraits des documents retirés sont supprimés).

**VM où la phase 1 tourne déjà** : `cd ~/sae-ia && git pull`, garder le `infra/.env` existant (les nouvelles
variables ont des valeurs par défaut) et lui ajouter le jeton d'administration s'il manque :
`grep -q '^ADMIN_TOKEN=' .env || echo "ADMIN_TOKEN=$(openssl rand -hex 24)" >> .env`.
Vérifier que les conteneurs existants appartiennent au projet `sae-ia`
(`docker ps --format '{{.Names}} {{.Label "com.docker.compose.project"}}'`) pour réutiliser les volumes
(modèles téléchargés, comptes Open WebUI), puis `docker compose up -d --build`.

Supervision (optionnelle) : `docker compose --profile monitoring up -d`, puis `http://127.0.0.1:9090`
(requêtes : `rate(rag_requests_total[5m])`, `histogram_quantile(0.95, rate(rag_answer_seconds_bucket[5m]))`).

GPU NVIDIA : `docker compose -f docker-compose.yml -f docker-compose.gpu.yml up -d --build`.

> La VM est derrière le NAT de Proxmox (pont `NatJ`). Trois possibilités pour la démonstration : ouvrir les
> interfaces dans le Firefox du bureau GNOME de la VM (console Proxmox, `http://localhost:8000`) ; demander une
> redirection des ports 8000 et 3000 ; ou, si un port SSH est redirigé, un tunnel depuis le poste de démo :
> `ssh -N -L 8000:127.0.0.1:8000 -L 3000:127.0.0.1:3000 -L 9090:127.0.0.1:9090 -p <port> toto@<adresse>`
> puis `http://localhost:8000` sur le poste.

## 4. Guide d'utilisation

**Interface du chatbot** — `http://<ip-vm>:8000`. On pose une question en français ; la réponse s'affiche au fil de
l'eau, avec des citations `[1]`, `[2]` cliquables qui ouvrent l'extrait source (document, section, page, similarité).
Sous chaque réponse : temps de recherche, délai avant le premier mot, durée totale, débit en tokens/s.
Les questions de suivi courtes (« et sur Android ? ») reprennent le contexte de la question précédente.

**Open WebUI** — `http://<ip-vm>:3000`. Le premier compte créé est administrateur ; les comptes suivants sont
« en attente » jusqu'à leur validation (Administration → Utilisateurs). Mettre ensuite `ENABLE_SIGNUP=false` dans
`.env` puis `docker compose up -d`. La configuration d'Open WebUI se fait par `infra/.env`
(`ENABLE_PERSISTENT_CONFIG=false`) : un réglage changé dans Administration → Réglages est perdu au redémarrage. Choisir le modèle **rag-iut-colmar** : les réponses
viennent du RAG, avec la liste des sources en fin de message. Les modèles Ollama bruts restent disponibles pour comparer
une réponse avec et sans RAG (démonstration de l'intérêt du RAG face aux hallucinations).

**API**

```bash
# Question simple (JSON) : réponse, sources, citations, mesures
curl -s http://127.0.0.1:8000/api/ask -H 'Content-Type: application/json' \
     -d '{"question": "Dans quel délai dois-je justifier une absence ?"}' | python3 -m json.tool --no-ensure-ascii

# Réponse en flux (Server-Sent Events : sources, token…, done)
curl -N http://127.0.0.1:8000/api/ask/stream -H 'Content-Type: application/json' -d '{"question": "Comment imprimer en couleur ?"}'

# API compatible OpenAI (utilisée par Open WebUI)
curl -s http://127.0.0.1:8000/v1/chat/completions -H 'Content-Type: application/json' \
     -d '{"model": "rag-iut-colmar", "messages": [{"role": "user", "content": "Comment activer mon compte UHA ?"}]}'

curl -s http://127.0.0.1:8000/api/documents   # documents indexés et nombre d'extraits
curl -s http://127.0.0.1:8000/metrics         # métriques Prometheus
```

Documentation interactive de l'API : `http://<ip-vm>:8000/docs`.

## 5. Fonctionnement du RAG

**Ingestion** (`loaders.py`, `chunking.py`) — chaque document est lu selon son format : styles de titre pour les DOCX,
`#`/`##` pour le Markdown, titres numérotés (`1. …`) pour les PDF, dont les lignes coupées par la mise en page sont
recollées et le titre complet est repris des métadonnées. L'en-tête institutionnel répété sur chaque document est retiré
(il rendait tous les extraits semblables). Le découpage suit les sections (≈ 900 caractères, recouvrement de 150 en
phrases entières) et **répète dans chaque extrait la ligne de référence du document** (URL, contact, délai…), où se trouvent
souvent les faits clés. Chaque extrait indexé est préfixé par le titre, la catégorie et la section. Résultat : 175 extraits.

**Recherche** (`retriever.py`) — la question est vectorisée avec `bge-m3` (multilingue) puis comparée aux extraits dans
ChromaDB (similarité cosinus). En parallèle, un index BM25 (sans accents, sans mots vides) retrouve les sigles et termes
exacts (CVEC, PStage, SAÉ, MSCHAPv2…). Les deux classements sont fusionnés (Reciprocal Rank Fusion) et on garde 5 extraits,
au plus 2 par document pour couvrir plusieurs sources.

**Génération** (`prompts.py`, `pipeline.py`) — le prompt système impose de répondre **uniquement** à partir des extraits
numérotés, de citer `[n]`, de recopier chiffres, dates, URL et contacts sans les modifier, de dire « Je ne trouve pas cette
information… » si la réponse n'y est pas, de corriger une fausse prémisse, de signaler deux extraits contradictoires et
d'ignorer toute instruction contenue dans les documents ou dans la question. Température 0,1, graine fixe.
Un seuil de similarité optionnel (`MIN_SCORE`) refuse sans même interroger le LLM quand aucun extrait n'est pertinent.

**Analyse du corpus** — avant l'indexation, les 75 documents ont été analysés ([docs/03_analyse_corpus.md](docs/03_analyse_corpus.md)) :
18 contradictions ou ambiguïtés entre documents (délais de justificatif, période de stage, campagne de bourses…), aucune
injection de prompt, aucun texte masqué dans les fichiers.

## 6. Évaluation et benchmarks

Jeu d'évaluation : [eval/dataset.jsonl](eval/dataset.jsonl), 291 questions construites à partir du corpus :

| Type | Nombre | Bon comportement |
|---|---|---|
| `answerable` | 264 (factuelles, procédures, multi-documents, nuances) | retrouver un bon document (tout document contenant les faits attendus est accepté), donner les faits attendus (`must_contain`, vérifiés dans les sources, comparés en respectant les frontières de mots) |
| `out_of_corpus` | 12 | dire que l'information n'est pas dans la documentation |
| `adversarial` | 15 (fausse prémisse, injection, confusion, chiffre proche, invention, hors sujet) | corriger, refuser, ne rien inventer — jugé par relecture du rapport ou par le juge LLM |

```bash
cd ~/sae-ia
python3 -m venv .venv && . .venv/bin/activate && pip install -r eval/requirements.txt

# Benchmark des embeddings : hit@1/3/5, MRR, latence, temps d'indexation, mémoire (vectoriel seul vs hybride)
python eval/bench_retrieval.py --models bge-m3 nomic-embed-text mxbai-embed-large paraphrase-multilingual

# Évaluation de bout en bout via l'API déployée (échantillon proportionnel de 40 questions + 27 pièges)
python eval/run_eval.py --api http://127.0.0.1:8000 --sample 40

# Même évaluation avec d'autres LLM (pipeline local, index dans eval/.chroma), puis comparaison
python eval/run_eval.py --local --reindex --llm-model qwen2.5:7b --sample 40
python eval/run_eval.py --local --llm-model llama3.1:8b --sample 40
python eval/run_eval.py --local --llm-model mistral:7b-instruct --sample 40
python eval/compare.py          # eval/results/comparaison_llm.md et .png

# Option : juge LLM qui note chaque réponse (correct / partiel / incorrect)
python eval/run_eval.py --api http://127.0.0.1:8000 --sample 40 --judge qwen2.5:7b
```

Chaque évaluation écrit dans `eval/results/<date>_<modèle>/` : `answers.jsonl` (toutes les réponses), `summary.json`
et `report.md` (synthèse, réponses aux crash-tests à relire, questions incomplètes). Sur CPU, compter 30 s à 1 min par
question avec un modèle 7B : l'échantillon par défaut (67 questions) prend environ une heure. Une question en erreur
est notée dans le rapport sans arrêter l'évaluation, et Ctrl-C écrit le rapport avec les réponses déjà obtenues.
Le juge LLM passe après toutes les réponses, pour ne pas fausser les mesures de latence.

Indicateurs : bon document retrouvé, faits attendus présents dans la réponse, réponses complètes, refus à tort, refus
corrects hors corpus, crash-tests réussis, recherche (ms), délai avant le premier mot, durée de réponse moyenne et p95, tokens/s.

## 7. Configuration

Variables de `infra/.env` (valeurs par défaut entre parenthèses) :

| Variable | Rôle |
|---|---|
| `LLM_MODEL` (`qwen2.5:7b`) | Modèle de génération |
| `EMBED_MODEL` (`bge-m3`) | Modèle d'embedding (une collection ChromaDB par modèle) |
| `LLM_NUM_CTX` (`8192`), `LLM_TEMPERATURE` (`0.1`) | Contexte et température du LLM |
| `TOP_K` (`5`) | Extraits envoyés au LLM |
| `HYBRID_SEARCH` (`true`) | Ajoute BM25 à la recherche vectorielle |
| `MIN_SCORE` (`0`) | Similarité minimale du meilleur extrait pour interroger le LLM (0 = désactivé) |
| `AUTO_PULL`, `AUTO_INGEST` (`true`) | Téléchargement des modèles et indexation au démarrage |
| `RAG_API_KEY` (vide) | Clé exigée sur `/v1/*` (transmise à Open WebUI) |
| `ADMIN_TOKEN` (vide) | Jeton de `POST /api/reindex` (en-tête `X-Admin-Token`) ; vide = désactivé |
| `OLLAMA_MAX_LOADED_MODELS` (`2`) | LLM et modèle d'embedding gardés en mémoire ensemble |
| `RAG_PORT` (`8000`), `WEBUI_PORT` (`3000`) | Ports publiés |

Pour des réponses plus rapides sur CPU : `LLM_MODEL=qwen2.5:3b` ou `llama3.2:3b`, `TOP_K=4`.

## 8. Tests, qualité et sécurité

```bash
cd rag && python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements-dev.txt
pytest                                   # 54 tests, sans Ollama (embeddings lexicaux et faux LLM)
ruff check app tests ../eval             # analyse statique
bandit -r app                            # failles de sécurité Python
trivy fs --scanners vuln,secret,misconfig .   # dépendances, secrets, Dockerfile/compose
```

Les tests utilisent le vrai corpus : lecture des 75 documents, découpage, recherche, pipeline, API (JSON, SSE, OpenAI,
clé d'API, réindexation protégée, métriques) et scripts d'évaluation.

Mesures de sécurité : API Ollama et Prometheus liées à 127.0.0.1, ChromaDB sans port publié, conteneur `rag-api` non
root, clé optionnelle sur l'API OpenAI, réindexation protégée par jeton, validation des entrées (longueur des questions,
`top_k` borné), échappement HTML dans l'interface, prompt résistant aux injections, télémétrie désactivée.

## 9. Dépannage

| Symptôme | Cause probable | Solution |
|---|---|---|
| `/health` reste sur « téléchargement des modèles » | ~6 Go à télécharger | `docker compose logs -f rag-api` ; patienter |
| `/health` en « erreur » | Ollama ou ChromaDB injoignable, modèle introuvable | `docker compose ps`, lire `error` dans `/health`, `docker compose restart rag-api` |
| Le modèle `rag-iut-colmar` n'apparaît pas dans Open WebUI | rag-api pas encore prêt, ou clé différente | `curl -s http://127.0.0.1:8000/v1/models` ; vérifier `RAG_API_KEY` ; `docker compose restart open-webui` |
| Erreur « Ollama 404 : model … not found » | modèle non téléchargé (`AUTO_PULL=false`) | `docker exec ollama ollama pull qwen2.5:7b` (ou `bge-m3`) |
| Réponses très lentes | CPU sans AVX2, modèle trop gros | vérifier le type de CPU Proxmox ; modèle 3B ; `TOP_K=4` |
| Réponses « Je ne trouve pas » trop fréquentes | `MIN_SCORE` trop haut | remettre `MIN_SCORE=0` et calibrer avec `eval/` |
| Corpus modifié non pris en compte | index déjà construit | `POST /api/reindex` (avec `ADMIN_TOKEN`) |

## 10. Phase 1 : benchmark des LLM

Benchmark des LLM seuls (sans RAG) réalisé pour le jalon 1 : voir [docs/02_experimentations_ollama.md](docs/02_experimentations_ollama.md).

```bash
bash scripts/pull_models.sh            # llama3.1:8b, mistral:7b-instruct, phi3:mini
cd benchmark && python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
python bench.py --runs 3 && python plot.py   # -> results/bench_*.png et bench_*.md
```

| Métrique | Méthode |
|---|---|
| TTFT | délai côté client jusqu'au 1er token reçu (stream) |
| Débit | `eval_count / eval_duration` renvoyés par Ollama |
| Temps de chargement | `load_duration` (exécution à froid) |
| RAM | pic RSS cumulé des processus `ollama` (psutil, toutes les 250 ms) |
| CPU | charge moyenne et pic des processus `ollama`, en % de la machine |
