"""
Create Invoice in Your Odoo

Creates an invoice using your actual Odoo credentials.

Usage:
    python create_invoice.py
"""

import requests
import json
from datetime import date, timedelta

# Your Odoo credentials
ODOO_URL = "http://localhost:8069"
ODOO_DB = "ai_employee"
ODOO_USER = "faizee956@gmail.com"
ODOO_PASSWORD = "admin"

print("\n" + "="*60)
print("  CREATE INVOICE IN ODOO")
print("="*60)

# Step 1: Authenticate
print("\n1. Authenticating with Odoo...")
auth_url = f"{ODOO_URL}/web/session/authenticate"
auth_data = {
    "jsonrpc": "2.0",
    "method": "call",
    "params": {
        "db": ODOO_DB,
        "login": ODOO_USER,
        "password": ODOO_PASSWORD,
        "context": {}
    },
    "id": 1
}

session = requests.Session()
response = session.post(auth_url, json=auth_data, timeout=30)
result = response.json()

if "result" not in result or not result["result"].get("uid"):
    print(f"   ❌ Authentication failed!")
    print(f"   Error: {result}")
    print("\n   💡 Check your credentials:")
    print(f"      Database: {ODOO_DB}")
    print(f"      User: {ODOO_USER}")
    print(f"      Password: {ODOO_PASSWORD}")
    exit(1)

uid = result["result"]["uid"]
print(f"   ✅ Authenticated as user ID: {uid}")

# Step 2: Create a customer (if not exists)
print("\n2. Creating/finding customer...")

# Try to find existing customer
search_url = f"{ODOO_URL}/web/dataset/call_kw"
search_data = {
    "jsonrpc": "2.0",
    "method": "call",
    "params": {
        "model": "res.partner",
        "method": "search_read",
        "args": [[["email", "=", "test@example.com"]]],
        "kwargs": {"fields": ["id", "name", "email"], "limit": 1}
    },
    "id": 2
}

response = session.post(search_url, json=search_data, timeout=30)
result = response.json()

if result.get("result") and len(result["result"]) > 0:
    customer = result["result"][0]
    partner_id = customer["id"]
    print(f"   ✅ Using existing customer: {customer['name']} (ID: {partner_id})")
else:
    # Create new customer
    create_customer_data = {
        "jsonrpc": "2.0",
        "method": "call",
        "params": {
            "model": "res.partner",
            "method": "create",
            "args": [{
                "name": "Test Customer",
                "email": "test@example.com",
                "phone": "+1234567890",
                "street": "123 Test Street",
                "city": "Test City"
            }],
            "kwargs": {}
        },
        "id": 3
    }
    
    response = session.post(search_url, json=create_customer_data, timeout=30)
    result = response.json()
    
    if result.get("result"):
        partner_id = result["result"]
        print(f"   ✅ Customer created! ID: {partner_id}")
    else:
        print(f"   ❌ Could not create customer: {result}")
        exit(1)

# Step 3: Create a product (if not exists)
print("\n3. Creating/finding product...")

search_product_data = {
    "jsonrpc": "2.0",
    "method": "call",
    "params": {
        "model": "product.template",
        "method": "search_read",
        "args": [[["name", "=ilike", "Consulting"]]],
        "kwargs": {"fields": ["id", "name", "list_price"], "limit": 1}
    },
    "id": 4
}

response = session.post(search_url, json=search_product_data, timeout=30)
result = response.json()

if result.get("result") and len(result["result"]) > 0:
    product = result["result"][0]
    product_id = product["id"]
    print(f"   ✅ Using existing product: {product['name']} (ID: {product_id})")
else:
    # Create new product
    create_product_data = {
        "jsonrpc": "2.0",
        "method": "call",
        "params": {
            "model": "product.template",
            "method": "create",
            "args": [{
                "name": "Consulting Service",
                "type": "service",
                "list_price": 100.0,
                "standard_price": 0.0
            }],
            "kwargs": {}
        },
        "id": 5
    }
    
    response = session.post(search_url, json=create_product_data, timeout=30)
    result = response.json()
    
    if result.get("result"):
        product_id = result["result"]
        print(f"   ✅ Product created! ID: {product_id}")
    else:
        print(f"   ⚠️  Could not create product, using default")
        product_id = 1  # Default product

# Step 4: Create Invoice
print("\n4. Creating invoice...")

invoice_date = date.today().isoformat()
due_date = (date.today() + timedelta(days=30)).isoformat()

create_invoice_data = {
    "jsonrpc": "2.0",
    "method": "call",
    "params": {
        "model": "account.move",
        "method": "create",
        "args": [{
            "move_type": "out_invoice",
            "partner_id": partner_id,
            "invoice_date": invoice_date,
            "invoice_date_due": due_date,
            "invoice_line_ids": [
                [0, 0, {
                    "product_id": product_id,
                    "quantity": 2,
                    "price_unit": 100.0,
                    "name": "Consulting Service"
                }]
            ]
        }],
        "kwargs": {}
    },
    "id": 6
}

response = session.post(search_url, json=create_invoice_data, timeout=30)
result = response.json()

if result.get("result"):
    invoice_id = result["result"]
    print(f"   ✅ Invoice created! ID: {invoice_id}")
    
    # Get invoice details
    get_invoice_data = {
        "jsonrpc": "2.0",
        "method": "call",
        "params": {
            "model": "account.move",
            "method": "search_read",
            "args": [[["id", "=", invoice_id]]],
            "kwargs": {"fields": ["name", "invoice_date", "amount_total", "state"]}
        },
        "id": 7
    }
    
    response = session.post(search_url, json=get_invoice_data, timeout=30)
    result = response.json()
    
    if result.get("result"):
        invoice = result["result"][0]
        print(f"\n   📄 INVOICE DETAILS:")
        print(f"      Invoice Number: {invoice.get('name', 'N/A')}")
        print(f"      Date: {invoice.get('invoice_date', 'N/A')}")
        print(f"      Amount: ${invoice.get('amount_total', 0):,.2f}")
        print(f"      Status: {invoice.get('state', 'draft')}")
        
        # Step 5: Confirm Invoice
        print("\n5. Confirming invoice...")
        
        confirm_data = {
            "jsonrpc": "2.0",
            "method": "call",
            "params": {
                "model": "account.move",
                "method": "action_post",
                "args": [[invoice_id]],
                "kwargs": {}
            },
            "id": 8
        }
        
        response = session.post(search_url, json=confirm_data, timeout=30)
        result = response.json()
        
        if result.get("result") is not None:
            print(f"   ✅ Invoice confirmed and posted!")
        else:
            print(f"   ⚠️  Invoice might already be confirmed")
        
        print("\n" + "="*60)
        print("  ✅ INVOICE CREATED SUCCESSFULLY!")
        print("="*60)
        print(f"\n💡 View invoice in Odoo:")
        print(f"   http://localhost:8069/odoo/customer-invoices")
        print(f"   Look for: {invoice.get('name', 'N/A')}")
        
        print(f"\n💡 Next steps:")
        print(f"   1. Open Odoo and review the invoice")
        print(f"   2. Click 'Send & Print' to email customer")
        print(f"   3. Record payment when received")
        
    else:
        print(f"   ❌ Could not get invoice details: {result}")
else:
    print(f"   ❌ Invoice creation failed: {result}")

print("\n" + "="*60)
