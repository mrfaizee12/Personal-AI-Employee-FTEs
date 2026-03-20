"""
Create Test Invoice in Odoo

Creates a sample invoice to test your Odoo integration.

Usage:
    python test_odoo_invoice.py
"""

import requests
import json
import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file
env_path = Path(__file__).parent / '.env'
if env_path.exists():
    load_dotenv(str(env_path))

# Configuration
MCP_URL = "http://localhost:8811/"
ODOO_USER = os.getenv('ODOO_USER', 'admin')
ODOO_PASSWORD = os.getenv('ODOO_PASSWORD', 'admin')

print("\n" + "="*60)
print("  CREATE TEST INVOICE")
print("="*60)

# Step 1: Connect to Odoo
print("\n1. Connecting to Odoo...")
connect_payload = {
    "tool": "odoo_connect",
    "params": {
        "host": "localhost",
        "port": 8069,
        "db": "odoo",
        "username": ODOO_USER,
        "password": ODOO_PASSWORD
    }
}

try:
    response = requests.post(MCP_URL, json=connect_payload, timeout=30)
    result = response.json()
    
    if result.get("status") != "connected":
        print(f"   ❌ Connection failed: {result.get('error')}")
        print("\n   💡 Make sure Odoo MCP server is running:")
        print("      python mcp_servers\\odoo_mcp.py --http-port 8811")
        exit(1)
    
    print(f"   ✅ Connected to Odoo")
    
    # Step 2: Create or find a customer
    print("\n2. Creating test customer...")
    customer_payload = {
        "tool": "odoo_create_partner",
        "params": {
            "name": "Test Customer",
            "email": "test@example.com",
            "phone": "+1234567890",
            "street": "123 Test Street",
            "city": "Test City",
            "country": "United States"
        }
    }
    
    response = requests.post(MCP_URL, json=customer_payload, timeout=30)
    customer_result = response.json()
    
    if customer_result.get("status") == "created":
        partner_id = customer_result.get("partner_id")
        print(f"   ✅ Customer created! ID: {partner_id}")
    else:
        # Try to find existing customer
        print("   ⚠️  Could not create customer, trying to find existing...")
        partners_payload = {
            "tool": "odoo_get_partners",
            "params": {"search": "Test", "limit": 1}
        }
        response = requests.post(MCP_URL, json=partners_payload, timeout=30)
        partners_result = response.json()
        
        if partners_result.get("count") > 0:
            partner_id = partners_result["partners"][0]["id"]
            print(f"   ✅ Using existing customer: {partners_result['partners'][0]['name']} (ID: {partner_id})")
        else:
            print("   ❌ No customer found. Please create one manually in Odoo web interface.")
            print("      http://localhost:8069")
            exit(1)
    
    # Step 3: Create or find a product
    print("\n3. Creating test product...")
    product_payload = {
        "tool": "odoo_create_product",
        "params": {
            "name": "Test Service",
            "price": 100.0,
            "cost": 0.0,
            "category": "Services",
            "product_type": "service"
        }
    }
    
    response = requests.post(MCP_URL, json=product_payload, timeout=30)
    product_result = response.json()
    
    if product_result.get("status") == "created":
        product_id = product_result.get("product_id")
        print(f"   ✅ Product created! ID: {product_id}")
    else:
        # Try to find existing product
        print("   ⚠️  Could not create product, trying to find existing...")
        products_payload = {
            "tool": "odoo_get_products",
            "params": {"search": "Test", "limit": 1}
        }
        response = requests.post(MCP_URL, json=products_payload, timeout=30)
        products_result = response.json()
        
        if products_result.get("count") > 0:
            product_id = products_result["products"][0]["id"]
            print(f"   ✅ Using existing product: {products_result['products'][0]['name']} (ID: {product_id})")
        else:
            print("   ❌ No product found. Please create one manually in Odoo.")
            exit(1)
    
    # Step 4: Create invoice
    print("\n4. Creating invoice...")
    invoice_payload = {
        "tool": "odoo_create_invoice",
        "params": {
            "partner_id": partner_id,
            "product_id": product_id,
            "invoice_type": "out_invoice",
            "invoice_lines": [
                {
                    "product_id": product_id,
                    "quantity": 2,
                    "price": 100.0,
                    "name": "Test Service"
                }
            ],
            "payment_term_days": 30
        }
    }
    
    response = requests.post(MCP_URL, json=invoice_payload, timeout=30)
    invoice_result = response.json()
    
    if invoice_result.get("status") == "created":
        invoice_id = invoice_result.get("invoice_id")
        invoice_data = invoice_result.get("invoice", {})
        
        print(f"   ✅ Invoice created successfully!")
        print(f"   Invoice ID: {invoice_id}")
        print(f"   Invoice Number: {invoice_data.get('name', 'N/A')}")
        print(f"   Total Amount: ${invoice_data.get('amount_total', 0):,.2f}")
        print(f"   Status: {invoice_data.get('state', 'draft')}")
        print(f"   Due Date: {invoice_data.get('invoice_date_due', 'N/A')}")
        
        # Step 5: Confirm invoice
        print("\n5. Confirming invoice...")
        confirm_payload = {
            "tool": "odoo_confirm_invoice",
            "params": {"invoice_id": invoice_id}
        }
        
        response = requests.post(MCP_URL, json=confirm_payload, timeout=30)
        confirm_result = response.json()
        
        if confirm_result.get("status") == "confirmed":
            print(f"   ✅ Invoice confirmed and posted!")
        else:
            print(f"   ⚠️  Could not confirm: {confirm_result.get('error')}")
        
        print("\n" + "="*60)
        print("  ✅ INVOICE CREATED SUCCESSFULLY!")
        print("="*60)
        print(f"\n💡 View invoice in Odoo:")
        print(f"   http://localhost:8069")
        print(f"   Go to: Invoicing → Customers → Invoices")
        print(f"   Find: {invoice_data.get('name', 'N/A')}")
        
        print(f"\n💡 Next steps:")
        print(f"   1. Confirm invoice (if not auto-confirmed)")
        print(f"   2. Send to customer")
        print(f"   3. Record payment when received")
        
    else:
        print(f"   ❌ Invoice creation failed: {invoice_result.get('error')}")
        print("\n   💡 Make sure:")
        print("      - Customer exists")
        print("      - Product exists")
        print("      - Invoicing module is installed")
    
except requests.exceptions.ConnectionError:
    print("   ❌ Cannot connect to Odoo MCP Server")
    print("\n   💡 Start the MCP server:")
    print("      python mcp_servers\\odoo_mcp.py --http-port 8811")
except Exception as e:
    print(f"   ❌ Error: {e}")

print("\n" + "="*60)
