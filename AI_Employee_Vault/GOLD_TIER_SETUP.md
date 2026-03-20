# Gold Tier Setup Guide - Complete Implementation

**Version:** 1.0  
**Tier:** Gold (Autonomous Employee)  
**Estimated Setup Time:** 2-3 hours

---

## 🎯 Gold Tier Overview

Gold Tier transforms your AI Employee from a functional assistant into a fully autonomous business partner with:

- **Odoo ERP Integration** - Full accounting and business management
- **Facebook & Instagram Integration** - Social media automation
- **Weekly CEO Briefings** - Autonomous business audits
- **Ralph Wiggum Persistence** - Multi-step autonomous task completion
- **Comprehensive Audit Logging** - Full action tracking

---

## 📋 Prerequisites

Before starting Gold Tier setup, ensure you have:

### Software Requirements

| Software | Version | Purpose |
|----------|---------|---------|
| Docker Desktop | Latest | Odoo containerization |
| Python | 3.13+ | Watchers and MCP servers |
| Node.js | v24+ LTS | MCP servers |
| Claude Code | Latest | AI reasoning engine |
| Obsidian | v1.10.6+ | Knowledge base |

### Completed Tiers

- ✅ **Bronze Tier** - Foundation (vault, file watcher, orchestrator)
- ✅ **Silver Tier** - Functional assistant (Gmail, LinkedIn, HITL)

---

## 🏗️ Gold Tier Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    GOLD TIER ADDITIONS                      │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   Odoo ERP   │  │   Facebook   │  │   Instagram  │      │
│  │   (Docker)   │  │     MCP      │  │     MCP      │      │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘      │
│         │                 │                 │               │
│         └─────────────────┴─────────────────┘               │
│                           │                                 │
│                  ┌────────▼────────┐                        │
│                  │  Orchestrator   │                        │
│                  │  + Ralph Loop   │                        │
│                  └────────┬────────┘                        │
│                           │                                 │
│         ┌─────────────────┼─────────────────┐              │
│         │                 │                 │               │
│  ┌──────▼──────┐  ┌──────▼──────┐  ┌──────▼──────┐        │
│  │    Audit    │  │     CEO     │  │   Business  │        │
│  │    Logger   │  │  Briefing   │  │    Goals    │        │
│  └─────────────┘  └─────────────┘  └─────────────┘        │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 🚀 Step-by-Step Setup

### Step 1: Odoo ERP Setup (30 minutes)

#### 1.1 Install Docker Desktop

1. Download Docker Desktop from https://www.docker.com/products/docker-desktop
2. Install and restart your computer if prompted
3. Verify installation:
   ```powershell
   docker --version
   docker-compose --version
   ```

#### 1.2 Start Odoo Container

```powershell
# Navigate to Odoo directory
cd G:\gitub-desktop\Personal-AI-Employee-FTEs\AI_Employee_Vault\odoo

# Start Odoo and PostgreSQL containers
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f web
```

#### 1.3 Configure Odoo

1. Open browser and go to http://localhost:8069
2. Create master password: `admin` (or your secure password)
3. Create new database:
   - **Database name:** odoo
   - **Email:** your-email@example.com
   - **Password:** admin (or your password)
4. Select **Accounting** and **Invoicing** apps
5. Complete setup wizard

#### 1.4 Test Odoo MCP Connection

```powershell
# Start Odoo MCP server
cd G:\gitub-desktop\Personal-AI-Employee-FTEs\AI_Employee_Vault
python mcp_servers\odoo_mcp.py --http-port 8811

# In another terminal, test connection
python ..\.qwen\skills\browsing-with-playwright\scripts\mcp-client.py call -u http://localhost:8811 -t odoo_connect -p "{\"db\":\"odoo\",\"username\":\"admin\",\"password\":\"admin\"}"
```

Expected response:
```json
{
  "status": "connected",
  "host": "localhost",
  "port": 8069,
  "db": "odoo",
  "user": "admin",
  "uid": 2
}
```

---

### Step 2: Meta/Facebook Integration (45 minutes)

#### 2.1 Create Meta Developer App

1. Go to https://developers.facebook.com
2. Click **My Apps** → **Create App**
3. Select **Business** app type
4. Fill in app details:
   - **App Name:** AI Employee Social
   - **App Contact Email:** your-email@example.com
5. Click **Create App**

#### 2.2 Get Page Access Token

