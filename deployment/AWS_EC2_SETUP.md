# AWS EC2 Deployment Guide

This guide walks you through deploying the Emergency Event Tracking application on an AWS EC2 instance.

## Prerequisites

- AWS account with EC2 access
- Domain name pointing to your EC2 instance (e.g., eet.dtm.report)
- SSH key pair for EC2 access

## Step 1: Launch EC2 Instance

1. **Create EC2 Instance:**
   - AMI: Ubuntu 22.04 LTS or 24.04 LTS
   - Instance Type: t3.small or larger (minimum 2GB RAM)
   - Storage: 20GB+ GP3 SSD
   - Security Group Rules:
     - SSH (22): Your IP
     - HTTP (80): 0.0.0.0/0
     - HTTPS (443): 0.0.0.0/0

2. **Connect to Instance:**
   ```bash
   ssh -i your-key.pem ubuntu@your-ec2-ip
   ```

## Step 2: Initial Server Setup

```bash
# Update system packages
sudo apt update && sudo apt upgrade -y

# Install required packages
sudo apt install -y \
    python3.11 \
    python3.11-venv \
    python3-pip \
    nginx \
    git \
    curl \
    build-essential

# Install Node.js 20.x (for Next.js)
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt install -y nodejs

# Verify installations
python3.11 --version
node --version
npm --version
```

## Step 3: Install UV (Python Package Manager)

```bash
# Install UV
curl -LsSf https://astral.sh/uv/install.sh | sh

# Add UV to PATH (add to ~/.bashrc for persistence)
export PATH="$HOME/.local/bin:$PATH"
source ~/.bashrc

# Verify UV installation
uv --version
```

## Step 4: Clone and Setup Application

```bash
# Clone repository
cd ~
git clone https://github.com/your-org/EET.git
cd EET

# Install Python dependencies with UV
uv pip install -r pyproject.toml

# Or install directly
uv pip install fastapi uvicorn pydantic marimo python-multipart

# Build Next.js frontend
cd frontend
npm install
npm run build
cd ..
```

## Step 5: Configure Nginx

```bash
# Copy nginx configuration
sudo cp deployment/nginx.conf /etc/nginx/sites-available/eet

# Create symlink to enable site
sudo ln -s /etc/nginx/sites-available/eet /etc/nginx/sites-enabled/

# Remove default nginx site (optional)
sudo rm /etc/nginx/sites-enabled/default

# Test nginx configuration
sudo nginx -t

# Restart nginx
sudo systemctl restart nginx
sudo systemctl enable nginx
```

## Step 6: Setup Systemd Service

```bash
# Copy systemd service file
sudo cp deployment/eet.service /etc/systemd/system/

# Reload systemd
sudo systemctl daemon-reload

# Start the service
sudo systemctl start eet

# Enable service to start on boot
sudo systemctl enable eet

# Check service status
sudo systemctl status eet

# View logs
sudo journalctl -u eet -f
```

## Step 7: Setup SSL with Let's Encrypt (Optional but Recommended)

```bash
# Install certbot
sudo apt install -y certbot python3-certbot-nginx

# Obtain SSL certificate
sudo certbot --nginx -d eet.dtm.report

# Certbot will automatically configure nginx for HTTPS
# Follow the prompts to complete setup

# Test auto-renewal
sudo certbot renew --dry-run
```

## Step 8: Configure DNS

Point your domain to the EC2 instance:

1. Go to your DNS provider (Route 53, Cloudflare, etc.)
2. Create an A record:
   - **Name:** `eet` (or `@` for root domain)
   - **Type:** A
   - **Value:** Your EC2 public IP
   - **TTL:** 300 (5 minutes)

Wait for DNS propagation (can take 5-60 minutes).

## Step 9: Verify Deployment

1. **Check Landing Page:**
   ```bash
   curl http://eet.dtm.report
   ```
   Or visit in browser: http://eet.dtm.report

2. **Check API:**
   ```bash
   curl http://eet.dtm.report/api/health
   ```
   Or visit: http://eet.dtm.report/api/docs

3. **Check Application:**
   - Landing: http://eet.dtm.report/
   - Add Event: http://eet.dtm.report/add
   - API Docs: http://eet.dtm.report/api/docs
   - Dashboard: http://eet.dtm.report/dashboard

## Step 10: Ongoing Maintenance

### Update Application

```bash
cd ~/EET
git pull
cd frontend && npm install && npm run build && cd ..
sudo systemctl restart eet
```

### View Logs

```bash
# Application logs
sudo journalctl -u eet -f

# Nginx access logs
sudo tail -f /var/log/nginx/eet_access.log

# Nginx error logs
sudo tail -f /var/log/nginx/eet_error.log
```

### Monitor Service

```bash
# Check service status
sudo systemctl status eet

# Restart service
sudo systemctl restart eet

# Stop service
sudo systemctl stop eet

# Start service
sudo systemctl start eet
```

## Troubleshooting

### Service Won't Start

```bash
# Check logs for errors
sudo journalctl -u eet -n 50 --no-pager

# Check if port 8000 is in use
sudo lsof -i :8000

# Test FastAPI directly
cd ~/EET
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Nginx Issues

```bash
# Test nginx configuration
sudo nginx -t

# Check nginx status
sudo systemctl status nginx

# View nginx error log
sudo tail -f /var/log/nginx/error.log
```

### Frontend Not Loading

```bash
# Rebuild frontend
cd ~/EET/frontend
rm -rf .next out node_modules
npm install
npm run build
cd ..
sudo systemctl restart eet
```

### Cannot Connect to Server

1. Check security group rules in AWS console
2. Verify nginx is running: `sudo systemctl status nginx`
3. Verify eet service is running: `sudo systemctl status eet`
4. Check DNS propagation: `dig eet.dtm.report`

## Security Best Practices

1. **Firewall:**
   ```bash
   sudo ufw allow 22/tcp
   sudo ufw allow 80/tcp
   sudo ufw allow 443/tcp
   sudo ufw enable
   ```

2. **Regular Updates:**
   ```bash
   sudo apt update && sudo apt upgrade -y
   ```

3. **Monitoring:**
   - Set up CloudWatch for EC2 monitoring
   - Configure log aggregation
   - Set up alerts for service failures

4. **Backups:**
   - Regular EC2 snapshots
   - Database backups (when implemented)
   - Configuration backups

## Cost Optimization

- Use t3.small or t3.medium for production
- Enable detailed monitoring only if needed
- Use Reserved Instances for long-term deployments
- Set up billing alerts in AWS

## Support

For issues or questions:
- Check application logs: `sudo journalctl -u eet -f`
- Review nginx logs: `sudo tail -f /var/log/nginx/eet_error.log`
- Open an issue on GitHub
