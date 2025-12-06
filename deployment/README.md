# Simple EC2 Deployment Guide

## Prerequisites (5 minutes)

1. **Launch EC2 Instance:**
   - Go to AWS EC2 Console → Launch Instance
   - Name: `eet-backend`
   - AMI: **Ubuntu Server 22.04 LTS**
   - Instance type: **t2.micro** (free tier)
   - Create or select a key pair (download the .pem file)
   - Security Group: Allow ports **22** (SSH), **80** (HTTP), **443** (HTTPS)
   - Launch!

2. **Get Elastic IP:**
   - EC2 Console → Elastic IPs → Allocate Elastic IP
   - Actions → Associate → Select your `eet-backend` instance
   - **Copy the Elastic IP address**

3. **Configure DNS:**
   - Go to your DNS provider for `dtm.report`
   - Add A record:
     ```
     Type: A
     Name: eet-backend
     Value: YOUR_ELASTIC_IP
     ```
   - Wait 5-10 minutes for DNS to propagate

## Installation (One Command!)

1. **SSH into EC2:**
   ```bash
   ssh -i ~/Downloads/your-key.pem ubuntu@YOUR_ELASTIC_IP
   ```

2. **Run the setup script:**
   ```bash
   curl -fsSL https://raw.githubusercontent.com/brianmcdonald/EET/main/deployment/setup-ec2.sh | bash
   ```

3. **Enter your email** when prompted (for SSL certificate)

4. **Done!** Visit `https://eet-backend.dtm.report/docs`

## That's It!

The script automatically:
- ✓ Installs all dependencies
- ✓ Clones your repository
- ✓ Sets up the backend service
- ✓ Configures nginx reverse proxy
- ✓ Gets SSL certificate from Let's Encrypt
- ✓ Enables auto-restart on boot

## Useful Commands

```bash
# View logs
sudo journalctl -u eet-backend -f

# Restart backend
sudo systemctl restart eet-backend

# Update to latest code
cd ~/EET && git pull && sudo systemctl restart eet-backend
```

## Troubleshooting

**If SSL fails:** DNS might not have propagated yet. Wait 10 minutes and run:
```bash
sudo certbot --nginx -d eet-backend.dtm.report
```

**Check if backend is running:**
```bash
sudo systemctl status eet-backend
curl http://localhost:8000/docs
```
