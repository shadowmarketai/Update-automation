"""
N8N Manager for Hostinger VPS
=============================
Author: SHADOW MARKET
Server: srv935969.hstgr.cloud (213.210.21.253)

Complete n8n management tool:
- Check status & version
- Update n8n to latest
- Backup workflows
- Fix common issues

Usage:
    python n8n_manager.py              # Interactive menu
    python n8n_manager.py --status     # Check status
    python n8n_manager.py --update     # Update n8n
    python n8n_manager.py --backup     # Backup workflows
"""

import paramiko
import time
import sys
import os
import requests
from datetime import datetime
from getpass import getpass

try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False

# ============== CONFIGURATION ==============
CONFIG = {
    "host": "213.210.21.253",
    "port": 22,
    "username": "root",
    "password": "Mkumaran@2931",
    "n8n_url": "https://n8n.srv935969.hstgr.cloud",
    "backup_dir": "D:\\SHADOW MARKET\\automation-scripts\\n8n_backups"
}

# Docker Compose template with all fixes applied
DOCKER_COMPOSE_TEMPLATE = '''version: "3.7"

services:
  traefik:
    image: "traefik:latest"
    restart: always
    command:
      - "--api=true"
      - "--api.insecure=true"
      - "--providers.docker=true"
      - "--providers.docker.exposedbydefault=false"
      - "--entrypoints.web.address=:80"
      - "--entrypoints.web.http.redirections.entryPoint.to=websecure"
      - "--entrypoints.web.http.redirections.entrypoint.scheme=https"
      - "--entrypoints.websecure.address=:443"
      - "--certificatesresolvers.mytlschallenge.acme.tlschallenge=true"
      - "--certificatesresolvers.mytlschallenge.acme.email=${SSL_EMAIL}"
      - "--certificatesresolvers.mytlschallenge.acme.storage=/letsencrypt/acme.json"
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - traefik_data:/letsencrypt
      - /var/run/docker.sock:/var/run/docker.sock:ro

  n8n:
    image: docker.n8n.io/n8nio/n8n:latest
    restart: always
    ports:
      - "127.0.0.1:5678:5678"
    labels:
      - traefik.enable=true
      - traefik.http.routers.n8n.rule=Host(`${SUBDOMAIN}.${DOMAIN_NAME}`)
      - traefik.http.routers.n8n.tls=true
      - traefik.http.routers.n8n.entrypoints=web,websecure
      - traefik.http.routers.n8n.tls.certresolver=mytlschallenge
      - traefik.http.middlewares.n8n.headers.SSLRedirect=true
      - traefik.http.middlewares.n8n.headers.STSSeconds=315360000
      - traefik.http.middlewares.n8n.headers.browserXSSFilter=true
      - traefik.http.middlewares.n8n.headers.contentTypeNosniff=true
      - traefik.http.middlewares.n8n.headers.forceSTSHeader=true
      - traefik.http.middlewares.n8n.headers.SSLHost=${DOMAIN_NAME}
      - traefik.http.middlewares.n8n.headers.STSIncludeSubdomains=true
      - traefik.http.middlewares.n8n.headers.STSPreload=true
      - traefik.http.routers.n8n.middlewares=n8n@docker
    environment:
      - N8N_HOST=${SUBDOMAIN}.${DOMAIN_NAME}
      - N8N_PORT=5678
      - N8N_PROTOCOL=https
      - NODE_ENV=production
      - WEBHOOK_URL=https://${SUBDOMAIN}.${DOMAIN_NAME}/
      - GENERIC_TIMEZONE=${GENERIC_TIMEZONE}
      - N8N_TRUST_PROXY=true
      - DB_SQLITE_POOL_SIZE=4
    volumes:
      - n8n_data:/home/node/.n8n
      - /local-files:/files

volumes:
  traefik_data:
    external: true
  n8n_data:
    external: true
'''


