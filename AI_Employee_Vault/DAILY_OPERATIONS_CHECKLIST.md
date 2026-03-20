# Daily Operations Checklist

**AI Employee - Gold Tier**

---

## 🌅 Morning Startup (5 minutes)

### Step 1: Start All Services

Open these files or run commands:

```powershell
# Terminal 1: Facebook MCP Server
start "Facebook MCP" python mcp_servers\facebook_mcp_simple.py --port 8812

# Terminal 2: Facebook Watcher
start "Facebook Watcher" python watchers\facebook_watcher.py . --page-token YOUR_TOKEN --interval 300

# Terminal 3: Gmail Watcher  
start "Gmail Watcher" python watchers\gmail_watcher.py .

# Terminal 4: Orchestrator
start "Orchestrator" python orchestrator.py . --continuous --interval 60
```

**Or use batch files:**
- ✅ `start-facebook-mcp.bat`
- ✅ `start-facebook-watcher.bat`
- ✅ `start-orchestrator.bat`

### Step 2: Check Dashboard (2 min)

1. Open **Obsidian**
2. Open vault: `AI_Employee_Vault`
3. Open file: `Dashboard.md`
4. Check:
   - [ ] Pending tasks count
   - [ ] Awaiting approval count
   - [ ] System status (all green?)

### Step 3: Review Overnight Activity (3 min)

1. Check `Needs_Action/` folder
   - [ ] Any new Facebook comments?
   - [ ] Any new emails?
   
2. Check `Pending_Approval/` folder
   - [ ] Any items needing approval?

---

## ☀️ During the Day (As Needed)

### Approve Pending Actions

```powershell
# Review files in Pending_Approval
dir Pending_Approval\*.md

# Read each file
type Pending_Approval\APPROVAL_*.md

# If OK, approve:
move Pending_Approval\APPROVAL_*.md Approved\

# If not OK, reject:
move Pending_Approval\APPROVAL_*.md Rejected\
```

### Post to Facebook

```powershell
python test_facebook_post.py "Your message here"
```

### Check Comments

```powershell
python test_facebook_comments.py
```

---

## 🌆 Evening Shutdown (Optional)

If you want to stop services:

```powershell
# Stop all Python processes
taskkill /F /IM python.exe
```

**Note:** Watchers won't monitor while stopped. For 24/7 monitoring, leave running or deploy to cloud (Platinum Tier).

---

## 📊 Weekly Tasks

### Monday 7 AM: Read CEO Briefing

1. Open Obsidian
2. Go to `Briefings/` folder
3. Open latest: `YYYY-MM-DD_Weekly_CEO_Briefing.md`
4. Review:
   - [ ] MTD Revenue
   - [ ] Tasks completed last week
   - [ ] Social media performance
   - [ ] Bottlenecks identified
   - [ ] Proactive suggestions

### Wednesday: System Maintenance

- [ ] Check audit logs: `Logs/audit_*.json`
- [ ] Review error logs
- [ ] Clear old files from `Done/` (archive if needed)
- [ ] Update `Company_Handbook.md` if needed

### Friday: Business Review

- [ ] Check weekly revenue in Odoo
- [ ] Review unpaid invoices
- [ ] Check Facebook insights
- [ ] Plan next week's goals

---

## 🎯 Quick Decision Guide

### When Facebook Comment Arrives

```
Comment detected
     ↓
Watcher creates file in Needs_Action/
     ↓
Claude reads and drafts response
     ↓
Creates approval file
     ↓
YOU: Review draft
     ↓
Move to Approved → Auto-posts reply
Move to Rejected → Claude redrafts
```

### When Email Arrives

```
Email detected (important/unread)
     ↓
Gmail Watcher creates file
     ↓
Claude reads and drafts reply
     ↓
Creates approval file
     ↓
YOU: Review draft
     ↓
Move to Approved → Auto-sends email
Move to Rejected → Handle manually
```

### When Customer Wants Invoice

```
Request detected (keyword: invoice)
     ↓
Claude creates plan
     ↓
Checks Odoo for order details
     ↓
Creates invoice in Odoo
     ↓
Creates approval file
     ↓
YOU: Review invoice details
     ↓
Move to Approved → Creates + sends invoice
```

---

## ⚡ Power User Tips

### Auto-Approve Low-Risk Actions

Edit `Company_Handbook.md`:

```markdown
## Auto-Approval Rules

✅ Auto-approve:
- Facebook replies to positive comments
- Email replies to known contacts
- Invoices under $100

❌ Always require approval:
- Payments over $500
- Posts about sensitive topics
- New customer invoices
```

### Batch Approvals

```powershell
# Approve all social media replies at once
move Pending_Approval\APPROVAL_facebook_*.md Approved\

# Approve all email replies
move Pending_Approval\APPROVAL_email_*.md Approved\
```

### Quick Status Check

```powershell
# One-liner to check system status
echo "=== Needs Action ===" && dir Needs_Action\*.md /b && echo "=== Pending Approval ===" && dir Pending_Approval\*.md /b && echo "=== Done Today ===" && dir Done\*.md /b
```

---

## 🚨 Emergency Procedures

### If System Stops Responding

```powershell
# 1. Kill all Python processes
taskkill /F /IM python.exe

# 2. Restart services
start-facebook-mcp.bat
start-facebook-watcher.bat
start-orchestrator.bat
```

### If Facebook Token Expires

1. Get new token: https://developers.facebook.com/tools/explorer/
2. Update `.env` file
3. Restart Facebook MCP server

### If Odoo Stops Working

```powershell
# Check Odoo status
docker-compose ps

# Restart Odoo
cd odoo
docker-compose restart
```

---

## 📞 Support Resources

| Resource | Location |
|----------|----------|
| System Guide | `HOW_AI_EMPLOYEE_WORKS.md` |
| Facebook Setup | `FACEBOOK_MCP_QUICKSTART.md` |
| Odoo Setup | `GOLD_TIER_SETUP.md` |
| Troubleshooting | Check `Logs/` folder |

---

*Daily Operations Checklist v1.0*  
**Gold Tier - AI Employee**  
**Updated:** March 17, 2026
