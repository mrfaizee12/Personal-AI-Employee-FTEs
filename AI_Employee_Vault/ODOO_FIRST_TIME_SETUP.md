# Odoo First-Time Setup

**Complete your Odoo installation**

---

## ✅ Current Status

- **Odoo Server:** ✅ Running (Docker)
- **Web Interface:** ✅ Accessible at http://localhost:8069
- **MCP Server:** ✅ Running on port 8811
- **Authentication:** ⚠️  Needs password setup

---

## 🔑 Step 1: Set Admin Password

### **Option A: First-Time Setup Wizard**

1. **Open Odoo in browser:**
   ```
   http://localhost:8069
   ```

2. **You'll see the setup wizard**

3. **Create your database:**
   - **Database Name:** odoo
   - **Email:** your-email@example.com
   - **Password:** Choose a secure password
   - **Confirm Password:** (same)

4. **Click "Create Database"**

5. **Odoo will create the database**

6. **Select Apps to Install:**
   - ✅ **Invoicing** (you already activated this!)
   - ✅ Accounting (optional)
   - ✅ Contacts (recommended)

7. **Click "Install"**

8. **You're now logged in as admin!**

---

### **Option B: Set Password via Command**

If you already have a database:

```powershell
# Get into Odoo container
docker exec -it odoo_community bash

# Set admin password (inside container)
odoo shell

# In Python shell:
env['res.users'].search([('login', '=', 'admin')]).write({'password': 'your_new_password'})
exit
```

---

## 🔧 Step 2: Update .env File

After setting your password:

1. **Open `.env` file:**
   ```
   G:\gitub-desktop\Personal-AI-Employee-FTEs\AI_Employee_Vault\.env
   ```

2. **Update the Odoo password:**
   ```
   ODOO_PASSWORD=your_new_password
   ```

3. **Save the file**

---

## ✅ Step 3: Test Connection

```powershell
python test_odoo_connection.py
```

Expected output:
```
✅ Connected to Odoo successfully!
   User ID: 2
   Database: odoo
```

---

## 📊 Step 4: Install Invoicing Module (if not done)

1. **Open Odoo:** http://localhost:8069

2. **Login as admin**

3. **Go to Apps**

4. **Search for "Invoicing"**

5. **Click "Install"** on Invoicing app

6. **Wait for installation** (2-3 minutes)

7. **You'll see "Invoicing" in main menu**

---

## 🎯 Step 5: Configure Invoicing

### **Set Your Company Details**

1. **Go to:** Invoicing → Configuration → Settings

2. **Fill in:**
   - Company Name
   - Address
   - Email
   - Phone
   - Tax ID (if applicable)

3. **Click "Save"**

### **Set Invoice Sequence**

1. **Go to:** Invoicing → Configuration → Settings

2. **Scroll to "Invoices"**

3. **Set sequence prefix** (e.g., INV)

4. **Save**

---

## 🧪 Step 6: Create Test Invoice

```powershell
python test_odoo_invoice.py
```

This will:
1. Create a test customer
2. Create a test product
3. Create an invoice
4. Confirm the invoice

---

## 🎨 Customize Invoice Template

1. **Go to:** Invoicing → Configuration → Settings

2. **Enable "Customize Invoice Layout"**

3. **Go to:** Invoicing → Configuration → Invoice Layout

4. **Customize:**
   - Company logo
   - Colors
   - Terms & conditions
   - Footer text

5. **Save**

---

## 📧 Configure Email for Invoices

To send invoices via email:

### **Option 1: Use Gmail MCP (Recommended)**

Your AI Employee already has Gmail integration!

When invoice is created:
```
AI Employee → Creates invoice in Odoo
           ↓
         Drafts email with invoice PDF
           ↓
         You approve
           ↓
         Gmail MCP sends email
```

### **Option 2: Configure Odoo Email**

1. **Go to:** Settings → Technical → Outgoing Mail Servers

2. **Create:**
   - SMTP Server: smtp.gmail.com
   - Port: 587
   - Connection: STARTTLS
   - Username: your-gmail@gmail.com
   - Password: your-app-password

3. **Test connection**

4. **Save**

---

## 🔍 Troubleshooting

### **Error: "Database does not exist"**

**Solution:**
```powershell
# Access Odoo web interface
http://localhost:8069

# Create database via wizard
```

### **Error: "Authentication failed"**

**Solution:**
1. Check password in `.env` file
2. Reset password via Odoo shell (see Option B above)
3. Restart Odoo MCP server

### **Error: "Invoicing module not installed"**

**Solution:**
1. Login to Odoo
2. Go to Apps
3. Search "Invoicing"
4. Click Install

### **Odoo won't start**

**Solution:**
```powershell
# Check Docker containers
docker-compose ps

# View logs
docker-compose logs web

# Restart
docker-compose restart

# Or recreate
docker-compose down
docker-compose up -d
```

---

## 📚 Quick Reference

| Task | Command/URL |
|------|-------------|
| Access Odoo | http://localhost:8069 |
| Start Odoo | `cd odoo && docker-compose up -d` |
| Stop Odoo | `cd odoo && docker-compose down` |
| View Logs | `docker-compose logs -f` |
| Test Connection | `python test_odoo_connection.py` |
| Create Invoice | `python test_odoo_invoice.py` |
| Start MCP Server | `python mcp_servers\odoo_mcp_simple.py --port 8811` |

---

## ✅ Setup Checklist

- [ ] Odoo Docker containers running
- [ ] Web interface accessible
- [ ] Database created
- [ ] Admin password set
- [ ] .env file updated with password
- [ ] Invoicing module installed
- [ ] Company details configured
- [ ] Test invoice created successfully

---

*Odoo First-Time Setup Guide*  
**AI Employee Gold Tier**  
**Date:** March 17, 2026
