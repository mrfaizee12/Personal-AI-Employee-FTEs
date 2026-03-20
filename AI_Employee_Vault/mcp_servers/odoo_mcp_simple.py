"""
Odoo MCP Server - Simple HTTP Version

Simple HTTP server for Odoo ERP integration.
Loads credentials from .env file.

Usage:
    python odoo_mcp_simple.py --port 8811
"""

import json
import requests
import argparse
import logging
import os
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler
from dotenv import load_dotenv

# Load .env file immediately
env_path = Path(__file__).parent.parent / '.env'
if env_path.exists():
    load_dotenv(str(env_path))
    print(f"✅ Loaded .env: {env_path}")
else:
    print(f"⚠️  .env not found")

logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger(__name__)


class OdooClient:
    """Simple Odoo XML-RPC/HTTP client."""
    
    def __init__(self, host='localhost', port=8069, db='odoo', user='admin', password='admin'):
        self.host = host
        self.port = port
        self.db = db
        self.user = user
        self.password = password
        self.uid = None
        self.url = f"http://{host}:{port}"
        self.session = requests.Session()
        
    def authenticate(self):
        """Authenticate with Odoo."""
        try:
            url = f"{self.url}/web/session/authenticate"
            payload = {
                "jsonrpc": "2.0",
                "method": "call",
                "params": {
                    "db": self.db,
                    "login": self.user,
                    "password": self.password,
                    "context": {}
                },
                "id": 1
            }
            
            response = self.session.post(url, json=payload, timeout=30)
            result = response.json()
            
            if "result" in result and result["result"].get("uid"):
                self.uid = result["result"]["uid"]
                logger.info(f"✅ Authenticated as user {self.uid}")
                return True
            return False
        except Exception as e:
            logger.error(f"Authentication error: {e}")
            return False
    
    def execute_kw(self, model, method, args=[], kwargs={}):
        """Execute a method on an Odoo model."""
        if not self.uid:
            if not self.authenticate():
                raise Exception("Not authenticated")
        
        url = f"{self.url}/web/dataset/call_kw"
        payload = {
            "jsonrpc": "2.0",
            "method": "call",
            "params": {
                "model": model,
                "method": method,
                "args": args,
                "kwargs": kwargs
            },
            "id": 1
        }
        
        response = self.session.post(url, json=payload, timeout=30)
        result = response.json()
        
        if "error" in result:
            raise Exception(result["error"].get("data", {}).get("message", str(result)))
        
        return result.get("result", {})
    
    def search_read(self, model, domain=[], fields=[], limit=80):
        """Search and read records."""
        return self.execute_kw(model, "search_read", [domain], {"fields": fields, "limit": limit})
    
    def create(self, model, values):
        """Create a record."""
        return self.execute_kw(model, "create", [values])
    
    def write(self, model, ids, values):
        """Update records."""
        return self.execute_kw(model, "write", [ids, values])


