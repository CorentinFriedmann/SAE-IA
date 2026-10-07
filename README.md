# SAE IA – Chatbot RAG souverain

Chatbot RAG basé sur des LLM locaux (Ollama) pour répondre aux questions sur les documents de l'établissement.
Voir [NOTES_PROJET.md](NOTES_PROJET.md) pour le cahier des charges.

## Arborescence
```
infra/        docker-compose (Ollama + Open WebUI), surcharge GPU, .env.example
scripts/      installation Docker (Debian), téléchargement des modèles
benchmark/    bench.py (mesures), plot.py (graphiques), results/
```

## Environnement cible
VM Proxmox – Debian 64 bits – 64 Go RAM – 300 Go disque – **CPU uniquement**.

> Proxmox : régler le type de CPU de la VM sur **`host`** (Matériel → Processeurs) pour exposer
> les instructions AVX2/AVX-512 à Ollama. Avec le type par défaut (`kvm64`/`x86-64-v2`), l'inférence est bien plus lente.
> Vérification dans la VM : `grep -o -m1 'avx2' /proc/cpuinfo`

## Phase 1 – Déploiement pas à pas

### 1. Docker
```bash
git clone <url-du-depot> sae-ia && cd sae-ia
bash scripts/install_docker.sh
# se déconnecter / reconnecter
```

### 2. Ollama + Open WebUI
```bash
cd infra
cp .env.example .env
sed -i "s/^WEBUI_SECRET_KEY=.*/WEBUI_SECRET_KEY=$(openssl rand -hex 32)/" .env
docker compose up -d
docker compose ps          # les 2 services doivent être "healthy"
docker exec ollama ollama -v
```
Open WebUI : `http://<ip-vm>:3000` → le 1er compte créé est administrateur, puis mettre `ENABLE_SIGNUP=false` et `docker compose up -d`.

Sur un hôte NVIDIA : `docker compose -f docker-compose.yml -f docker-compose.gpu.yml up -d`.

### 3. Modèles
```bash
bash scripts/pull_models.sh            # llama3.1:8b, mistral:7b-instruct, phi3:mini
bash scripts/pull_models.sh qwen2.5:7b # modèle supplémentaire
```

### 4. Benchmark
```bash
cd benchmark
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python bench.py --runs 3
python plot.py                          # -> results/bench_*.png et bench_*.md
```
Mesures effectuées par modèle (3 prompts, 1 exécution à froid puis N à chaud, temperature 0) :

| Métrique | Méthode |
|---|---|
| TTFT | délai côté client jusqu'au 1er token reçu (stream) |
| Débit | `eval_count / eval_duration` renvoyés par Ollama |
| Temps de chargement | `load_duration` (exécution à froid) |
| RAM | pic RSS cumulé des processus `ollama` (psutil, toutes les 250 ms) |
| CPU | charge moyenne et pic des processus `ollama`, en % de la machine |
