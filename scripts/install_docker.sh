#!/usr/bin/env bash
# Installation de Docker Engine + plugin compose sur Debian (dépôt officiel Docker)
set -euo pipefail

sudo apt-get update
sudo apt-get install -y ca-certificates curl git python3 python3-venv python3-pip
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/debian/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] \
https://download.docker.com/linux/debian $(. /etc/os-release && echo "$VERSION_CODENAME") stable" \
  | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
sudo usermod -aG docker "$USER"

docker --version || true
echo ">> Déconnecte-toi / reconnecte-toi pour utiliser docker sans sudo."
