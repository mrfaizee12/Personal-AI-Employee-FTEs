"""
Test Odoo Connection

Verifies your Odoo ERP is running and accessible.

Usage:
    python test_odoo_connection.py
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
    print(f"✅ Loaded .env: {env_path}")
else:
    print(f"⚠️  .env not found")

# Get Odoo credentials from environment
ODOO_HOST = os.getenv('ODOO_HOST', 'localhost')
ODOO_PORT = os.getenv('ODOO_PORT', '8069')
ODOO_DB = os.getenv('ODOO_DB', 'odoo')
ODOO_USER = os.getenv('ODOO_USER', 'admin')
ODOO_PASSWORD = os.getenv('ODOO_PASSWORD', 'admin')

print("\n" + "="*60)
print("  ODOO CONNECTION TEST")
print("="*60)
print(f"\nConnection Details:")
print(f"  Host: {ODOO_HOST}:{ODOO_PORT}")
print(f"  Database: {ODOO_DB}")
print(f"  User: {ODOO_USER}")
print()

# Test 1: Check if Odoo web interface is accessible
print("1. Testing Odoo web interface...")
try:
    response = requests.get(f"http://{ODOO_HOST}:{ODOO_PORT}", timeout=10)
    if response.status_code == 200 and 'odoo' in response.text.lower():
        print("   ✅ Odoo web interface is accessible")
        print(f"   URL: http://{ODOO_HOST}:{ODOO_PORT}")
    else:
        print("   ⚠️  Web interface responded but doesn't look like Odoo")
except Exception as e:
    print(f"   ❌ Cannot reach Odoo: {e}")
    print("\n   💡 Make sure Odoo is running:")
    print("      cd odoo")
    print("      docker-compose up -d")
    exit(1)

# Test 2: Test Odoo MCP Server connection
print("\n2. Testing Odoo MCP Server...")
MCP_URL = "http://localhost:8811/"

try:
    # Test connection tool
    payload = {
        "tool": "odoo_connect",
        "params": {
            "host": ODOO_HOST,
            "port": int(ODOO_PORT),
            "db": ODOO_DB,
            "username": ODOO_USER,
            "password": ODOO_PASSWORD
        }
    }
    
    response = requests.post(MCP_URL, json=payload, timeout=30)
    result = response.json()
    
    if result.get("status") == "connected":
        print("   ✅ Connected to Odoo successfully!")
        print(f"   User ID: {result.get('uid')}")
        print(f"   Database: {result.get('db')}")
        
        # Test 3: Get accounting summary
        print("\n3. Testing accounting summary...")
        summary_payload = {
            "tool": "odoo_get_account_summary",
            "params": {}
        }
        
        summary_response = requests.post(MCP_URL, json=summary_payload, timeout=30)
        summary_result = summary_response.json()
        
        if summary_result.get("status") == "success":
            summary = summary_result.get("summary", {})
            print("   ✅ Accounting summary retrieved!")
            print(f"   Monthly Revenue: ${summary.get('monthly_revenue', 0):,.2f}")
            print(f"   Receivables: ${summary.get('total_receivables', 0):,.2f}")
            print(f"   Payables: ${summary.get('total_payables', 0):,.2f}")
        else:
            print(f"   ⚠️  Could not get summary: {summary_result.get('error')}")
        
        print("\n" + "="*60)
        print("  ✅ ODOO IS READY!")
        print("="*60)
        print("\n💡 Next steps:")
        print("   1. Create a customer: python test_odoo_create_customer.py")
        print("   2. Create a product: python test_odoo_create_product.py")
        print("   3. Create an invoice: python test_odoo_create_invoice.py")
        
    else:
        print(f"   ❌ Connection failed: {result.get('error')}")
        print("\n   💡 Make sure Odoo MCP server is running:")
        print("      python mcp_servers\\odoo_mcp.py --http-port 8811")
        
except requests.exceptions.ConnectionError:
    print("   ❌ Cannot connect to Odoo MCP Server")
    print("\n   💡 Start the MCP server:")
    print("      python mcp_servers\\odoo_mcp.py --http-port 8811")
except Exception as e:
    print(f"   ❌ Error: {e}")

print("\n" + "="*60)