1. In App Dashboard, go to **Tools** → **Graph API Explorer**
2. Select your app
3. Click **Get Token** → **Get Page Access Token**
4. Select your Facebook Page
5. Copy the access token

#### 2.3 Connect Instagram Business Account

1. Ensure Instagram account is set to **Business** or **Creator**
2. Connect Instagram to your Facebook Page:
   - Go to Facebook Page Settings
   - Click **Instagram** → **Connect Account**
3. Get Instagram Account ID:
   ```
   https://graph.facebook.com/v19.0/me?fields=instagram_business_account&access_token=YOUR_PAGE_TOKEN
   ```
4. Copy the `id` from response

#### 2.4 Test Facebook MCP

```powershell
# Start Facebook MCP server
python mcp_servers\facebook_mcp.py --http-port 8812 --page-token YOUR_PAGE_TOKEN --instagram-id YOUR_INSTAGRAM_ID

# Test posting (dry run)
python ..\.qwen\skills\browsing-with-playwright\scripts\mcp-client.py call -u http://localhost:8812 -t facebook_post -p "{\"message\":\"Test post from AI Employee Gold Tier\"}"
```

---

### Step 3: Configure Environment Variables (10 minutes)

Create `.env` file in vault root:

```bash
# .env - NEVER commit to git!

# Odoo Configuration
ODOO_HOST=localhost
ODOO_PORT=8069
ODOO_DB=odoo
ODOO_USER=admin
ODOO_PASSWORD=your_secure_password

# Meta/Facebook Configuration
META_APP_ID=your_app_id
META_APP_SECRET=your_app_secret
META_PAGE_ACCESS_TOKEN=your_page_token
META_INSTAGRAM_ACCOUNT_ID=your_instagram_id

# Gmail (from Silver Tier)
GMAIL_CLIENT_ID=your_client_id
GMAIL_CLIENT_SECRET=your_client_secret
```

Add to `.gitignore`:
```
.env
*.token
*.json
!package.json
```

---

### Step 4: Start All Watchers (15 minutes)

```powershell
# Terminal 1: Gmail Watcher
cd G:\gitub-desktop\Personal-AI-Employee-FTEs\AI_Employee_Vault
python watchers\gmail_watcher.py .

# Terminal 2: Facebook/Instagram Watcher
python watchers\facebook_watcher.py . --page-token YOUR_PAGE_TOKEN --instagram-id YOUR_INSTAGRAM_ID

# Terminal 3: File System Watcher (already running from Bronze)
python watchers\filesystem_watcher.py .
```

---

### Step 5: Start MCP Servers (10 minutes)

```powershell
# Terminal 4: Email MCP
python mcp_servers\email_mcp.py --http-port 8809

# Terminal 5: Odoo MCP
python mcp_servers\odoo_mcp.py --http-port 8811

# Terminal 6: Facebook/Meta MCP
python mcp_servers\facebook_mcp.py --http-port 8812
```

---

### Step 6: Start Orchestrator with Ralph Loop (10 minutes)

```powershell
# Terminal 7: Orchestrator
python orchestrator.py . --continuous --interval 60

# Or with Ralph Wiggum loop for autonomous tasks
python ralph_loop.py . "Process all files in Needs_Action and move to Done" --max-iterations 10 --file-based
```

---

### Step 7: Generate First CEO Briefing (10 minutes)

```powershell
# Generate briefing
python ceo_briefing_generator.py . --odoo-host localhost --odoo-password your_password --meta-token YOUR_PAGE_TOKEN --instagram-id YOUR_INSTAGRAM_ID

# Briefing will be saved to:
# AI_Employee_Vault/Briefings/YYYY-MM-DD_Weekly_CEO_Briefing.md
```

---

### Step 8: Schedule Weekly Tasks (15 minutes)

#### Windows Task Scheduler

1. Open **Task Scheduler**
2. Click **Create Basic Task**
3. Name: **AI Employee CEO Briefing**
4. Trigger: **Weekly** on Monday at 7:00 AM
5. Action: **Start a program**
   - **Program:** `python.exe`
   - **Arguments:** `ceo_briefing_generator.py . --odoo-host localhost --meta-token YOUR_TOKEN`
   - **Start in:** `G:\gitub-desktop\Personal-AI-Employee-FTEs\AI_Employee_Vault`

#### Alternative: Use scheduling_helper.py

```powershell
# Import scheduled tasks
python scheduling_helper.py import --all
```

