"""
Odoo MCP Server - Gold Tier Integration

This MCP server provides integration with Odoo Community Edition (v19+)
for accounting, invoicing, and business management.

Uses Odoo's JSON-RPC external API:
https://www.odoo.com/documentation/19.0/developer/reference/external_api.html

Features:
- Create and manage invoices
- Track payments and transactions
- Query accounting reports
- Manage customers and vendors
- Product/catalog management

Usage:
    # Start the server
    python odoo_mcp.py --host localhost --port 8811
    
    # Or with authentication
    python odoo_mcp.py --host localhost --port 8811 --db odoo --user admin --password admin
"""

import json
import requests
import argparse
import logging
from typing import Dict, List, Any, Optional
from pathlib import Path
from datetime import datetime

# MCP Server imports
try:
    from mcp.server.fastmcp import FastMCP
except ImportError:
    print("Installing mcp package...")
    import subprocess
    subprocess.check_call(["pip", "install", "mcp"])
    from mcp.server.fastmcp import FastMCP

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class OdooClient:
    """Client for Odoo JSON-RPC API."""
    
    def __init__(
        self,
        host: str = "localhost",
        port: int = 8069,
        db: str = "odoo",
        username: str = "admin",
        password: str = "admin",
        protocol: str = "http"
    ):
        """
        Initialize Odoo client.
        
        Args:
            host: Odoo server host
            port: Odoo server port (default: 8069)
            db: Database name
            username: Odoo username
            password: Odoo password
            protocol: http or https
        """
        self.base_url = f"{protocol}://{host}:{port}"
        self.db = db
        self.username = username
        self.password = password
        self.uid = None
        self.session = requests.Session()
        
    def authenticate(self) -> bool:
        """
        Authenticate with Odoo and get user ID.
        
        Returns:
            bool: True if authentication successful
        """
        try:
            url = f"{self.base_url}/web/session/authenticate"
            payload = {
                "jsonrpc": "2.0",
                "method": "call",
                "params": {
                    "db": self.db,
                    "login": self.username,
                    "password": self.password,
                    "context": {}
                },
                "id": 1
            }
            
            response = self.session.post(url, json=payload, timeout=30)
            response.raise_for_status()
            result = response.json()
            
            if "result" in result and result["result"].get("uid"):
                self.uid = result["result"]["uid"]
                logger.info(f"Authenticated successfully. User ID: {self.uid}")
                return True
            else:
                logger.error("Authentication failed")
                return False
                
        except Exception as e:
            logger.error(f"Authentication error: {e}")
            return False
    
    def execute_kw(
        self,
        model: str,
        method: str,
        args: List[Any] = None,
        kwargs: Dict[str, Any] = None
    ) -> Any:
        """
        Execute a method on an Odoo model.
        
        Args:
            model: Odoo model name (e.g., 'account.move', 'res.partner')
            method: Method to call
            args: Positional arguments
            kwargs: Keyword arguments
            
        Returns:
            Method result
        """
        if not self.uid:
            if not self.authenticate():
                raise Exception("Not authenticated. Call authenticate() first.")
        
        url = f"{self.base_url}/web/dataset/call_kw"
        
        payload = {
            "jsonrpc": "2.0",
            "method": "call",
            "params": {
                "model": model,
                "method": method,
                "args": args or [],
                "kwargs": kwargs or {}
            },
            "id": 1
        }
        
        try:
            response = self.session.post(url, json=payload, timeout=30)
            response.raise_for_status()
            result = response.json()
            
            if "error" in result:
                error = result["error"]
                logger.error(f"Odoo error: {error.get('data', {}).get('message', error)}")
                raise Exception(error.get('data', {}).get('message', str(error)))
            
            return result.get("result", {})
            
        except Exception as e:
            logger.error(f"Execute error: {e}")
            raise
    
    def search_read(
        self,
        model: str,
        domain: List[Any] = None,
        fields: List[str] = None,
        limit: int = 80,
        offset: int = 0,
        order: str = None
    ) -> List[Dict]:
        """
        Search and read records from a model.
        
        Args:
            model: Odoo model name
            domain: Search domain (e.g., [['state', '=', 'draft']])
            fields: Fields to return
            limit: Maximum records to return
            offset: Offset for pagination
            order: Order by field
            
        Returns:
            List of records
        """
        return self.execute_kw(
            model,
            "search_read",
            [domain or []],
            {
                "fields": fields or [],
                "limit": limit,
                "offset": offset,
                "order": order
            }
        )
    
    def create(self, model: str, values: Dict[str, Any]) -> int:
        """
        Create a new record.
        
        Args:
            model: Odoo model name
            values: Field values
            
        Returns:
            New record ID
        """
        return self.execute_kw(model, "create", [values])
    
    def write(self, model: str, ids: List[int], values: Dict[str, Any]) -> bool:
        """
        Update existing records.
        
        Args:
            model: Odoo model name
            ids: Record IDs
            values: Field values to update
            
        Returns:
            True if successful
        """
        return self.execute_kw(model, "write", [ids, values])
    
    def unlink(self, model: str, ids: List[int]) -> bool:
        """
        Delete records.
        
        Args:
            model: Odoo model name
            ids: Record IDs
            
        Returns:
            True if successful
        """
        return self.execute_kw(model, "unlink", [ids])


