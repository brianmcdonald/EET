#!/bin/bash
set -e

echo "========================================="
echo "EET Backend EC2 Setup Script"
echo "========================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Get email for SSL certificate
read -p "Enter your email for SSL certificate: " EMAIL

echo ""
echo -e "${BLUE}Step 1/6: Updating system...${NC}"
sudo apt update && sudo apt upgrade -y

echo ""
echo -e "${BLUE}Step 2/6: Installing dependencies...${NC}"
sudo apt install -y software-properties-common curl git nginx certbot python3-certbot-nginx

echo ""
echo -e "${BLUE}Step 3/6: Installing Python 3.13...${NC}"
sudo add-apt-repository -y ppa:deadsnakes/ppa
sudo apt update
sudo apt install -y python3.13 python3.13-venv

echo ""
echo -e "${BLUE}Step 4/6: Installing Pixi...${NC}"
curl -fsSL https://pixi.sh/install.sh | bash
export PATH="$HOME/.pixi/bin:$PATH"

echo ""
echo -e "${BLUE}Step 5/6: Cloning repository and installing backend...${NC}"
cd ~
git clone https://github.com/brianmcdonald/EET.git
cd EET/backend
~/.pixi/bin/pixi install

echo ""
echo -e "${BLUE}Step 6/6: Configuring services...${NC}"

# Create systemd service
sudo tee /etc/systemd/system/eet-backend.service > /dev/null <<'EOF'
[Unit]
Description=EET Backend API
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/EET/backend
Environment="PATH=/home/ubuntu/.pixi/bin:/usr/local/bin:/usr/bin:/bin"
ExecStart=/home/ubuntu/.pixi/bin/pixi run uvicorn main:app --host 127.0.0.1 --port 8000
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Start backend
sudo systemctl daemon-reload
sudo systemctl enable eet-backend
sudo systemctl start eet-backend

# Configure nginx
sudo tee /etc/nginx/sites-available/eet-backend > /dev/null <<'EOF'
server {
    listen 80;
    server_name eet-backend.dtm.report;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
EOF

# Enable nginx
sudo ln -sf /etc/nginx/sites-available/eet-backend /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t
sudo systemctl restart nginx

# Get SSL certificate
echo ""
echo -e "${BLUE}Getting SSL certificate...${NC}"
sudo certbot --nginx -d eet-backend.dtm.report --non-interactive --agree-tos -m "$EMAIL"

# Enable auto-renewal
sudo systemctl enable certbot.timer

echo ""
echo -e "${GREEN}=========================================${NC}"
echo -e "${GREEN}✓ Installation Complete!${NC}"
echo -e "${GREEN}=========================================${NC}"
echo ""
echo "Your backend is now running at:"
echo "  https://eet-backend.dtm.report"
echo ""
echo "Useful commands:"
echo "  sudo systemctl status eet-backend  # Check status"
echo "  sudo journalctl -u eet-backend -f # View logs"
echo "  sudo systemctl restart eet-backend # Restart"
echo ""
echo "To update the backend:"
echo "  cd ~/EET && git pull && sudo systemctl restart eet-backend"
echo ""
