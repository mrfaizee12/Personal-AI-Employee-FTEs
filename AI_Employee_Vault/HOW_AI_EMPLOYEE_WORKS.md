# AI Employee - How Everything Works Together

**Complete System Overview for Gold Tier**

---

## 📊 System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    AI EMPLOYEE - GOLD TIER                      │
└─────────────────────────────────────────────────────────────────┘

┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│   Facebook   │  │    Gmail     │  │    Odoo      │
│   (Social)   │  │    (Email)   │  │  (Accounting)│
└──────┬───────┘  └──────┬───────┘  └──────┬───────┘
       │                 │                 │
       ▼                 ▼                 ▼
┌──────────────────────────────────────────────────────────────┐
│                    WATCHERS (Perception)                      │
│  • Facebook Watcher - monitors comments every 5 min          │
│  • Gmail Watcher - monitors emails every 2 min               │
│  • File Watcher - monitors file drops                        │
└──────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────┐
│                  OBSIDIAN VAULT (Memory)                      │
│  /Needs_Action/     ← New items to process                   │
│  /Plans/            ← Claude's action plans                  │
│  /Pending_Approval/ ← Waiting for your approval              │
│  /Approved/         ← You approved - execute now             │
│  /Done/             ← Completed tasks                        │
│  /Briefings/        ← Weekly CEO reports                     │
│  Dashboard.md       ← Real-time status                       │
└──────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────┐
│                  CLAUDE CODE (Brain)                          │
│  • Reads items from /Needs_Action/                           │
│  • Creates plans in /Plans/                                  │
│  • Drafts responses                                          │
│  • Requests approval for sensitive actions                   │
│  • Ralph Wiggum Loop - keeps working until done              │
└──────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────┐
│                  MCP SERVERS (Hands)                          │
│  • Facebook MCP (port 8812) - posts, comments, insights      │
│  • Email MCP (port 8809) - sends emails                      │
│  • Odoo MCP (port 8811) - invoices, accounting               │
└──────────────────────────────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────┐
│                  EXTERNAL ACTIONS                             │
│  • Post to Facebook                                           │
│  • Reply to comments                                          │
│  • Send emails                                                │
│  • Create invoices in Odoo                                   │
│  • Record payments                                            │
└──────────────────────────────────────────────────────────────┘
```

---

## 🔄 Complete Workflow Examples

### **Example 1: Customer Asks for Invoice on Facebook**

```
1. CUSTOMER ACTION
   Someone comments on your Facebook post:
   "Do you have an invoice for my order?"
   
2. FACEBOOK WATCHER (every 5 min)
   ↓
   Detects comment with keyword "invoice"
   ↓
   Creates: /Needs_Action/FACEBOOK_comment_123.md
   
3. CLAUDE CODE (via Orchestrator)
   ↓
   Reads the comment file
   ↓
   Understands: Customer wants invoice
   ↓
   Creates plan: /Plans/PLAN_invoice_001.md
   - Check customer details
   - Create invoice in Odoo
   - Send via email
   - Reply on Facebook
   
4. HITL APPROVAL
   ↓
   Claude creates: /Pending_Approval/APPROVAL_invoice_001.md
   "Ready to create invoice for $500 and send to customer@example.com"
   
5. YOU (Human)
   ↓
   Review the approval file
   ↓
   Move to /Approved/ (or /Rejected/)
   
6. ORCHESTRATOR
   ↓
   Detects approved file
   ↓
   Calls Odoo MCP: create_invoice()
   ↓
   Calls Email MCP: send_email()
   ↓
   Calls Facebook MCP: reply_to_comment()
   
7. RESULT
   ↓
   Invoice created in Odoo
   ↓
   Email sent to customer
   ↓
   Facebook reply posted
   ↓
   All logged in /Logs/
   ↓
   Files moved to /Done/
```

---

### **Example 2: Weekly CEO Briefing (Automatic)**

```
EVERY MONDAY AT 7 AM:

1. CEO BRIEFING GENERATOR
   ↓
   Reads Odoo accounting data
   - MTD Revenue
   - Unpaid invoices
   - Accounts receivable
   ↓
   Reads Facebook insights
   - Post performance
   - Engagement metrics
   ↓
   Reads /Done/ folder
   - Tasks completed this week
   