class OdooMCPHandler(BaseHTTPRequestHandler):
    """HTTP request handler for Odoo MCP."""
    
    # Initialize Odoo client
    odoo = None
    
    def log_message(self, format, *args):
        logger.info(f"{self.address_string()} - {args[0]}")
    
    def send_json(self, data: dict, status: int = 200):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(data, indent=2).encode())
    
    def do_GET(self):
        if self.path == '/':
            self.send_json({
                "server": "Odoo MCP Server",
                "version": "1.0 (Simple)",
                "tools": ["odoo_connect", "odoo_create_invoice", "odoo_get_invoices", 
                         "odoo_confirm_invoice", "odoo_get_account_summary", 
                         "odoo_create_partner", "odoo_get_partners",
                         "odoo_create_product", "odoo_get_products",
                         "odoo_register_payment"],
                "status": "running"
            })
        elif self.path == '/health':
            self.send_json({
                "status": "healthy",
                "connected": self.odoo is not None and self.odoo.uid is not None
            })
        else:
            self.send_json({"error": "Not found"}, 404)
    
    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)
        
        try:
            request = json.loads(post_data.decode())
            tool = request.get('tool') or request.get('method')
            params = request.get('params') or request.get('arguments', {})
            
            logger.info(f"Tool: {tool}")
            
            if not tool:
                self.send_json({"error": "No tool specified"}, 400)
                return
            
            result = getattr(self, f'tool_{tool}', lambda p: {"error": f"Unknown tool: {tool}"})(params)
            self.send_json(result)
            
        except json.JSONDecodeError:
            self.send_json({"error": "Invalid JSON"}, 400)
        except Exception as e:
            logger.error(f"Error: {e}")
            self.send_json({"error": str(e)}, 500)
    
    def tool_odoo_connect(self, params: dict) -> dict:
        """Connect to Odoo."""
        try:
            host = params.get('host', os.getenv('ODOO_HOST', 'localhost'))
            port = int(params.get('port', os.getenv('ODOO_PORT', '8069')))
            db = params.get('db', os.getenv('ODOO_DB', 'odoo'))
            user = params.get('username', os.getenv('ODOO_USER', 'admin'))
            password = params.get('password', os.getenv('ODOO_PASSWORD', 'admin'))
            
            self.odoo = OdooClient(host, port, db, user, password)
            
            if self.odoo.authenticate():
                return {
                    "status": "connected",
                    "host": host,
                    "port": port,
                    "db": db,
                    "user": user,
                    "uid": self.odoo.uid
                }
            else:
                return {"status": "error", "error": "Authentication failed"}
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    def tool_odoo_create_invoice(self, params: dict) -> dict:
        """Create an invoice."""
        if not self.odoo:
            return {"status": "error", "error": "Not connected. Call odoo_connect first."}
        
        try:
            from datetime import date, timedelta
            
            partner_id = params.get('partner_id')
            product_id = params.get('product_id')
            invoice_type = params.get('invoice_type', 'out_invoice')
            invoice_lines = params.get('invoice_lines', [])
            payment_term_days = params.get('payment_term_days', 30)
            
            invoice_date = date.today().isoformat()
            due_date = (date.today() + timedelta(days=payment_term_days)).isoformat()
            
            # Create invoice
            invoice_values = {
                "move_type": invoice_type,
                "partner_id": partner_id,
                "invoice_date": invoice_date,
                "invoice_date_due": due_date,
                "invoice_line_ids": []
            }
            
            # Add lines
            for line in invoice_lines:
                invoice_values["invoice_line_ids"].append([
                    0, 0, {
                        "product_id": line.get("product_id", product_id),
                        "quantity": line.get("quantity", 1),
                        "price_unit": line.get("price", 100.0),
                        "name": line.get("name", "Service")
                    }
                ])
            
            invoice_id = self.odoo.create("account.move", invoice_values)
            
            # Get invoice details
            invoice = self.odoo.search_read(
                "account.move",
                [["id", "=", invoice_id]],
                ["name", "invoice_date", "amount_total", "amount_due", "state"]
            )
            
            return {
                "status": "created",
                "invoice_id": invoice_id,
                "invoice": invoice[0] if invoice else None
            }
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    def tool_odoo_get_invoices(self, params: dict) -> dict:
        """Get invoices."""
        if not self.odoo:
            return {"status": "error", "error": "Not connected"}
        
        try:
            state = params.get('state')
            limit = params.get('limit', 10)
            
            domain = []
            if state:
                domain.append(["state", "=", state])
            
            invoices = self.odoo.search_read(
                "account.move",
                domain=domain,
                fields=["name", "invoice_date", "amount_total", "amount_due", "state", "payment_state", "partner_id"],
                limit=limit,
                order="invoice_date DESC"
            )
            
            return {
                "status": "success",
                "count": len(invoices),
                "invoices": invoices
            }
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    def tool_odoo_confirm_invoice(self, params: dict) -> dict:
        """Confirm an invoice."""
        if not self.odoo:
            return {"status": "error", "error": "Not connected"}
        
        try:
            invoice_id = params.get('invoice_id')
            self.odoo.execute_kw("account.move", "action_post", [[invoice_id]])
            
            return {"status": "confirmed", "invoice_id": invoice_id}
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    def tool_odoo_get_account_summary(self, params: dict) -> dict:
        """Get accounting summary."""
        if not self.odoo:
            return {"status": "error", "error": "Not connected"}
        
        try:
            from datetime import date
            
            # Get receivables
            receivables = self.odoo.search_read(
                "account.move",
                [["move_type", "=", "out_invoice"], ["payment_state", "!=", "paid"]],
                ["amount_residual"],
                limit=1000
            )
            total_receivables = sum(r.get("amount_residual", 0) for r in receivables)
            
            # Get payables
            payables = self.odoo.search_read(
                "account.move",
                [["move_type", "=", "in_invoice"], ["payment_state", "!=", "paid"]],
                ["amount_residual"],
                limit=1000
            )
            total_payables = sum(r.get("amount_residual", 0) for r in payables)
            
            # Get monthly revenue
            month_start = date.today().replace(day=1).isoformat()
            month_invoices = self.odoo.search_read(
                "account.move",
                [["move_type", "=", "out_invoice"], ["invoice_date", ">=", month_start]],
                ["amount_total"]
            )
            monthly_revenue = sum(i.get("amount_total", 0) for i in month_invoices)
            
            return {
                "status": "success",
                "summary": {
                    "total_receivables": total_receivables,
                    "total_payables": total_payables,
                    "monthly_revenue": monthly_revenue,
                    "unpaid_invoices": len(receivables),
                    "unpaid_bills": len(payables)
                },
                "date": date.today().isoformat()
            }
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    def tool_odoo_create_partner(self, params: dict) -> dict:
        """Create a customer/partner."""
        if not self.odoo:
            return {"status": "error", "error": "Not connected"}
        
        try:
            partner_values = {"name": params.get("name", "Customer")}
            
            if params.get("email"):
                partner_values["email"] = params["email"]
            if params.get("phone"):
                partner_values["phone"] = params["phone"]
            if params.get("street"):
                partner_values["street"] = params["street"]
            if params.get("city"):
                partner_values["city"] = params["city"]
            
            partner_id = self.odoo.create("res.partner", partner_values)
            
            return {
                "status": "created",
                "partner_id": partner_id,
                "name": partner_values["name"]
            }
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    def tool_odoo_get_partners(self, params: dict) -> dict:
        """Get customers/partners."""
        if not self.odoo:
            return {"status": "error", "error": "Not connected"}
        
        try:
            search = params.get('search', '')
            limit = params.get('limit', 20)
            
            domain = []
            if search:
                domain = ["|", ["name", "ilike", search], ["email", "ilike", search]]
            
            partners = self.odoo.search_read(
                "res.partner",
                domain=domain,
                fields=["name", "email", "phone", "street", "city"],
                limit=limit
            )
            
            return {
                "status": "success",
                "count": len(partners),
                "partners": partners
            }
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    def tool_odoo_create_product(self, params: dict) -> dict:
        """Create a product."""
        if not self.odoo:
            return {"status": "error", "error": "Not connected"}
        
        try:
            product_values = {
                "name": params.get("name", "Product"),
                "list_price": params.get("price", 0.0),
                "standard_price": params.get("cost", 0.0),
                "type": params.get("product_type", "service")
            }
            
            product_id = self.odoo.create("product.template", product_values)
            
            return {
                "status": "created",
                "product_id": product_id,
                "name": product_values["name"],
                "price": product_values["list_price"]
            }
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    def tool_odoo_get_products(self, params: dict) -> dict:
        """Get products."""
        if not self.odoo:
            return {"status": "error", "error": "Not connected"}
        
        try:
            search = params.get('search', '')
            limit = params.get('limit', 20)
            
            domain = []
            if search:
                domain = ["|", ["name", "ilike", search], ["default_code", "ilike", search]]
            
            products = self.odoo.search_read(
                "product.template",
                domain=domain,
                fields=["name", "list_price", "standard_price", "type"],
                limit=limit
            )
            
            return {
                "status": "success",
                "count": len(products),
                "products": products
            }
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    def tool_odoo_register_payment(self, params: dict) -> dict:
        """Register a payment."""
        if not self.odoo:
            return {"status": "error", "error": "Not connected"}
        
        try:
            invoice_id = params.get('invoice_id')
            amount = params.get('amount')
            payment_date = params.get('payment_date', date.today().isoformat())
            
            # Get invoice amount if not specified
            if not amount:
                invoice = self.odoo.search_read(
                    "account.move",
                    [["id", "=", invoice_id]],
                    ["amount_residual"]
                )
                amount = invoice[0]["amount_residual"] if invoice else 0
            
            # Simple payment registration
            self.odoo.write("account.move", [invoice_id], {
                "invoice_payment_state": "paid"
            })
            
            return {
                "status": "payment_registered",
                "invoice_id": invoice_id,
                "amount": amount,
                "payment_date": payment_date
            }
        except Exception as e:
            return {"status": "error", "error": str(e)}


def main():
    parser = argparse.ArgumentParser(description="Odoo MCP Server (Simple)")
    parser.add_argument("--port", type=int, default=8811, help="HTTP server port")
    parser.add_argument("--host", default="0.0.0.0", help="Host to bind")
    
    args = parser.parse_args()
    
    print("\n" + "="*60)
    print("  ODOO MCP SERVER (SIMPLE)")
    print("="*60)
    print(f"\nCredentials:")
    print(f"  Host: {os.getenv('ODOO_HOST', 'localhost')}:{os.getenv('ODOO_PORT', '8069')}")
    print(f"  Database: {os.getenv('ODOO_DB', 'odoo')}")
    print(f"  User: {os.getenv('ODOO_USER', 'admin')}")
    print(f"\nStarting server at http://{args.host}:{args.port}")
    print("Press Ctrl+C to stop\n")
    
    server = HTTPServer((args.host, args.port), OdooMCPHandler)
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped")
        server.shutdown()


if __name__ == "__main__":
    main()
