# Documentation d'installation – Socle Proxmox / Debian / Docker / Ollama

> SAE IA – Chatbot RAG souverain · Binôme : `<Nom 1>`, `<Nom 2>` · Version 1 – `<date>`

## 1. Objectif
Mettre en place une VM Debian sur l'hyperviseur Proxmox de l'IUT pour héberger le moteur d'inférence
**Ollama** et l'interface **Open WebUI**, conteneurisés avec Docker, sans GPU.

## 2. Architecture cible
```
 Poste étudiant ──SSH / HTTP──►  Proxmox (10.252.3.200)
                                   └── VM 714 « SAE-IA » – Debian 64 bits
                                         └── Docker Engine
                                               ├── ollama      :11434  (API, locale à la VM)
                                               └── open-webui  :3000   (interface web)
                                         Volumes : ollama_data (modèles), webui_data (comptes, historiques)
```

## 3. Ressources de la VM
| Paramètre Proxmox | Valeur | Justification |
|---|---|---|
| VMID / Nom | 714 / SAE-IA | – |
| OS | Debian `<12 / 13>` 64 bits | Distribution stable, supportée par Docker |
| CPU (sockets × cœurs) | `<à compléter>` | L'inférence CPU dépend directement du nombre de cœurs |
| Type de CPU | `<x86-64-v3 / host>` | Exposer AVX2 à la VM (forte accélération de l'inférence) |
| RAM | 64 Go | Modèles 7-8B (~5 Go chacun) + marge pour le RAG |
| Disque | 300 Go | Modèles (~5 Go chacun), images Docker, base vectorielle |
| BIOS | `<SeaBIOS / OVMF>` | Doit correspondre au mode d'installation de Debian |
| Réseau | `<vmbr0, IP 10.252.x.x>` | – |

*Capture à insérer : onglet « Matériel » de la VM.*

## 4. Procédure d'installation

### 4.1 Création de la VM et installation de Debian
1. Proxmox → *Créer VM* : nom, ISO Debian, disque, CPU, RAM (voir tableau ci-dessus).
2. Installation de Debian 13 avec le bureau GNOME (navigateur Firefox utile pour la démo derrière le NAT) + **serveur SSH**.
3. Création d'un utilisateur `<user>`, ajouté au groupe `sudo`.

### 4.2 Accès SSH par clé
```bash
# sur le poste
ssh-keygen -t ed25519 -f ~/.ssh/sae_ia
ssh-copy-id -i ~/.ssh/sae_ia.pub <user>@<ip-vm>
```

### 4.3 Vérification du support AVX
```bash
grep -o -m1 -E 'avx2|avx512f' /proc/cpuinfo
nproc && free -h
```
Résultat : `<à compléter>`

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
`http://<ip-vm>:3000` → création du compte administrateur → `ENABLE_SIGNUP=false`.
*Capture à insérer.*

## 5. Problèmes rencontrés et solutions
| Problème | Cause | Solution |
|---|---|---|
| VM bloquée sur « Booting from Hard Disk… » | `<cause identifiée : type CPU / BIOS-UEFI / disque vide / ordre de boot>` | `<solution appliquée>` |
| `<…>` | | |

## 6. Vérifications finales
- [ ] `docker compose ps` : les 2 services sont `healthy`
- [ ] `curl http://127.0.0.1:11434/api/tags` renvoie la liste des modèles
- [ ] Open WebUI accessible et un modèle répond à une question
- [ ] Redémarrage de la VM → les services et les modèles sont toujours là
