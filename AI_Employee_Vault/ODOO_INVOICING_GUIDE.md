# Odoo Invoicing Guide

**Complete Guide to Creating & Managing Invoices with AI Employee**

---

## ✅ Your Odoo Status

- **Odoo Version:** Community 19.0 (Docker)
- **Access:** http://localhost:8069
- **Database:** odoo
- **User:** admin
- **Module:** Invoicing (Activated)

---

## 🚀 Quick Start: Create Your First Invoice

### **Option 1: Via Odoo Web Interface (Manual)**

1. **Open Odoo in browser:**
   ```
   http://localhost:8069
   ```

2. **Login:**
   - Email: admin
   - Password: (your password)

3. **Click on "Invoicing" app**

4. **Click "Create"** to make new invoice

5. **Fill in details:**
   - Customer: Select or create new
   - Invoice Date: Today
   - Due Date: (auto-calculated)
   - Products/Services: Add line items

6. **Click "Confirm"** to post invoice

7. **Click "Send & Print"** to email customer

---

### **Option 2: Via MCP Server (Automated)**

This is how your AI Employee creates invoices automatically!

#### **Step 1: Make Sure Odoo MCP Server is Running**

```powershell
# Terminal 1: Start Odoo MCP Server
python mcp_servers\odoo_mcp.py --http-port 8811
```

Or use batch file:
```
start-odoo-mcp.bat
```

#### **Step 2: Test Connection**

```powershell
python test_odoo_connection.py
```

Expected output:
```
✅ Connected to Odoo
   Database: odoo
   User: admin
```

#### **Step 3: Create Invoice via Script**

```powershell
python test_odoo_invoice.py
```

---

## 📝 Creating Invoices - Step by Step

### **Step 1: Create a Customer (Partner)**

Before creating invoice, you need a customer in Odoo.

**Via Web Interface:**
1. Go to Invoicing → Customers
2. Click "Create"
3. Fill in:
   - Company Name / Customer Name
   - Email
   - Phone
   - Address
4. Save

**Via MCP Server:**
```python
import requests

url = "http://localhost:8811/"
payload = {
    "tool": "odoo_create_partner",
    "params": {
        "name": "John Doe",
        "email": "john@example.com",
        "phone": "+1234567890",
        "street": "123 Main St",
        "city": "New York",
        "country": "United States"
    }
}

response = requests.post(url, json=payload)
result = response.json()

if result.get("status") == "created":
    print(f"✅ Customer created! ID: {result['partner_id']}")
else:
    print(f"❌ Error: {result.get('error')}")
```

---

### **Step 2: Create a Product/Service**

**Via Web Interface:**
1. Go to Invoicing → Products → Products
2. Click "Create"
3. Fill in:
   - Product Name: "Consulting Service"
   - Product Type: Service
   - Sales Price: $100
4. Save

**Via MCP Server:**
```python
payload = {
    "tool": "odoo_create_product",
    "params": {
        "name": "Consulting Service",
        "price": 100.0,
        "cost": 0.0,
        "category": "Services",
        "product_type": "service"
    }
}

response = requests.post("http://localhost:8811/", json=payload)
result = response.json()

if result.get("status") == "created":
    print(f"✅ Product created! ID: {result['product_id']}")
```

---

### **Step 3: Create Invoice**

**Via Web Interface:**
1. Go to Invoicing → Customers → Invoices
2. Click "Create"
3. Select Customer
4. Add invoice lines:
   - Product: Select product
   - Quantity: 1
   - Price: Auto-filled
5. Click "Confirm"

**Via MCP Server:**
```python
payload = {
    "tool": "odoo_create_invoice",
    "params": {
        "partner_id": 1,  # Customer ID
        "invoice_type": "out_invoice",
        "invoice_lines": [
            {
                "product_id": 1,
                "quantity": 2,
                "price": 100.0,
                "name": "Consulting Service"
            }
        ],
        "payment_term_days": 30
    }
}

response = requests.post("http://localhost:8811/", json=payload)
result = response.json()

if result.get("status") == "created":
    print(f"✅ Invoice created! ID: {result['invoice_id']}")
    print(f"Invoice Number: {result['invoice']['name']}")
    print(f"Total Amount: ${result['invoice']['amount_total']}")
else:
    print(f"❌ Error: {result.get('error')}")
```