# Initialize MCP Server
mcp = FastMCP("Odoo Accounting MCP")

# Global Odoo client (will be initialized on start)
odoo_client: Optional[OdooClient] = None


@mcp.tool()
def odoo_connect(
    host: str = "localhost",
    port: int = 8069,
    db: str = "odoo",
    username: str = "admin",
    password: str = "admin",
    protocol: str = "http"
) -> Dict[str, Any]:
    """
    Connect to Odoo server.
    
    Args:
        host: Odoo server host
        port: Odoo server port
        db: Database name
        username: Odoo username
        password: Odoo password
        protocol: http or https
        
    Returns:
        Connection status and info
    """
    global odoo_client
    
    try:
        odoo_client = OdooClient(host, port, db, username, password, protocol)
        success = odoo_client.authenticate()
        
        if success:
            return {
                "status": "connected",
                "host": host,
                "port": port,
                "db": db,
                "user": username,
                "uid": odoo_client.uid
            }
        else:
            return {
                "status": "failed",
                "error": "Authentication failed"
            }
            
    except Exception as e:
        return {
            "status": "error",
            "error": str(e)
        }


@mcp.tool()
def odoo_create_invoice(
    partner_id: int,
    invoice_type: str = "out_invoice",
    invoice_date: str = None,
    invoice_lines: List[Dict] = None,
    payment_term_days: int = 30
) -> Dict[str, Any]:
    """
    Create a new customer invoice in Odoo.
    
    Args:
        partner_id: Customer/partner ID
        invoice_type: 'out_invoice' (customer) or 'in_invoice' (vendor)
        invoice_date: Invoice date (YYYY-MM-DD), defaults to today
        invoice_lines: List of line items with product_id, quantity, price
        payment_term_days: Payment terms in days
        
    Returns:
        Invoice details including ID and number
        
    Example:
        odoo_create_invoice(
            partner_id=1,
            invoice_type="out_invoice",
            invoice_lines=[
                {"product_id": 1, "quantity": 2, "price": 100.0, "name": "Consulting"}
            ],
            payment_term_days=30
        )
    """
    if not odoo_client:
        return {"status": "error", "error": "Not connected to Odoo"}
    
    try:
        from datetime import date, timedelta
        
        if invoice_date is None:
            invoice_date = date.today().isoformat()
        
        # Create invoice
        invoice_values = {
            "move_type": invoice_type,
            "partner_id": partner_id,
            "invoice_date": invoice_date,
            "invoice_date_due": (date.fromisoformat(invoice_date) + timedelta(days=payment_term_days)).isoformat(),
            "invoice_line_ids": []
        }
        
        # Add invoice lines
        if invoice_lines:
            for line in invoice_lines:
                invoice_values["invoice_line_ids"].append([
                    0, 0, {
                        "product_id": line.get("product_id"),
                        "quantity": line.get("quantity", 1),
                        "price_unit": line.get("price", 0.0),
                        "name": line.get("name", "Service")
                    }
                ])
        
        invoice_id = odoo_client.create("account.move", invoice_values)
        
        # Get invoice details
        invoice = odoo_client.search_read(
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


@mcp.tool()
def odoo_get_invoices(
    partner_id: int = None,
    state: str = None,
    limit: int = 10
) -> Dict[str, Any]:
    """
    Get list of invoices from Odoo.
    
    Args:
        partner_id: Filter by customer/partner ID (optional)
        state: Filter by state ('draft', 'posted', 'cancel')
        limit: Maximum number of invoices to return
        
    Returns:
        List of invoices
    """
    if not odoo_client:
        return {"status": "error", "error": "Not connected to Odoo"}
    
    try:
        domain = []
        
        if partner_id:
            domain.append(["partner_id", "=", partner_id])
        
        if state:
            domain.append(["state", "=", state])
        
        invoices = odoo_client.search_read(
            "account.move",
            domain=domain,
            fields=[
                "name", "invoice_date", "invoice_date_due",
                "amount_total", "amount_due", "state", "payment_state",
                "partner_id"
            ],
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


@mcp.tool()
def odoo_confirm_invoice(invoice_id: int) -> Dict[str, Any]:
    """
    Confirm/post an invoice (makes it official).
    
    Args:
        invoice_id: Odoo invoice ID
        
    Returns:
        Confirmation status
    """
    if not odoo_client:
        return {"status": "error", "error": "Not connected to Odoo"}
    
    try:
        # Post the invoice
        odoo_client.execute_kw("account.move", "action_post", [[invoice_id]])
        
        return {
            "status": "confirmed",
            "invoice_id": invoice_id
        }
        
    except Exception as e:
        return {"status": "error", "error": str(e)}


@mcp.tool()
def odoo_register_payment(
    invoice_id: int,
    amount: float = None,
    payment_date: str = None,
    payment_method: str = "manual"
) -> Dict[str, Any]:
    """
    Register a payment for an invoice.
    
    Args:
        invoice_id: Invoice ID
        amount: Payment amount (defaults to full amount due)
        payment_date: Payment date (YYYY-MM-DD)
        payment_method: Payment method name
        
    Returns:
        Payment registration status
    """
    if not odoo_client:
        return {"status": "error", "error": "Not connected to Odoo"}
    
    try:
        from datetime import date
        
        if payment_date is None:
            payment_date = date.today().isoformat()
        
        # Get invoice amount due if not specified
        if amount is None:
            invoice = odoo_client.search_read(
                "account.move",
                [["id", "=", invoice_id]],
                ["amount_residual"]
            )
            amount = invoice[0]["amount_residual"] if invoice else 0
        
        # Register payment
        wizard_values = {
            "payment_date": payment_date,
            "amount": amount,
            "payment_method_id": payment_method
        }
        
        # Get the payment wizard
        context = {"active_model": "account.move", "active_ids": [invoice_id]}
        wizard_id = odoo_client.execute_kw(
            "account.payment.register",
            "create",
            [wizard_values],
            {"context": context}
        )
        
        # Create the payment
        odoo_client.execute_kw(
            "account.payment.register",
            "action_create_payments",
            [[wizard_id]]
        )
        
        return {
            "status": "payment_registered",
            "invoice_id": invoice_id,
            "amount": amount,
            "payment_date": payment_date
        }
        
    except Exception as e:
        return {"status": "error", "error": str(e)}


@mcp.tool()
def odoo_get_partners(
    search: str = None,
    limit: int = 20
) -> Dict[str, Any]:
    """
    Get list of customers/partners.
    
    Args:
        search: Search term for name/email
        limit: Maximum results
        
    Returns:
        List of partners
    """
    if not odoo_client:
        return {"status": "error", "error": "Not connected to Odoo"}
    
    try:
        domain = []
        
        if search:
            domain = ["|", ["name", "ilike", search], ["email", "ilike", search]]
        
        partners = odoo_client.search_read(
            "res.partner",
            domain=domain,
            fields=["name", "email", "phone", "street", "city", "country_id"],
            limit=limit
        )
        
        return {
            "status": "success",
            "count": len(partners),
            "partners": partners
        }
        
    except Exception as e:
        return {"status": "error", "error": str(e)}


@mcp.tool()
def odoo_create_partner(
    name: str,
    email: str = None,
    phone: str = None,
    street: str = None,
    city: str = None,
    country: str = None
) -> Dict[str, Any]:
    """
    Create a new customer/partner.
    
    Args:
        name: Partner name (required)
        email: Email address
        phone: Phone number
        street: Street address
        city: City
        country: Country name
        
    Returns:
        New partner ID and details
    """
    if not odoo_client:
        return {"status": "error", "error": "Not connected to Odoo"}
    
    try:
        partner_values = {"name": name}
        
        if email:
            partner_values["email"] = email
        if phone:
            partner_values["phone"] = phone
        if street:
            partner_values["street"] = street
        if city:
            partner_values["city"] = city
        if country:
            # Try to find country
            countries = odoo_client.search_read(
                "res.country",
                [["name", "ilike", country]],
                ["id"]
            )
            if countries:
                partner_values["country_id"] = countries[0]["id"]
        
        partner_id = odoo_client.create("res.partner", partner_values)
        
        return {
            "status": "created",
            "partner_id": partner_id,
            "name": name,
            "email": email
        }
        
    except Exception as e:
        return {"status": "error", "error": str(e)}


@mcp.tool()
def odoo_get_account_summary() -> Dict[str, Any]:
    """
    Get accounting summary including receivables, payables, and cash.
    
    Returns:
        Accounting summary with key metrics
    """
    if not odoo_client:
        return {"status": "error", "error": "Not connected to Odoo"}
    
    try:
        # Get total receivables (unpaid customer invoices)
        receivables = odoo_client.search_read(
            "account.move",
            [["move_type", "=", "out_invoice"], ["payment_state", "!=", "paid"]],
            ["amount_residual"],
            limit=1000
        )
        total_receivables = sum(r.get("amount_residual", 0) for r in receivables)
        
        # Get total payables (unpaid vendor bills)
        payables = odoo_client.search_read(
            "account.move",
            [["move_type", "=", "in_invoice"], ["payment_state", "!=", "paid"]],
            ["amount_residual"],
            limit=1000
        )
        total_payables = sum(r.get("amount_residual", 0) for r in payables)
        
        # Get invoices this month
        from datetime import date
        today = date.today()
        month_start = today.replace(day=1).isoformat()
        
        month_invoices = odoo_client.search_read(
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
            "date": today.isoformat()
        }
        
    except Exception as e:
        return {"status": "error", "error": str(e)}


@mcp.tool()
def odoo_get_products(
    search: str = None,
    limit: int = 20
) -> Dict[str, Any]:
    """
    Get list of products/services.
    
    Args:
        search: Search term
        limit: Maximum results
        
    Returns:
        List of products
    """
    if not odoo_client:
        return {"status": "error", "error": "Not connected to Odoo"}
    
    try:
        domain = []
        
        if search:
            domain = ["|", ["name", "ilike", search], ["default_code", "ilike", search]]
        
        products = odoo_client.search_read(
            "product.template",
            domain=domain,
            fields=["name", "list_price", "standard_price", "categ_id", "type"],
            limit=limit
        )
        
        return {
            "status": "success",
            "count": len(products),
            "products": products
        }
        
    except Exception as e:
        return {"status": "error", "error": str(e)}


@mcp.tool()
def odoo_create_product(
    name: str,
    price: float,
    cost: float = 0.0,
    category: str = "Services",
    product_type: str = "service"
) -> Dict[str, Any]:
    """
    Create a new product/service.
    
    Args:
        name: Product name
        price: Sale price
        cost: Cost price
        category: Product category
        product_type: 'service' or 'consu' (consumable) or 'product' (storable)
        
    Returns:
        New product ID
    """
    if not odoo_client:
        return {"status": "error", "error": "Not connected to Odoo"}
    
    try:
        # Find or create category
        categories = odoo_client.search_read(
            "product.category",
            [["name", "ilike", category]],
            ["id"]
        )
        
        if categories:
            categ_id = categories[0]["id"]
        else:
            categ_id = odoo_client.create("product.category", {"name": category})
        
        product_values = {
            "name": name,
            "list_price": price,
            "standard_price": cost,
            "categ_id": categ_id,
            "type": product_type
        }
        
        product_id = odoo_client.create("product.template", product_values)
        
        return {
            "status": "created",
            "product_id": product_id,
            "name": name,
            "price": price
        }
        
    except Exception as e:
        return {"status": "error", "error": str(e)}


@mcp.tool()
def odoo_execute_sql(
    query: str,
    params: tuple = None
) -> Dict[str, Any]:
    """
    Execute raw SQL query on Odoo database (advanced use).
    
    WARNING: Use with caution. Only for advanced users.
    
    Args:
        query: SQL query to execute
        params: Query parameters
        
    Returns:
        Query results
    """
    if not odoo_client:
        return {"status": "error", "error": "Not connected to Odoo"}
    
    try:
        # Use the model's _execute_query method if available
        # This is a simplified version - in production, add more security checks
        result = odoo_client.execute_kw(
            "ir.model",
            "_execute_query",
            [query],
            {"params": params or []}
        )
        
        return {
            "status": "success",
            "result": result
        }
        
    except Exception as e:
        return {"status": "error", "error": str(e)}


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Odoo MCP Server")
    parser.add_argument("--host", default="localhost", help="Odoo server host")
    parser.add_argument("--port", type=int, default=8069, help="Odoo server port")
    parser.add_argument("--db", default="odoo", help="Database name")
    parser.add_argument("--user", default="admin", help="Odoo username")
    parser.add_argument("--password", default="admin", help="Odoo password")
    parser.add_argument("--protocol", default="http", help="http or https")
    parser.add_argument("--transport", default="stdio", choices=["stdio", "http"],
                       help="Transport type")
    parser.add_argument("--http-port", type=int, default=8811, help="HTTP transport port")
    
    args = parser.parse_args()
    
    # Store connection info for tools to use
    global odoo_client
    odoo_client = OdooClient(
        host=args.host,
        port=args.port,
        db=args.db,
        username=args.user,
        password=args.password,
        protocol=args.protocol
    )
    
    logger.info(f"Starting Odoo MCP Server...")
    logger.info(f"  Host: {args.host}:{args.port}")
    logger.info(f"  Database: {args.db}")
    logger.info(f"  User: {args.user}")
    
    # Run the MCP server
    if args.transport == "http":
        mcp.run(http_port=args.http_port)
    else:
        mcp.run()


if __name__ == "__main__":
    main()