---

## ✅ Verification Checklist

### Odoo Integration

- [ ] Docker containers running (`docker-compose ps`)
- [ ] Odoo accessible at http://localhost:8069
- [ ] Accounting app installed
- [ ] Odoo MCP connects successfully
- [ ] Can create invoice via MCP
- [ ] Can get accounting summary

### Facebook/Instagram Integration

- [ ] Meta Developer App created
- [ ] Page Access Token obtained
- [ ] Instagram Account ID retrieved
- [ ] Facebook MCP connects successfully
- [ ] Can post to Facebook via MCP
- [ ] Can post to Instagram via MCP
- [ ] Can get insights

### Watchers

- [ ] Gmail Watcher running (check logs)
- [ ] Facebook Watcher running (check logs)
- [ ] Creating action files in /Needs_Action
- [ ] No errors in watcher logs

### Orchestrator

- [ ] Running in continuous mode
- [ ] Processing pending items
- [ ] Executing approved actions
- [ ] Updating Dashboard.md

### CEO Briefing

- [ ] Briefing generated successfully
- [ ] Contains Odoo accounting data
- [ ] Contains social media metrics
- [ ] Contains task analysis
- [ ] Scheduled for weekly generation

### Audit Logging

- [ ] Logs directory created
- [ ] Daily log files created
- [ ] Actions being logged
- [ ] Can query logs

---

## 🔧 Troubleshooting

### Odoo Issues

**Problem:** Docker containers won't start

```powershell
# Check Docker is running
docker ps

# Restart Docker Desktop
# Stop containers and remove volumes
docker-compose down -v

# Try again
docker-compose up -d
```

**Problem:** Can't connect to Odoo MCP

```powershell
# Check Odoo is running
curl http://localhost:8069

# Check credentials
# Login to Odoo web interface to verify

# Restart Odoo container
docker-compose restart web
```

### Facebook/Instagram Issues

**Problem:** Invalid Page Access Token

1. Token may have expired - generate new one
2. Ensure token has required permissions:
   - `pages_manage_posts`
   - `pages_read_engagement`
   - `instagram_basic`
   - `instagram_content_publish`

**Problem:** Instagram posting fails

1. Ensure Instagram is Business/Creator account
2. Ensure connected to Facebook Page
3. Check Instagram Account ID is correct

### Watcher Issues

**Problem:** Watcher crashes repeatedly

```powershell
# Check logs
Get-Content watchers\watcher.log -Tail 50

# Restart watcher
python watchers\facebook_watcher.py . --page-token TOKEN
```

---

## 📊 Gold Tier Metrics

Once setup is complete, monitor these metrics:

### Autonomy Metrics

| Metric | Target | How to Improve |
|--------|--------|----------------|
| Watcher Uptime | 99%+ | Use PM2 or Task Scheduler |
| Auto-Approval Rate | 80%+ | Tune Company_Handbook rules |
| Task Completion | 95%+ | Ralph Wiggum loop |
| Response Time | < 5 min | Reduce watcher intervals |

### Business Metrics

| Metric | Target | Source |
|--------|--------|--------|
| MTD Revenue | Track daily | Odoo |
| Accounts Receivable | < 30 days | Odoo |
| Social Engagement | Increasing | Facebook/Instagram Insights |
| Task Volume | 10+/week | /Done folder |

---

## 🎓 Next Steps

After completing Gold Tier:

1. **Monitor for 1 week** - Ensure all systems stable
2. **Tune rules** - Adjust Company_Handbook.md based on behavior
3. **Expand integrations** - Add Twitter/X, WhatsApp Business
4. **Platinum Tier** - Deploy to cloud for 24/7 operation

---

## 📚 Additional Resources

- **Odoo Documentation:** https://www.odoo.com/documentation/19.0
- **Meta Graph API:** https://developers.facebook.com/docs/graph-api
- **Ralph Wiggum Pattern:** https://github.com/anthropics/claude-code/tree/main/.claude/plugins/ralph-wiggum
- **MCP Specification:** https://modelcontextprotocol.io

---

## 🆘 Support

For issues or questions:

1. Check logs in `/Logs` directory
2. Review `Company_Handbook.md` for configured rules
3. Check Dashboard.md for system status
4. Wednesday Research Meeting: Wed 10 PM PKT on Zoom

---

*Gold Tier Setup Guide v1.0*  
*Generated by AI Employee Development Team*
