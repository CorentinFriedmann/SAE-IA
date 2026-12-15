# Documentation d'installation – Socle Proxmox / Debian / Docker / Ollama

> SAE IA – Chatbot RAG souverain · Binôme : FRIEDMANN Corentin, GARNIER Jonathan · Version 1 – octobre 2026, mise à jour le 14 décembre 2026

## 1. Objectif
Mettre en place une VM Debian sur l'hyperviseur Proxmox de l'IUT pour héberger le moteur d'inférence
**Ollama** et l'interface **Open WebUI**, conteneurisés avec Docker, sans GPU.

## 2. Architecture cible
```
 Poste étudiant ──SSH / HTTP──►  Proxmox VE 9.1.6 (https://10.253.3.200:8006, node pve2, pool IA_4)
                                   └── VM 714 « SAE-IA » – Debian 13 64 bits
                                         └── Docker Engine
                                               ├── ollama      :11434  (API, locale à la VM)
                                               └── open-webui  :3000   (interface web)
                                         Volumes : ollama_data (modèles), webui_data (comptes, historiques)
```

## 3. Ressources de la VM
| Paramètre Proxmox | Valeur | Justification |
|---|---|---|
| VMID / Nom | 714 / SAE-IA | – |
| OS | Debian 13 (trixie) 64 bits, noyau 6.12 | Distribution stable, supportée par Docker |
| CPU (sockets × cœurs) | 1 × 16 (16 vCPU) | L'inférence CPU dépend directement du nombre de cœurs |
| Type de CPU | `EPYC-Milan-v3` (AVX2 et FMA exposés, pas d'AVX-512) | Exposer AVX2 à la VM (forte accélération de l'inférence) |
| RAM | 64 Go | Modèles 7-8B (~5 Go chacun) + marge pour le RAG |
| Disque | 300 Go | Modèles (~5 Go chacun), images Docker, base vectorielle |
| BIOS | SeaBIOS (machine i440fx) | Doit correspondre au mode d'installation de Debian |
| Réseau | pont NAT `NatJ`, IP 192.168.252.9/24 par DHCP (192.168.252.3 en octobre), passerelle 192.168.252.1 | Internet sortant ; VM non joignable de l'extérieur sans redirection de port |

*Capture à insérer : onglet « Matériel » de la VM.*

## 4. Procédure d'installation

### 4.1 Création de la VM et installation de Debian
1. Proxmox → *Créer VM* : nom, ISO Debian, disque, CPU, RAM (voir tableau ci-dessus).
2. Installation de Debian 13 avec le bureau GNOME (navigateur Firefox utile pour la démo derrière le NAT) + **serveur SSH**.
3. Création d'un utilisateur `toto`, ajouté au groupe `sudo` (puis au groupe `docker` par `scripts/install_docker.sh`).

### 4.2 Accès SSH par clé
```bash
# sur le poste
ssh-keygen -t ed25519 -f ~/.ssh/sae_ia
ssh-copy-id -i ~/.ssh/sae_ia.pub toto@192.168.252.9   # depuis le réseau NatJ, ou via une redirection de port
```

### 4.3 Vérification du support AVX
```bash
grep -o -m1 -E 'avx2|avx512f' /proc/cpuinfo
nproc && free -h
```
Résultat : `avx2` présent (pas d'`avx512f`), `nproc` = 16, 62 Gi de RAM visibles (64 Go alloués).

### 4.4 Installation de Docker
```bash
bash scripts/install_docker.sh
docker --version && docker compose version
```

### 4.5 Déploiement d'Ollama et Open WebUI
```bash
cd infra && cp .env.example .env
sed -i "s/^WEBUI_SECRET_KEY=.*/WEBUI_SECRET_KEY=$(openssl rand -hex 32)/" .env
docker compose up -d
docker compose ps
docker exec ollama ollama -v
```
Choix de configuration (`docker-compose.yml`) :
- **Volumes nommés** pour garder les modèles et les comptes après redémarrage
- **`restart: unless-stopped`** + **healthchecks** ; Open WebUI ne démarre qu'une fois Ollama « healthy »
- **API Ollama liée à 127.0.0.1** : non exposée sur le réseau (confidentialité)
- **Limite mémoire** de 48 Go pour Ollama, rotation des journaux, télémétrie désactivée
- Surcharge `docker-compose.gpu.yml` pour un hôte NVIDIA (non utilisée ici)

### 4.6 Téléchargement des modèles
```bash
bash scripts/pull_models.sh
docker exec ollama ollama list
```

### 4.7 Première connexion à Open WebUI
`http://localhost:3000` dans le Firefox de la VM (ou `http://192.168.252.9:3000` depuis le réseau NatJ) → création du compte administrateur → `ENABLE_SIGNUP=false`.
*Capture à insérer.*

## 5. Problèmes rencontrés et solutions
| Problème | Cause | Solution |
|---|---|---|
| VM bloquée sur « Booting from Hard Disk… » | `<cause identifiée : type CPU / BIOS-UEFI / disque vide / ordre de boot>` | `<solution appliquée>` |
| `docker: permission denied` juste après l'installation | Groupe `docker` ajouté pendant la session en cours | Se déconnecter / reconnecter (ou `newgrp docker`) |
| `docker compose up` refuse de créer `ollama` / `open-webui` | Conteneurs du même nom lancés à la main (`docker run`) lors des essais | `docker rm` de ces conteneurs (sans `-v` : volumes conservés), puis `docker compose up -d` |
| L'adresse de la VM change | IP attribuée par DHCP sur le pont NAT | Relever l'IP avec `ip -4 a` avant la démonstration |

## 6. Vérifications finales
- [x] `docker compose ps` : les services sont `running` / `healthy`
- [x] `curl http://127.0.0.1:11434/api/tags` renvoie la liste des modèles
- [ ] Open WebUI accessible et un modèle répond à une question
- [x] Redémarrage de la VM → les services et les modèles sont toujours là (modèles téléchargés en octobre retrouvés en décembre)