2. GENERATES REPORT
   ↓
   Creates: /Briefings/2026-03-17_Weekly_CEO_Briefing.md
   
   Includes:
   - Revenue: $5,000 MTD
   - Tasks completed: 15
   - Social media: 3 posts, 250 engagements
   - Bottlenecks: Invoice processing slow
   - Suggestions: Send payment reminders
   
3. YOU READ BRIEFING
   ↓
   Open Obsidian
   ↓
   Read Briefings/2026-03-17_Weekly_CEO_Briefing.md
   ↓
   Get complete business overview in 2 minutes
```

---

### **Example 3: Email Triage (Automatic)**

```
1. GMAIL WATCHER (every 2 min)
   ↓
   Checks Gmail for unread important emails
   ↓
   Filters by keywords: urgent, invoice, payment
   ↓
   Creates: /Needs_Action/EMAIL_12345.md
   
2. CLAUDE CODE
   ↓
   Reads email content
   ↓
   Drafts response
   ↓
   Creates: /Pending_Approval/APPROVAL_email_reply_001.md
   
3. YOU APPROVE
   ↓
   Review draft
   ↓
   Move to /Approved/
   
4. EMAIL MCP
   ↓
   Sends email
   ↓
   Logs action
   ↓
   Moves to /Done/
```

---

## 📁 Folder Structure & Purpose

```
AI_Employee_Vault/
│
├── Dashboard.md              ← Real-time status (open in Obsidian)
├── Company_Handbook.md       ← Your business rules
├── Business_Goals.md         ← Your targets & objectives
│
├── Needs_Action/             ← NEW! Items needing attention
│   ├── FACEBOOK_comment_*.md ← Facebook comments detected
│   ├── EMAIL_*.md            ← New emails
│   └── FILE_*.md             ← Dropped files
│
├── Plans/                    ← Claude's action plans
│   └── PLAN_*.md             ← Multi-step task plans
│
├── Pending_Approval/         ← WAITING for your approval
│   └── APPROVAL_*.md         ← Move to Approved or Rejected
│
├── Approved/                 ← YOU approved - will execute
│   └── *.md                  ← Orchestrator executes these
│
├── Done/                     ← COMPLETED tasks
│   └── *.md                  ← Archive of completed work
│
├── Briefings/                ← CEO reports
│   └── YYYY-MM-DD_*.md       ← Weekly briefings
│
├── Logs/                     ← Audit trail
│   ├── audit_*.json          ← Daily action logs
│   └── orchestrator_*.log    ← System logs
│
└── Accounting/               ← Odoo data cache
    └── invoices_*.md         ← Invoice records
```

---

## 🎮 How YOU Interact with the System

### **Your Daily Workflow (5 minutes)**

```
MORNING CHECK (2 min):
1. Open Obsidian
2. Open Dashboard.md
3. Check:
   - Pending tasks count
   - Awaiting approval count
   - Today's completed tasks

APPROVALS (3 min):
1. Check /Pending_Approval/ folder
2. Review each approval file
3. Move to:
   - /Approved/  (to execute)
   - /Rejected/  (to cancel)

WEEKLY (15 min):
1. Monday 7 AM: Read CEO Briefing
2. Review business metrics
3. Adjust goals if needed
```

---

## 🚀 Starting Your AI Employee

### **Daily Startup (Keep Running)**

Open these in separate terminals or use the batch files:

```powershell
# Terminal 1: Facebook MCP Server
python mcp_servers\facebook_mcp_simple.py --port 8812

# Terminal 2: Facebook Watcher
python watchers\facebook_watcher.py . --page-token YOUR_TOKEN --interval 300

# Terminal 3: Gmail Watcher
python watchers\gmail_watcher.py .

# Terminal 4: Orchestrator
python orchestrator.py . --continuous --interval 60
```

### **Or Use Batch Files (Easier)**

```powershell
# Double-click these files:
start-facebook-mcp.bat       # Start Facebook server
start-facebook-watcher.bat   # Start comment monitor
start-orchestrator.bat       # Start main orchestrator
```

---

## 📊 What Happens When (Timeline)

```
8:00 AM  - Gmail Watcher checks for new emails
8:02 AM  - Gmail Watcher checks again
8:05 AM  - Facebook Watcher checks for comments
8:04 AM  - Orchestrator processes any pending items
8:05 AM  - Orchestrator executes approved actions
8:06 AM  - Gmail Watcher checks again
... (repeats all day)

