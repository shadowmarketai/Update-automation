# N8N Manager 🚀

**One-click n8n management tool for Hostinger VPS**

Built for **SHADOW MARKET** by Kumaran

---

## 📋 Server Details

| Property | Value |
|----------|-------|
| **Server IP** | `213.210.21.253` |
| **N8N URL** | https://n8n.srv935969.hstgr.cloud |
| **SSH User** | `root` |
| **Setup** | Docker Compose + Traefik (SSL) |

---

## 📁 File Structure

```
D:\SHADOW MARKET\automation-scripts\
├── n8n_manager.py      # Main management script
├── n8n_manager.bat     # Windows double-click runner
├── requirements.txt    # Python dependencies
├── README.md           # This file
├── n8n_backups/        # Workflow backups (auto-created)
└── .vscode/
    ├── tasks.json      # VS Code task shortcuts
    └── launch.json     # Debug configurations
```

---

## ⚡ Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the Manager
```bash
python n8n_manager.py
```

Or double-click `n8n_manager.bat`

---

## 🎮 Usage

### Interactive Menu
```bash
python n8n_manager.py
```

### Command Line Options
```bash
python n8n_manager.py --status    # Check n8n status & version
python n8n_manager.py --update    # Update n8n to latest
python n8n_manager.py --backup    # Backup all workflows
python n8n_manager.py --logs      # View container logs
python n8n_manager.py --restart   # Restart all services
```

---

## 🖥️ VS Code Integration

### Run Tasks (Recommended)
1. Open folder in VS Code
2. Press `Ctrl+Shift+P` → "Run Task"
3. Select:
   - 🚀 **N8N: Interactive Menu**
   - 📊 **N8N: Check Status**
   - 🔄 **N8N: Update Now**
   - 💾 **N8N: Backup Workflows**
   - 📋 **N8N: View Logs**
   - 🔁 **N8N: Restart Services**

### Debug Mode
1. Press `F5` or go to Run & Debug
2. Select a configuration
3. Click play button

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| ✅ Status Check | Shows current vs latest n8n version |
| ✅ One-Click Update | Pulls latest, updates config, restarts |
| ✅ Auto Backup | Exports workflows before updating |
| ✅ View Logs | See n8n container logs |
| ✅ Restart Services | Restart Traefik + n8n |
| ✅ VS Code Integration | Run directly from VS Code |
| ✅ Rich Terminal UI | Beautiful colored output |

---

## 🔧 What the Updater Does

When you run an update, the script:

1. **Backs up workflows** locally to `n8n_backups/`
2. **Backs up docker-compose.yml** on server
3. **Updates docker-compose.yml** with optimized settings:
   - Latest n8n image
   - `N8N_TRUST_PROXY=true` (for Traefik)
   - `DB_SQLITE_POOL_SIZE=4` (performance)
4. **Pulls latest Docker images**
5. **Restarts services** with zero downtime config
6. **Verifies** everything is running

---

## 🛠️ Server Configuration

Your n8n runs with:
- **Traefik** - Reverse proxy with auto SSL (Let's Encrypt)
- **Docker Compose** - Container orchestration
- **SQLite** - Database (stored in Docker volume)

### Environment Variables (on server `/root/.env`)
```env
DOMAIN_NAME=srv935969.hstgr.cloud
SUBDOMAIN=n8n
GENERIC_TIMEZONE=Europe/Berlin
SSL_EMAIL=user@srv935969.hstgr.cloud
```

---

## 🔐 Security Note

SSH credentials are stored in `n8n_manager.py`. For better security:
- Change your VPS password periodically
- Consider using SSH keys instead

---

## 🆘 Troubleshooting

### Can't Connect
- Check if VPS is running in Hostinger dashboard
- Verify SSH credentials

### Site Not Reachable
- Run: `python n8n_manager.py --restart`
- Check logs: `python n8n_manager.py --logs`

### Update Failed
- Backups are saved in `n8n_backups/`
- Server backup at `/root/docker-compose.yml.backup`

---

## 📞 Support

**SHADOW MARKET** - Digital Marketing & AI Automation Agency

---

*Last updated: November 2025*