---

### **Step 4: Confirm/Post Invoice**

An invoice starts as "Draft". You must confirm it to make it official.

**Via Web:**
1. Open the invoice
2. Click "Confirm"
3. Status changes to "Posted"

**Via MCP:**
```python
payload = {
    "tool": "odoo_confirm_invoice",
    "params": {
        "invoice_id": 1  # Your invoice ID
    }
}

response = requests.post("http://localhost:8811/", json=payload)
result = response.json()

if result.get("status") == "confirmed":
    print(f"✅ Invoice confirmed!")
```

---

### **Step 5: Send Invoice to Customer**

**Via Web:**
1. Open confirmed invoice
2. Click "Send & Print"
3. Email opens - click Send

**Via AI Employee (Automated):**
```
When invoice is created:
  ↓
Claude drafts email with invoice PDF
  ↓
Creates approval file
  ↓
You approve
  ↓
Email sent automatically via Gmail MCP
```

---

### **Step 6: Record Payment**

When customer pays:

**Via Web:**
1. Open invoice
2. Click "Register Payment"
3. Fill in:
   - Amount: (full or partial)
   - Payment Date: Today
   - Payment Method: Bank Transfer / Cash
4. Click "Create Payment"
5. Invoice status → "Paid"

**Via MCP:**
```python
payload = {
    "tool": "odoo_register_payment",
    "params": {
        "invoice_id": 1,
        "amount": 200.0,  # Full amount
        "payment_date": "2026-03-17",
        "payment_method": "manual"
    }
}

response = requests.post("http://localhost:8811/", json=payload)
result = response.json()

if result.get("status") == "payment_registered":
    print(f"✅ Payment recorded!")
```

---

## 🎯 Complete AI Employee Invoice Workflow

### **Customer Requests Invoice on Facebook**

```
1. Customer comments: "Can I get an invoice?"
   ↓
2. Facebook Watcher detects keyword "invoice"
   ↓
3. Creates: Needs_Action/FACEBOOK_comment_123.md
   ↓
4. Claude reads and understands request
   ↓
5. Checks Odoo for customer details
   ↓
6. Creates invoice in Odoo via MCP
   ↓
7. Creates approval file:
      Pending_Approval/APPROVAL_invoice_001.md
      "Ready to create invoice for $500 for John Doe"
   ↓
8. YOU review and move to Approved/
   ↓
9. Odoo MCP creates invoice
   ↓
10. Email MCP sends invoice to customer
    ↓
11. Facebook MCP replies to comment:
      "Hi! I've just sent your invoice to your email."
    ↓
12. All logged in /Logs/
    ↓
13. Task moved to /Done/
```

---

## 📊 View Invoice Reports

### **Get List of Invoices**

```python
payload = {
    "tool": "odoo_get_invoices",
    "params": {
        "state": "posted",
        "limit": 10
    }
}

response = requests.post("http://localhost:8811/", json=payload)
result = response.json()

print(f"Found {result['count']} invoices:")
for invoice in result['invoices']:
    print(f"  - {invoice['name']}: ${invoice['amount_total']} ({invoice['state']})")
```

### **Get Accounting Summary**

```python
payload = {
    "tool": "odoo_get_account_summary",
    "params": {}
}

response = requests.post("http://localhost:8811/", json=payload)
result = response.json()

if result.get("status") == "success":
    summary = result["summary"]
    print(f"💰 Accounting Summary:")
    print(f"   Total Receivables: ${summary['total_receivables']:,.2f}")
    print(f"   Total Payables: ${summary['total_payables']:,.2f}")
    print(f"   Monthly Revenue: ${summary['monthly_revenue']:,.2f}")
    print(f"   Unpaid Invoices: {summary['unpaid_invoices']}")
```

---

## 🛠️ Test Scripts Created for You

