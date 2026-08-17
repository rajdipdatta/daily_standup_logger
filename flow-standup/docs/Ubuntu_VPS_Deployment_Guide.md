# Flow Standup Deployment Guide (Ubuntu VPS, No Docker)

This guide deploys:
- **Backend**: FastAPI on port 3000 (systemd service)
- **Frontend**: TanStack Start SSR server on port 3001 (systemd service)  
- **Proxy**: Nginx reverse proxy on port 80/443
- **Database**: SQLite (bundled with backend)
- **HTTPS**: Let's Encrypt certificates

## 1. Assumptions

- Ubuntu 22.04 or 24.04 VPS
- Domain name pointing to your VPS IP (example: app.yourdomain.com)
- Node.js 18+ (for TanStack Start SSR server)
- You deploy from repository root: frontend in `.`, backend in `backend/`

## 2. Install system dependencies

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y git curl nginx python3 python3-venv python3-pip nodejs npm
```

Verify versions:

```bash
node --version     # 18.0.0+
npm --version      # 9.0.0+
python3 --version  # 3.10+
```

## 3. Clone project

```bash
cd /opt
sudo git clone https://github.com/dev17-bitl/flow-standup.git
sudo chown -R $USER:$USER /opt/flow-standup
cd /opt/flow-standup
```

## 4. Backend setup (FastAPI)

### 4.1 Create virtual environment and install requirements

```bash
cd /opt/flow-standup/backend
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 4.2 Configure environment

Create backend/.env:

```bash
cat > /opt/flow-standup/backend/.env << 'EOF'
ENV="production"
DEBUG=false
API_V1_STR="/api/v1"
DATABASE_URL="file:./dev.db"
JWT_SECRET_KEY="CHANGE_THIS_TO_A_LONG_RANDOM_SECRET"
JWT_ALGORITHM="HS256"
JWT_EXPIRATION_HOURS=24
RESET_TOKEN_EXPIRATION_HOURS=24
EDIT_WINDOW_HOURS=2
CORS_ORIGINS=["https://app.yourdomain.com"]
EOF
```

Notes:
- Use a strong JWT secret.
- If your frontend domain is different, update CORS_ORIGINS accordingly.

### 4.3 Initialize database and Prisma client

```bash
cd /opt/flow-standup/backend
source venv/bin/activate
prisma generate
prisma migrate deploy
python seed.py
```

This seeds initial users into the same SQLite DB used by the backend service.

Default login credentials after seeding:
- admin@dsl.app / nopass
- priya@dsl.app / password
- devon@dsl.app / password

If this is your first deployment and no migrations are applied yet, you can use:

```bash
prisma migrate dev --name init
```

### 4.4 Create systemd service for backend

Create /etc/systemd/system/flow-standup-backend.service:

```bash
sudo tee /etc/systemd/system/flow-standup-backend.service > /dev/null << 'EOF'
[Unit]
Description=Flow Standup FastAPI Backend
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/opt/flow-standup/backend
Environment="PATH=/opt/flow-standup/backend/venv/bin"
ExecStart=/opt/flow-standup/backend/venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 3000
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF
```

Set permissions and start service:

```bash
sudo chown -R www-data:www-data /opt/flow-standup/backend
sudo systemctl daemon-reload
sudo systemctl enable flow-standup-backend
sudo systemctl start flow-standup-backend
sudo systemctl status flow-standup-backend --no-pager
```

Backend logs:

```bash
sudo journalctl -u flow-standup-backend -f
```

## 5. Frontend setup (TanStack Start SSR)

### 5.1 Install dependencies

```bash
cd /opt/flow-standup
npm ci
```

### 5.2 Configure frontend environment

```bash
cat > /opt/flow-standup/.env.production << 'EOF'
VITE_API_URL="https://app.yourdomain.com/api/v1"
EOF
```

### 5.3 Build frontend

```bash
cd /opt/flow-standup
npm run build
```

Verify the build produced the server bundle:

```bash
ls /opt/flow-standup/dist/server/index.mjs
# Should exist without error
```