Monday 7 AM - CEO Briefing generated automatically
```

---

## 🎯 Real Use Cases

### **Use Case 1: Social Media Customer Service**

**Scenario:** Customer complains on Facebook

```
Customer: "Your product quality is terrible!"
     ↓
Watcher detects (keyword: terrible)
     ↓
Creates urgent action file
     ↓
Claude drafts empathetic response
     ↓
You approve
     ↓
Reply posted within 10 minutes
```

**Result:** Fast customer service, no manual monitoring!

---

### **Use Case 2: Invoice Generation**

**Scenario:** Customer emails: "Send me invoice for order #123"

```
Gmail Watcher detects email
     ↓
Claude reads and understands
     ↓
Checks Odoo for order details
     ↓
Creates invoice in Odoo
     ↓
Emails invoice to customer
     ↓
Records payment tracking
```

**Result:** Automated invoicing, faster payment!

---

### **Use Case 3: Business Intelligence**

**Scenario:** You want to know monthly revenue

```
Open Obsidian
     ↓
Read Briefings/latest_ceo_briefing.md
     ↓
See: "MTD Revenue: $12,500"
     ↓
Also see: "Top performing post: 500 engagements"
     ↓
Also see: "15 unpaid invoices totaling $8,000"
```

**Result:** Complete business overview in 2 minutes!

---

## 🔧 Troubleshooting Quick Guide

| Problem | Solution |
|---------|----------|
| Watcher not creating files | Check API credentials, restart watcher |
| Posts not appearing on Facebook | Check token permissions, restart MCP server |
| Invoices not creating in Odoo | Check Odoo container running |
| Too many approval files | Adjust Company_Handbook auto-approve rules |
| Dashboard not updating | Restart orchestrator |

---

## 📈 Next Steps to Maximize Value

### **Week 1: Monitor & Tune**
- [ ] Run system for 1 week
- [ ] Review approval patterns
- [ ] Adjust watcher intervals if needed
- [ ] Update Company_Handbook.md with your rules

### **Week 2: Automate More**
- [ ] Add more keywords to watchers
- [ ] Create email templates
- [ ] Set up auto-approval for low-risk actions
- [ ] Schedule CEO briefing for Monday mornings

### **Week 3: Expand**
- [ ] Add Instagram posting
- [ ] Integrate payment gateway
- [ ] Connect more social accounts
- [ ] Add Twitter/X integration

### **Week 4: Optimize**
- [ ] Review audit logs
- [ ] Identify bottlenecks
- [ ] Create standard operating procedures
- [ ] Plan Platinum Tier (cloud deployment)

---

## 🎓 Key Concepts

### **Human-in-the-Loop (HITL)**
- AI NEVER takes sensitive actions without approval
- You review ALL posts, emails, payments before sending
- Approval = Move file from `/Pending_Approval/` to `/Approved/`

### **Watcher Pattern**
- Lightweight Python scripts run continuously
- Poll external services (Facebook, Gmail)
- Create action files when something needs attention

### **MCP Servers**
- HTTP servers that expose tools
- Claude calls these tools to take actions
- Each server handles one domain (Facebook, Email, Odoo)

### **Ralph Wiggum Loop**
- Keeps Claude working until task is complete
- Automatically retries if task fails
- Prevents "lazy agent" problem

---

## 🆘 Quick Reference

### **Check System Status**
```powershell
# Is MCP server running?
curl http://localhost:8812/health

# Is watcher running?
tasklist | findstr python

# Check for pending items
dir Needs_Action\*.md

# Check for approvals needed
dir Pending_Approval\*.md
```

### **Common Actions**
```powershell
# Approve all pending actions
move Pending_Approval\*.md Approved\

# Check what was completed today
dir Done\*.md

# View audit logs
type Logs\audit_*.json
```

---

*AI Employee System Guide v1.0*  
**Gold Tier - Complete Integration**  
**Date:** March 17, 2026
