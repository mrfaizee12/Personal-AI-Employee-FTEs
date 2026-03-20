# Odoo Invoice - Complete Guide

**Your AI Employee Invoice System**

---

## ✅ Your Odoo Setup

| Setting | Value |
|---------|-------|
| **URL** | http://localhost:8069 |
| **Database** | ai_employee |
| **User** | faizee956@gmail.com |
| **Password** | admin |
| **Status** | ✅ Running & Working! |

---

## 🎯 How to Create Invoices

### **Method 1: Manual (Via Web Interface)**

1. **Open Odoo:** http://localhost:8069/odoo/customer-invoices

2. **Click "Create"**

3. **Select Customer** (or create new)

4. **Add Invoice Lines:**
   - Product/Service
   - Quantity
   - Price

5. **Click "Confirm"** to post

6. **Click "Send & Print"** to email

---

### **Method 2: Automated (Via Script)**

```powershell
python create_invoice.py
```

This automatically:
- Creates/finds customer
- Creates/finds product
- Creates invoice
- Confirms invoice

**Result:** Invoice ready in Odoo!

---

### **Method 3: AI Employee (Fully Automated)**

When customer emails: "I need an invoice"

```
Gmail Watcher detects email
     ↓
Claude reads and understands
     ↓
Creates invoice via Odoo MCP
     ↓
Creates approval file
     ↓
You approve (1 click)
     ↓
Invoice created & confirmed
     ↓
Email sent to customer
```

---

## 📊 Your Test Invoice

We just created a test invoice:

- **Customer:** Test Customer
- **Amount:** $234.00
- **Status:** Confirmed/Posted
- **Date:** March 19, 2026

**View it:** http://localhost:8069/odoo/customer-invoices

---

## 🔄 Complete Invoice Workflow

### **Scenario: Customer Orders Service**

```
1. Customer emails: "I want to order consulting service"
   
2. Gmail Watcher (every 2 min)
   ↓
   Detects email with order request
   ↓
   Creates: Needs_Action/EMAIL_order_123.md

3. Claude Code (Orchestrator)
   ↓
   Reads email
   ↓
   Understands: Customer wants invoice
   ↓
   Creates customer in Odoo (if new)
   ↓
   Creates invoice in Odoo
   ↓
   Amount: $234 (or from email)

4. HITL Approval
   ↓
   Creates: Pending_Approval/APPROVAL_invoice_001.md
   "Ready to send invoice for $234 to customer@email.com"

5. YOU (Human)
   ↓
   Review approval file
   ↓
   Move to Approved/ (or Rejected/)

6. Execution
   ↓
   Odoo MCP: Confirm invoice
   ↓
   Gmail MCP: Send email with PDF
   ↓
   Facebook MCP: Reply to comment (if from Facebook)

7. Result
   ↓
   Invoice sent to customer
   ↓
   Logged in /Logs/
   ↓
   Moved to /Done/
```

---

## 💡 Quick Commands

```powershell
# Create test invoice
python create_invoice.py

# View all invoices (via script)
python view_invoices.py

# Check accounting summary
python odoo_summary.py

# Start Odoo MCP Server
python mcp_servers\odoo_mcp_simple.py --port 8811
```

---

## 📁 Invoice Status Flow

```
Draft → Confirm → Posted → Sent → Paid
                 ↓          ↓
              Official   Emailed
```

**What each status means:**
- **Draft:** Can still edit
- **Posted:** Official invoice (can't edit)
- **Sent:** Emailed to customer
- **Paid:** Payment received

---

## 🎨 Customize Invoices

### **Add Your Logo**

1. Go to: http://localhost:8069
2. Settings → Company Settings
3. Upload logo
4. Save

### **Change Invoice Template**

1. Go to: Invoicing → Configuration → Settings
2. Enable "Customize Invoice Layout"
3. Go to: Invoicing → Configuration → Invoice Layout
4. Customize colors, footer, terms
5. Save

---

## 📧 Send Invoice via Email

### **Option 1: Manual (Odoo)**

1. Open invoice
2. Click "Send & Print"
3. Email opens
4. Click Send

### **Option 2: Automated (AI Employee)**

```
Invoice created
     ↓
Claude drafts email:
"Dear Customer,
Please find attached invoice #INV/2026/0001
for $234.00.
Payment due in 30 days.
Thank you!"
     ↓
You approve
     ↓
Gmail MCP sends email
```

---

## 💰 Record Payment

When customer pays:

### **Manual:**
1. Open invoice
2. Click "Register Payment"
3. Fill in amount & date
4. Click "Create Payment"
5. Status → Paid

### **Automated (Coming Soon):**
```
Payment detected in bank
     ↓
Odoo MCP matches to invoice
     ↓
Creates approval file
     ↓
You approve
     ↓
Payment recorded automatically
```

---

## 📊 View Invoice Reports

### **In Odoo Web:**
- Invoicing → Reporting → Invoices
- See: Total, Due, Overdue

### **Via Script:**
```powershell
python view_invoices.py
```

---

## ⚡ Pro Tips

### **1. Invoice Numbering**

Odoo auto-generates: INV/2026/0001, INV/2026/0002...

To customize:
- Settings → Technical → Sequences
- Edit "Customer Invoice"

### **2. Payment Terms**

Set default terms:
- Invoicing → Configuration → Settings
- Payment Terms: Net 30, Net 15, etc.

### **3. Recurring Invoices**

For subscription customers:
- Use Odoo Subscriptions module
- Auto-generate monthly

### **4. Automatic Reminders**

Set up payment reminders:
- Settings → Invoicing → Payment Reminders
- Schedule: 7 days, 30 days overdue

---

## 🔧 Troubleshooting

### **Error: "Database does not exist"**

**Solution:**
```
Database name is: ai_employee
(NOT ai_employee_db)
```

### **Error: "Authentication failed"**

**Solution:**
1. Check password in `.env` file
2. Verify you can login via web
3. Restart Odoo MCP server

### **Error: "Invoicing module not installed"**

**Solution:**
1. Login to Odoo
2. Go to Apps
3. Search "Invoicing"
4. Click Install

---

## 📚 Related Files

| File | Purpose |
|------|---------|
| `create_invoice.py` | Create invoice script |
| `.env` | Your Odoo credentials |
| `ODOO_INVOICING_GUIDE.md` | Detailed invoicing guide |
| `ODOO_FIRST_TIME_SETUP.md` | Initial setup guide |

---

## ✅ What's Working Now

- ✅ Odoo Docker running
- ✅ Database: ai_employee
- ✅ User authenticated
- ✅ Invoice created & confirmed
- ✅ Ready for production use!

---

*Odoo Invoice Guide for AI Employee*  
**Gold Tier - Complete Integration**  
**Date:** March 19, 2026