### 5.4 Create frontend systemd service

```bash
sudo tee /etc/systemd/system/flow-standup-frontend.service > /dev/null << 'EOF'
[Unit]
Description=Flow Standup Frontend (TanStack Start SSR)
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/opt/flow-standup/dist/server
ExecStart=/usr/bin/node /opt/flow-standup/dist/server/index.mjs
Environment="PORT=3001"
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF
```

Enable and start:

```bash
sudo chown -R www-data:www-data /opt/flow-standup/dist
sudo systemctl daemon-reload
sudo systemctl enable flow-standup-frontend
sudo systemctl start flow-standup-frontend
sudo systemctl status flow-standup-frontend --no-pager
```

Check logs:

```bash
sudo journalctl -u flow-standup-frontend -f
```

## 6. Nginx reverse proxy configuration

Create site config:

```bash
sudo tee /etc/nginx/sites-available/flow-standup > /dev/null << 'EOF'
server {
    listen 80;
    server_name app.yourdomain.com;

    location / {
        # Proxy to frontend SSR server on port 3001
        proxy_pass http://127.0.0.1:3001;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /api/ {
        # Proxy backend API on port 3000
        proxy_pass http://127.0.0.1:3000;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
EOF
```

Enable site:

```bash
sudo ln -s /etc/nginx/sites-available/flow-standup /etc/nginx/sites-enabled/flow-standup
sudo nginx -t
sudo systemctl restart nginx
```

Optional: Enable firewall

```bash
sudo ufw allow OpenSSH
sudo ufw allow 'Nginx Full'
sudo ufw enable
```

## 7. Enable HTTPS (Let's Encrypt)

Install certbot:

```bash
sudo apt install -y certbot python3-certbot-nginx
```

Request certificate and auto-configure Nginx:

```bash
sudo certbot --nginx -d app.yourdomain.com
```

Check renewal timer:

```bash
systemctl status certbot.timer --no-pager
```

## 8. Deployment verification

Check all services:

```bash
sudo systemctl status flow-standup-backend --no-pager
sudo systemctl status flow-standup-frontend --no-pager
sudo systemctl status nginx --no-pager
```

Verify ports:

```bash
sudo netstat -tulpn | grep -E ':3000|:3001|:80|:443'
```

Expected:
- 3000: Backend (127.0.0.1)
- 3001: Frontend (127.0.0.1)
- 80, 443: Nginx (0.0.0.0)

Test in browser:
- https://app.yourdomain.com (frontend via Nginx)
- https://app.yourdomain.com/api/v1/auth/me (backend API via Nginx)

## 9. Update workflow for future releases

```bash
cd /opt/flow-standup
git pull origin main

# Update backend
cd /opt/flow-standup/backend
source venv/bin/activate
pip install -r requirements.txt
prisma generate
prisma migrate deploy
python seed.py
sudo systemctl restart flow-standup-backend

# Update frontend
cd /opt/flow-standup
npm ci
npm run build
sudo chown -R www-data:www-data /opt/flow-standup/dist
sudo systemctl restart flow-standup-frontend
```

## 10. Troubleshooting

### Frontend returns 503 or connection refused

```bash
sudo systemctl status flow-standup-frontend --no-pager
sudo journalctl -u flow-standup-frontend -n 50 --no-pager
sudo netstat -tulpn | grep 3001
```

### Backend returns 502 Bad Gateway

```bash
sudo systemctl status flow-standup-backend --no-pager
sudo journalctl -u flow-standup-backend -n 50 --no-pager
sudo netstat -tulpn | grep 3000
```

### CORS or API errors

- Verify CORS_ORIGINS in backend/.env matches your domain
- Rebuild frontend: `npm run build`
- Restart both services: `sudo systemctl restart flow-standup-frontend flow-standup-backend`

### Nginx configuration errors

```bash
sudo nginx -t
sudo systemctl reload nginx
```

### SSL certificate issues

```bash
sudo certbot renew --dry-run
sudo systemctl restart nginx
```