class N8NManager:
    def __init__(self):
        self.console = Console() if RICH_AVAILABLE else None
        self.ssh = None
        self.connected = False
    
    def print_banner(self):
        banner = """
╔═══════════════════════════════════════════════════════════╗
║            🚀 N8N MANAGER - SHADOW MARKET 🚀              ║
║                  Hostinger VPS Edition                    ║
╚═══════════════════════════════════════════════════════════╝
        """
        if RICH_AVAILABLE:
            self.console.print(Panel(banner, style="bold cyan"))
        else:
            print(banner)
    
    def log(self, message, style="white"):
        if RICH_AVAILABLE:
            self.console.print(f"[{style}]{message}[/{style}]")
        else:
            print(message)
    
    def log_success(self, message):
        self.log(f"✅ {message}", "green")
    
    def log_error(self, message):
        self.log(f"❌ {message}", "red")
    
    def log_info(self, message):
        self.log(f"ℹ️  {message}", "cyan")
    
    def log_warning(self, message):
        self.log(f"⚠️  {message}", "yellow")
    
    def connect(self):
        """Establish SSH connection"""
        self.log_info(f"Connecting to {CONFIG['host']}...")
        
        try:
            self.ssh = paramiko.SSHClient()
            self.ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            self.ssh.connect(
                hostname=CONFIG["host"],
                port=CONFIG["port"],
                username=CONFIG["username"],
                password=CONFIG["password"],
                timeout=30
            )
            self.connected = True
            self.log_success(f"Connected to {CONFIG['host']}")
            return True
        except Exception as e:
            self.log_error(f"Connection failed: {str(e)}")
            return False
    
    def run_command(self, command, show_output=True):
        """Execute SSH command"""
        if not self.connected:
            return None, "Not connected"
        
        try:
            stdin, stdout, stderr = self.ssh.exec_command(command, timeout=300)
            output = stdout.read().decode('utf-8').strip()
            error = stderr.read().decode('utf-8').strip()
            
            if show_output and output:
                self.log(output, "dim")
            
            return output, error
        except Exception as e:
            return None, str(e)
    
    def get_current_version(self):
        """Get installed n8n version"""
        output, _ = self.run_command(
            "docker exec root-n8n-1 n8n --version 2>/dev/null || echo 'Unknown'",
            show_output=False
        )
        return output if output else "Unknown"
    
    def get_latest_version(self):
        """Get latest n8n version from GitHub"""
        try:
            response = requests.get(
                "https://api.github.com/repos/n8n-io/n8n/releases/latest",
                timeout=10
            )
            if response.status_code == 200:
                return response.json().get("tag_name", "").replace("n8n@", "")
        except:
            pass
        return "Unknown"
    
    def get_container_status(self):
        """Get container status"""
        output, _ = self.run_command(
            "docker ps --filter name=root-n8n-1 --format '{{.Status}}' 2>/dev/null",
            show_output=False
        )
        return output if output else "Not Running"
    
    def show_status(self):
        """Display n8n status"""
        self.log_info("Fetching n8n status...")
        
        current_version = self.get_current_version()
        latest_version = self.get_latest_version()
        container_status = self.get_container_status()
        
        # Get Traefik status
        traefik_status, _ = self.run_command(
            "docker ps --filter name=root-traefik-1 --format '{{.Status}}' 2>/dev/null",
            show_output=False
        )
        
        if RICH_AVAILABLE:
            table = Table(title="🔧 N8N Status")
            table.add_column("Property", style="cyan")
            table.add_column("Value", style="green")
            
            table.add_row("Server", CONFIG['host'])
            table.add_row("N8N URL", CONFIG['n8n_url'])
            table.add_row("Current Version", current_version)
            table.add_row("Latest Version", latest_version)
            table.add_row("N8N Container", container_status or "Not Running")
            table.add_row("Traefik Container", traefik_status or "Not Running")
            
            update_needed = current_version != latest_version and current_version != "Unknown"
            table.add_row("Update Available", "✅ YES" if update_needed else "❌ NO")
            
            self.console.print(table)
        else:
            print(f"\n{'='*50}")
            print(f"Server: {CONFIG['host']}")
            print(f"N8N URL: {CONFIG['n8n_url']}")
            print(f"Current Version: {current_version}")
            print(f"Latest Version: {latest_version}")
            print(f"N8N Container: {container_status}")
            print(f"Traefik Container: {traefik_status}")
            print(f"{'='*50}\n")
        
        return current_version, latest_version
    
    def backup_workflows(self):
        """Export workflows before update"""
        self.log_info("Creating workflow backup...")
        
        os.makedirs(CONFIG['backup_dir'], exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = os.path.join(CONFIG['backup_dir'], f"n8n_workflows_{timestamp}.json")
        
        # Export workflows
        self.run_command(
            "docker exec root-n8n-1 n8n export:workflow --all --output=/tmp/workflows_backup.json 2>/dev/null",
            show_output=False
        )
        
        # Get backup content
        output, _ = self.run_command(
            "docker exec root-n8n-1 cat /tmp/workflows_backup.json 2>/dev/null",
            show_output=False
        )
        
        if output and output != "":
            with open(backup_file, 'w') as f:
                f.write(output)
            self.log_success(f"Backup saved: {backup_file}")
            return True
        else:
            self.log_warning("Could not create backup (workflows may be empty)")
            return False
    
    def update_n8n(self):
        """Update n8n to latest version"""
        self.log_info("Starting n8n update...")
        
        # Step 1: Backup
        self.backup_workflows()
        
        # Step 2: Backup docker-compose on server
        self.log_info("Backing up server configuration...")
        self.run_command("cp /root/docker-compose.yml /root/docker-compose.yml.backup")
        
        # Step 3: Update docker-compose.yml with latest template
        self.log_info("Updating docker-compose.yml...")
        sftp = self.ssh.open_sftp()
        with sftp.file('/root/docker-compose.yml', 'w') as f:
            f.write(DOCKER_COMPOSE_TEMPLATE)
        sftp.close()
        self.log_success("docker-compose.yml updated")
        
        # Step 4: Pull latest images
        self.log_info("Pulling latest images...")
        self.run_command("cd /root && docker compose pull")
        
        # Step 5: Restart services
        self.log_info("Restarting services...")
        self.run_command("cd /root && docker compose down")
        time.sleep(3)
        self.run_command("cd /root && docker compose up -d")
        
        # Step 6: Wait for startup
        self.log_info("Waiting for n8n to start (30 seconds)...")
        time.sleep(30)
        
        # Step 7: Verify
        new_version = self.get_current_version()
        status = self.get_container_status()
        
        if "Up" in status:
            self.log_success(f"Update complete! Version: {new_version}")
            self.log_info(f"Access n8n at: {CONFIG['n8n_url']}")
            return True
        else:
            self.log_error("Update may have failed. Check logs.")
            return False
    
    def view_logs(self):
        """View n8n container logs"""
        self.log_info("Fetching n8n logs (last 50 lines)...")
        output, _ = self.run_command("docker logs root-n8n-1 --tail 50 2>&1")
        if output:
            print(output)
    
    def restart_services(self):
        """Restart all services"""
        self.log_info("Restarting all services...")
        self.run_command("cd /root && docker compose restart")
        time.sleep(10)
        self.log_success("Services restarted")
        self.show_status()
    
    def disconnect(self):
        """Close SSH connection"""
        if self.ssh:
            self.ssh.close()
            self.connected = False
    
    def interactive_menu(self):
        """Show interactive menu"""
        while True:
            print("\n" + "="*50)
            print("  N8N MANAGER - MAIN MENU")
            print("="*50)
            print("  1. 📊 Check Status")
            print("  2. 🔄 Update N8N")
            print("  3. 💾 Backup Workflows")
            print("  4. 📋 View Logs")
            print("  5. 🔁 Restart Services")
            print("  6. 🚪 Exit")
            print("="*50)
            
            choice = input("\nSelect option (1-6): ").strip()
            
            if choice == "1":
                self.show_status()
            
            elif choice == "2":
                self.show_status()
                confirm = input("\nProceed with update? (y/n): ").strip().lower()
                if confirm == 'y':
                    self.update_n8n()
            
            elif choice == "3":
                self.backup_workflows()
            
            elif choice == "4":
                self.view_logs()
            
            elif choice == "5":
                self.restart_services()
            
            elif choice == "6":
                self.disconnect()
                print("\nGoodbye! 👋")
                break
            
            else:
                print("Invalid option.")


def main():
    manager = N8NManager()
    manager.print_banner()
    
    # Command line arguments
    if len(sys.argv) > 1:
        arg = sys.argv[1].lower()
        
        if not manager.connect():
            sys.exit(1)
        
        if arg == "--status":
            manager.show_status()
        elif arg == "--update":
            manager.update_n8n()
        elif arg == "--backup":
            manager.backup_workflows()
        elif arg == "--logs":
            manager.view_logs()
        elif arg == "--restart":
            manager.restart_services()
        else:
            print("Usage: python n8n_manager.py [--status|--update|--backup|--logs|--restart]")
        
        manager.disconnect()
    else:
        # Interactive mode
        if manager.connect():
            manager.interactive_menu()


if __name__ == "__main__":
    main()
