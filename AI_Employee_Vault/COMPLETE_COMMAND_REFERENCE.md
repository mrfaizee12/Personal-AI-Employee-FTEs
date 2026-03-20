# Complete Command Reference

**All Facebook & Odoo Commands for AI Employee Gold Tier**

---

## 📘 Table of Contents

1. [Facebook Commands](#facebook-commands)
2. [Odoo Commands](#odoo-commands)
3. [AI Employee Commands](#ai-employee-commands)
4. [System Commands](#system-commands)

---

## 📘 Facebook Commands

### **Start Facebook Services**

```powershell
# Start Facebook MCP Server (Required for posting)
python mcp_servers\facebook_mcp_simple.py --port 8812

# Or use batch file
start-facebook-mcp.bat

# Start Facebook Comment Watcher (Monitors comments every 5 min)
python watchers\facebook_watcher.py . --page-token YOUR_PAGE_ACCESS_TOKEN --interval 300

# Or use batch file
start-facebook-watcher.bat
```

---

### **Test Facebook Connection**

```powershell
# Test if credentials are working
python test_facebook_credentials.py

# Expected output:
# ✅ All required credentials are set!
# ✅ Success! Page: Your Page Name
```

---

### **Post to Facebook**

```powershell
# Simple test post
python test_facebook_post.py "Hello from AI Employee!"

# Post with custom message
python test_facebook_post.py "Your message here"

# Post with image
python test_facebook_post.py "Check out this image!" --photo-url "https://example.com/image.jpg"
```

---

### **Check Facebook Comments**

```powershell
# Check comments on all recent posts
python test_facebook_comments.py

# Output shows:
# - All recent posts
# - Comments on each post
# - Who commented and when
```

---

### **Facebook MCP Tools (HTTP API)**

```powershell
# Get server info
curl http://localhost:8812/

# Health check
curl http://localhost:8812/health

# Post to Facebook
curl http://localhost:8812/ -d "{\"tool\":\"facebook_post\",\"params\":{\"message\":\"Hello World\"}}"

# Get recent posts
curl http://localhost:8812/ -d "{\"tool\":\"facebook_get_recent_posts\",\"params\":{\"limit\":5}}"

# Get insights
curl http://localhost:8812/ -d "{\"tool\":\"facebook_get_insights\",\"params\":{}}"

# Get comments on a post
curl http://localhost:8812/ -d "{\"tool\":\"facebook_get_comments\",\"params\":{\"post_id\":\"POST_ID\"}}"
```

---

### **Facebook Python Examples**

```python
import requests

# Post to Facebook
response = requests.post("http://localhost:8812/", json={
    "tool": "facebook_post",
    "params": {"message": "Hello World!"}
})
print(response.json())

# Get insights
response = requests.post("http://localhost:8812/", json={
    "tool": "facebook_get_insights",
    "params": {"metrics": ["page_impressions_unique", "page_reach"]}
})
print(response.json())

# Get recent posts
response = requests.post("http://localhost:8812/", json={
    "tool": "facebook_get_recent_posts",
    "params": {"limit": 10}
})
print(response.json())
```

---

## 📙 Odoo Commands

### **Start Odoo Services**

```powershell
# Start Odoo MCP Server (Required for API access)
python mcp_servers\odoo_mcp_simple.py --port 8811

# Or use batch file (create one similar to Facebook)
start "Odoo MCP" python mcp_servers\odoo_mcp_simple.py --port 8811
```

---

### **Test Odoo Connection**

```powershell
# Test if Odoo is accessible
python test_odoo_connection.py

# Expected output:
# ✅ Odoo web interface is accessible
# ✅ Connected to Odoo successfully!
```

---

### **Create Invoice**

```powershell
# Create test invoice automatically
python create_invoice.py

# Output:
# ✅ Invoice created successfully!
# Amount: $234.00
# Status: Posted
```

---

### **View Invoices**

```powershell
# View all invoices (create this script)
python view_invoices.py

# Or via web interface
# Open: http://localhost:8069/odoo/customer-invoices
```

---

### **Odoo MCP Tools (HTTP API)**

```powershell
# Get server info
curl http://localhost:8811/

# Health check
curl http://localhost:8811/health

# Connect to Odoo
curl http://localhost:8811/ -d "{\"tool\":\"odoo_connect\",\"params\":{\"host\":\"localhost\",\"port\":8069,\"db\":\"ai_employee\",\"username\":\"faizee956@gmail.com\",\"password\":\"admin\"}}"

# Create invoice
curl http://localhost:8811/ -d "{\"tool\":\"odoo_create_invoice\",\"params\":{\"partner_id\":1,\"invoice_lines\":[{\"product_id\":1,\"quantity\":1,\"price\":100.0}]}}"

# Get invoices
curl http://localhost:8811/ -d "{\"tool\":\"odoo_get_invoices\",\"params\":{\"state\":\"posted\",\"limit\":10}}"

# Confirm invoice
curl http://localhost:8811/ -d "{\"tool\":\"odoo_confirm_invoice\",\"params\":{\"invoice_id\":1}}"

# Get accounting summary
curl http://localhost:8811/ -d "{\"tool\":\"odoo_get_account_summary\",\"params\":{}}"

# Create customer
curl http://localhost:8811/ -d "{\"tool\":\"odoo_create_partner\",\"params\":{\"name\":\"John Doe\",\"email\":\"john@example.com\"}}"

# Get customers
curl http://localhost:8811/ -d "{\"tool\":\"odoo_get_partners\",\"params\":{\"search\":\"John\",\"limit\":10}}"

# Create product
curl http://localhost:8811/ -d "{\"tool\":\"odoo_create_product\",\"params\":{\"name\":\"Service\",\"price\":100.0}}"

# Get products
curl http://localhost:8811/ -d "{\"tool\":\"odoo_get_products\",\"params\":{\"search\":\"Service\",\"limit\":10}}"

# Register payment
curl http://localhost:8811/ -d "{\"tool\":\"odoo_register_payment\",\"params\":{\"invoice_id\":1,\"amount\":100.0}}"
```

---

### **Odoo Python Examples**

```python
import requests

# Connect to Odoo
response = requests.post("http://localhost:8811/", json={
    "tool": "odoo_connect",
    "params": {
        "host": "localhost",
        "port": 8069,
        "db": "ai_employee",
        "username": "faizee956@gmail.com",
        "password": "admin"
    }
})
print(response.json())

# Create invoice
response = requests.post("http://localhost:8811/", json={
    "tool": "odoo_create_invoice",
    "params": {
        "partner_id": 1,
        "invoice_lines": [
            {"product_id": 1, "quantity": 2, "price": 100.0}
        ]
    }
})
print(response.json())

# Get accounting summary
response = requests.post("http://localhost:8811/", json={
    "tool": "odoo_get_account_summary",
    "params": {}
})
print(response.json())
```

---

## 📗 AI Employee Commands

### **Start All Watchers**

```powershell
# Start Gmail Watcher
python watchers\gmail_watcher.py .

# Start Facebook Watcher
python watchers\facebook_watcher.py . --page-token YOUR_TOKEN --interval 300

# Start File System Watcher
python watchers\filesystem_watcher.py .
```

---

### **Start Orchestrator**

```powershell
# Run once (process pending items)
python orchestrator.py .

# Run continuous (every 60 seconds)
python orchestrator.py . --continuous --interval 60

# Or use batch file
start-orchestrator.bat
```

---

### **Generate CEO Briefing**

```powershell
# Generate weekly briefing
python ceo_briefing_generator.py . --odoo-host localhost --meta-token YOUR_TOKEN

# Output:
# ✅ CEO Briefing generated: Briefings/2026-03-19_Weekly_CEO_Briefing.md
```

---

### **Ralph Wiggum Loop**

```powershell
# Start autonomous task completion
python ralph_loop.py . "Process all files in Needs_Action" --max-iterations 10 --file-based
```

---

### **Audit Logger**

```powershell
# View today's audit log
python audit_logger.py .

# Get daily summary
python -c "from audit_logger import AuditLogger; a = AuditLogger('.'); print(a.get_daily_summary())"
```

---

## 📕 System Commands

### **Check Service Status**

```powershell
# Check if ports are listening
netstat -ano | findstr :8811  # Odoo MCP
netstat -ano | findstr :8812  # Facebook MCP
netstat -ano | findstr :8069  # Odoo Web
netstat -ano | findstr :5432  # PostgreSQL

# Check running Python processes
tasklist | findstr python

# Check Docker containers
docker-compose ps
```

---

### **Start/Stop Services**

```powershell
# Kill all Python processes
taskkill /F /IM python.exe

# Restart Odoo Docker
cd odoo
docker-compose restart

# Stop Odoo Docker
cd odoo
docker-compose down

# Start Odoo Docker
cd odoo
docker-compose up -d
```

---

### **Check Logs**

```powershell
# View Odoo logs
docker-compose logs -f web

# View orchestrator logs
type orchestrator.log

# View audit logs
type Logs\audit_*.json

# View Facebook watcher logs
type watchers\*.log
```

---

### **File Operations**

```powershell
# Check pending items
dir Needs_Action\*.md

# Check pending approvals
dir Pending_Approval\*.md

# Check completed today
dir Done\*.md

# Approve all pending
move Pending_Approval\*.md Approved\

# Reject all pending
move Pending_Approval\*.md Rejected\
```

---

## 📋 Quick Reference Table

### **Facebook**

| Action | Command |
|--------|---------|
| Start MCP Server | `python mcp_servers\facebook_mcp_simple.py --port 8812` |
| Start Watcher | `python watchers\facebook_watcher.py . --page-token TOKEN` |
| Test Credentials | `python test_facebook_credentials.py` |
| Post Message | `python test_facebook_post.py "Hello"` |
| Check Comments | `python test_facebook_comments.py` |

---

### **Odoo**

| Action | Command |
|--------|---------|
| Start MCP Server | `python mcp_servers\odoo_mcp_simple.py --port 8811` |
| Test Connection | `python test_odoo_connection.py` |
| Create Invoice | `python create_invoice.py` |
| View Invoices | http://localhost:8069/odoo/customer-invoices |
| Get Summary | Use MCP tool: `odoo_get_account_summary` |

---

### **AI Employee**

| Action | Command |
|--------|---------|
| Start Orchestrator | `python orchestrator.py . --continuous` |
| Generate Briefing | `python ceo_briefing_generator.py .` |
| Start Ralph Loop | `python ralph_loop.py . "Task"` |
| View Audit Log | `python audit_logger.py .` |

---

## 🎯 Common Workflows

### **Workflow 1: Daily Startup**

```powershell
# Terminal 1: Facebook MCP
start "Facebook MCP" python mcp_servers\facebook_mcp_simple.py --port 8812

# Terminal 2: Facebook Watcher
start "Facebook Watcher" python watchers\facebook_watcher.py . --page-token YOUR_TOKEN --interval 300

# Terminal 3: Odoo MCP
start "Odoo MCP" python mcp_servers\odoo_mcp_simple.py --port 8811

# Terminal 4: Orchestrator
start "Orchestrator" python orchestrator.py . --continuous --interval 60
```

---

### **Workflow 2: Post to Facebook**

```powershell
# 1. Make sure Facebook MCP is running
# 2. Post message
python test_facebook_post.py "Your marketing message here"

# 3. Check if posted
python test_facebook_post.py "Checking post"
```

---

### **Workflow 3: Create & Send Invoice**

```powershell
# 1. Create invoice in Odoo
python create_invoice.py

# 2. Review in web interface
# Open: http://localhost:8069/odoo/customer-invoices

# 3. Send via email (manual for now)
# Click "Send & Print" in Odoo

# 4. Or automate via AI Employee approval workflow
```

---

### **Workflow 4: Monitor Comments**

```powershell
# 1. Start watcher
python watchers\facebook_watcher.py . --page-token YOUR_TOKEN --interval 300

# 2. Watcher creates files in Needs_Action/ when comments found

# 3. Claude drafts responses

# 4. Approve responses
move Pending_Approval\*.md Approved\
```

---

## 🆘 Troubleshooting Commands

### **Facebook Not Working**

```powershell
# Test credentials
python test_facebook_credentials.py

# Check if server running
netstat -ano | findstr :8812

# Restart server
taskkill /F /IM python.exe
python mcp_servers\facebook_mcp_simple.py --port 8812
```

---

### **Odoo Not Working**

```powershell
# Test connection
python test_odoo_connection.py

# Check Docker
docker-compose ps

# Restart Odoo
cd odoo
docker-compose restart

# Check logs
docker-compose logs -f web
```

---

### **Orchestrator Not Processing**

```powershell
# Check pending items
dir Needs_Action\*.md

# Run once manually
python orchestrator.py .

# Check logs
type orchestrator.log | Select-Object -Last 50
```

---

## 📞 Batch Files Created

| File | Purpose |
|------|---------|
| `start-facebook-mcp.bat` | Start Facebook MCP Server |
| `start-facebook-watcher.bat` | Start Facebook Watcher |
| `start-odoo-mcp.bat` | (Create similar to Facebook) |
| `start-orchestrator.bat` | (Create for orchestrator) |

---

*Complete Command Reference v1.0*  
**AI Employee Gold Tier**  
**Date:** March 19, 2026
