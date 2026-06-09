#!/bin/bash
# setup_server.sh — Pregătire server de producție (Ubuntu 22.04 / 24.04)
# Rulează o singură dată pe serverul nou ca root sau cu sudo

set -euo pipefail

echo "=== Fleetly — Server Setup ==="

# 1. Update sistem
apt-get update && apt-get upgrade -y

# 2. Instalare Docker
curl -fsSL https://get.docker.com | sh
systemctl enable docker
systemctl start docker

# 3. Adăugare utilizator deploy (non-root)
if ! id "deploy" &>/dev/null; then
    useradd -m -s /bin/bash deploy
    usermod -aG docker deploy
    echo "Utilizator 'deploy' creat și adăugat la grupul docker"
fi

# 4. Creare director aplicație
mkdir -p /opt/fleetly
chown deploy:deploy /opt/fleetly

# 5. Creare director backup-uri
mkdir -p /opt/fleetly/backups
chown deploy:deploy /opt/fleetly/backups

# 6. UFW Firewall — permite numai SSH, HTTP, HTTPS
ufw --force reset
ufw default deny incoming
ufw default allow outgoing
ufw allow ssh
ufw allow 80/tcp
ufw allow 443/tcp
ufw --force enable

echo ""
echo "=== Setup complet! ==="
echo ""
echo "Pași următori:"
echo "1. Copiază fișierele pe server: scp docker-compose.prod.yml infra/ .env deploy@SERVER:/opt/fleetly/"
echo "2. Adaugă cheile SSH pentru GitHub Actions în secrets"
echo "3. Setează variabilele de mediu în .env pe server"
echo "4. Primul deploy manual: cd /opt/fleetly && docker compose -f docker-compose.prod.yml up -d"