### **1. Test Odoo Connection**

```powershell
python test_odoo_connection.py
```

### **2. Create Test Invoice**

```powershell
python test_odoo_invoice.py
```

### **3. View All Invoices**

```powershell
python test_odoo_view_invoices.py
```

---

## 📁 Invoice Status Flow

```
Draft → Confirm → Posted → (Send) → (Payment) → Paid
                 ↓                        ↓
              Sent                   Partial Paid
```

**Status Meanings:**
- **Draft:** Invoice created but not official
- **Posted:** Confirmed - official invoice
- **Sent:** Emailed to customer
- **Paid:** Fully paid
- **In Payment:** Partially paid
- **Cancelled:** Voided

---

## ⚡ Quick Commands

```powershell
# Start Odoo MCP Server
python mcp_servers\odoo_mcp.py --http-port 8811

# Test connection
python test_odoo_connection.py

# Create invoice
python test_odoo_invoice.py

# View invoices
python test_odoo_view_invoices.py

# Get accounting summary
python test_odoo_summary.py
```

---

## 🔧 Troubleshooting

### **Error: "Cannot connect to Odoo"**

**Solution:**
```powershell
# Check if Odoo is running
docker-compose ps

# If not running, start it
cd odoo
docker-compose up -d

# Access Odoo to verify
# http://localhost:8069
```

### **Error: "Authentication failed"**

**Solution:**
1. Check credentials in `.env` file
2. Verify you can login via web interface
3. Restart Odoo MCP server

### **Error: "Partner not found"**

**Solution:**
- Create customer first using `odoo_create_partner`
- Or create via web interface: Invoicing → Customers → Create

### **Error: "Product not found"**

**Solution:**
- Create product first using `odoo_create_product`
- Or create via web: Invoicing → Products → Create

---

## 📚 Odoo Web Interface Quick Guide

### **Main Sections**

| Section | Purpose |
|---------|---------|
| **Dashboard** | Overview of income/expenses |
| **Customers** | Customer database |
| **Vendors** | Supplier database |
| **Invoices** | Customer invoices |
| **Bills** | Vendor bills |
| **Products** | Products & services |
| **Reporting** | Financial reports |

### **Common Actions**

| Action | Path |
|--------|------|
| Create Invoice | Invoicing → Customers → Invoices → Create |
| View Customers | Invoicing → Customers → Customers |
| Add Product | Invoicing → Products → Products → Create |
| Record Payment | Open Invoice → Register Payment |
| Send Invoice | Open Invoice → Send & Print |
| View Reports | Invoicing → Reporting → Invoices |

---

## 🎯 Invoice Numbering

Odoo auto-generates invoice numbers:
- Format: `INV/2026/0001`
- Sequence resets every year
- Cannot duplicate numbers

**To customize:**
1. Go to Settings → Technical → Sequences
2. Find "Customer Invoice"
3. Edit prefix/suffix

---

## 💡 Pro Tips

### **1. Invoice Templates**

Create invoice templates for common scenarios:
- Consulting services
- Product sales
- Retainer fees

### **2. Payment Terms**

Set default payment terms:
- Net 30 (due in 30 days)
- Net 15
- Due on receipt

### **3. Automatic Reminders**

Set up payment reminders:
1. Settings → Configure Invoicing
2. Enable "Payment Reminders"
3. Set reminder schedule

### **4. Recurring Invoices**

For subscription customers:
1. Use Odoo Subscriptions module
2. Auto-generate invoices monthly
3. Auto-send to customer

---

## 📞 Integration with AI Employee

### **Auto-Create Invoice When:**

- Customer emails request
- Facebook comment mentions "invoice"
- Order completed in system
- Subscription renewal date

### **Auto-Send Invoice When:**

- Invoice confirmed
- Customer email on file
- Approval granted

### **Auto-Followup When:**

- Invoice overdue by 7 days
- Invoice overdue by 30 days
- Payment partially received

---

*Odoo Invoicing Guide v1.0*  
**AI Employee Gold Tier**  
**Date:** March 17, 2026
