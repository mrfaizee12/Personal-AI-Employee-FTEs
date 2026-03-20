# Gold Tier Quick Reference Card

**Quick Start | Commands & Cheat Sheet**

---

## 🚀 Start Everything (Quick Commands)

```powershell
# 1. Start Odoo (Docker must be running)
cd G:\gitub-desktop\Personal-AI-Employee-FTEs\AI_Employee_Vault\odoo
docker-compose up -d

# 2. Install dependencies (first time only)
pip install -r requirements.txt

# 3. Start MCP Servers (separate terminals)
python mcp_servers\odoo_mcp.py --http-port 8811
python mcp_servers\facebook_mcp.py --http-port 8812
python mcp_servers\email_mcp.py --http-port 8809

# 4. Start Watchers (separate terminals)
python watchers\gmail_watcher.py .
python watchers\facebook_watcher.py . --page-token YOUR_TOKEN --instagram-id YOUR_ID

# 5. Start Orchestrator
python orchestrator.py . --continuous --interval 60
```

---

## 🔧 Configuration Files

### Create `.env` File

```bash
# Copy template
cp .env.example .env

# Edit .env with your credentials
# - Odoo password
# - Meta App ID/Secret
# - Facebook Page Token
# - Instagram Account ID
```

### Odoo Setup

```powershell
# Start Odoo
cd odoo
docker-compose up -d

# Access Odoo
# http://localhost:8069
# Default: admin/admin

# View logs
docker-compose logs -f web

# Stop Odoo
docker-compose down
```

---

## 📡 MCP Server Endpoints

| Server | Port | Command |
|--------|------|---------|
| Email MCP | 8809 | `python mcp_servers\email_mcp.py --http-port 8809` |
| Odoo MCP | 8811 | `python mcp_servers\odoo_mcp.py --http-port 8811` |
| Facebook MCP | 8812 | `python mcp_servers\facebook_mcp.py --http-port 8812` |
| LinkedIn MCP | 8810 | `python mcp_servers\linkedin_mcp.py --http-port 8810` |

---

## 🧪 Test Commands

### Test Odoo Connection

```powershell
# Start Odoo MCP server first
python mcp_servers\odoo_mcp.py --http-port 8811

# In another terminal:
python ..\.qwen\skills\browsing-with-playwright\scripts\mcp-client.py call -u http://localhost:8811 -t odoo_connect -p "{\"db\":\"odoo\",\"username\":\"admin\",\"password\":\"admin\"}"
```

### Test Facebook Post

```powershell
# Start Facebook MCP server first
python mcp_servers\facebook_mcp.py --http-port 8812 --page-token YOUR_TOKEN

# In another terminal:
python ..\.qwen\skills\browsing-with-playwright\scripts\mcp-client.py call -u http://localhost:8812 -t facebook_post -p "{\"message\":\"Test from AI Employee Gold Tier\"}"
```

### Generate CEO Briefing

```powershell
python ceo_briefing_generator.py . \
  --odoo-host localhost \
  --odoo-password your_password \
  --meta-token YOUR_TOKEN \
  --instagram-id YOUR_INSTAGRAM_ID
```

### Verify Installation

```powershell
python verify_gold_tier.py .
```

---

## 📁 Directory Structure

```
AI_Employee_Vault/
├── odoo/                      # Odoo Docker setup
│   ├── docker-compose.yml
│   └── odoo-config/
├── mcp_servers/               # MCP servers
│   ├── odoo_mcp.py
│   ├── facebook_mcp.py
│   ├── email_mcp.py
│   └── linkedin_mcp.py
├── watchers/                  # Watchers
│   ├── gmail_watcher.py
│   ├── facebook_watcher.py
│   └── filesystem_watcher.py
├── Briefings/                 # CEO briefings
├── Logs/                      # Audit logs
├── Accounting/                # Accounting data
├── Invoices/                  # Invoices
├── Needs_Action/              # Pending items
├── Pending_Approval/          # Awaiting approval
├── Approved/                  # Approved actions
├── Done/                      # Completed tasks
└── Dashboard.md               # Main dashboard
```

---

## 🔍 Troubleshooting

### Docker/Odoo Issues

```powershell
# Check Docker is running
docker ps

# Restart Odoo
cd odoo
docker-compose down
docker-compose up -d

# View Odoo logs
docker-compose logs -f web
```

### MCP Server Issues

```powershell
# Check if port is in use
netstat -ano | findstr :8811

# Kill process on port
taskkill /PID <PID> /F

# Restart MCP server
python mcp_servers\odoo_mcp.py --http-port 8811
```

### Watcher Issues

```powershell
# Check watcher logs
Get-Content watchers\*.log -Tail 50

# Restart watcher
python watchers\facebook_watcher.py . --page-token YOUR_TOKEN
```

---

## 📊 Key Files

| File | Purpose |
|------|---------|
| `Dashboard.md` | System status overview |
| `Company_Handbook.md` | Business rules |
| `Business_Goals.md` | Objectives & targets |
| `GOLD_TIER_SETUP.md` | Complete setup guide |
| `GOLD_TIER_COMPLETION.md` | Implementation summary |
| `.env` | Credentials (DO NOT COMMIT) |

---

## 🎯 Common Workflows

### Create Invoice in Odoo

```python
# Via MCP tool
odoo_create_invoice(
    partner_id=1,
    invoice_type="out_invoice",
    invoice_lines=[
        {"product_id": 1, "quantity": 1, "price": 1000.0}
    ],
    payment_term_days=30
)
```

### Post to Social Media

```python
# Facebook
facebook_post(message="Exciting news! Check out our latest update.")

# Instagram
instagram_post(
    caption="Beautiful day! #sunset",
    image_url="https://example.com/image.jpg"
)
```

### Approve Pending Actions

```powershell
# Move to Approved (triggers execution)
move Pending_Approval\*.md Approved\

# Move to Rejected
move Pending_Approval\*.md Rejected\
```

---

## 📅 Scheduled Tasks

| Task | Frequency | Command |
|------|-----------|---------|
| Gmail Check | Every 2 min | `python watchers\gmail_watcher.py .` |
| Facebook Check | Every 5 min | `python watchers\facebook_watcher.py .` |
| CEO Briefing | Monday 7 AM | `python ceo_briefing_generator.py .` |
| Audit Cleanup | Daily | Automatic |

---

## 🔗 External Links

- **Odoo:** http://localhost:8069
- **Meta Developers:** https://developers.facebook.com
- **Odoo Docs:** https://www.odoo.com/documentation/19.0
- **Graph API:** https://developers.facebook.com/docs/graph-api

---

## 🆘 Emergency Commands

```powershell
# Stop all Python processes
taskkill /F /IM python.exe

# Stop all Docker containers
docker-compose down

# Clear watcher state
del .facebook_last_check.json
del .gmail_last_check.json

# Reset Dashboard (backup first!)
copy Dashboard.md Dashboard.md.bak
```

---

*Gold Tier Quick Reference Card*  
**Version:** 1.0 | **Date:** March 16, 2026
