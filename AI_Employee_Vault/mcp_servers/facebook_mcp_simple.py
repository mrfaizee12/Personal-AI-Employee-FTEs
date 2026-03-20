"""
Facebook/Meta MCP Server - Simple HTTP Server

Standalone HTTP server for Facebook/Meta API integration.
Loads credentials directly from .env file.

Usage:
    python facebook_mcp_simple.py --port 8812
"""

import json
import requests
import argparse
import logging
import os
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler
from dotenv import load_dotenv

# Load .env file immediately - look in parent directory
env_path = Path(__file__).parent.parent / '.env'
if env_path.exists():
    load_dotenv(str(env_path))
    print(f"✅ Loaded .env: {env_path}")
else:
    # Fallback to current directory
    env_path = Path.cwd() / '.env'
    if env_path.exists():
        load_dotenv(str(env_path))
        print(f"✅ Loaded .env: {env_path}")
    else:
        print(f"⚠️  .env not found at: {env_path}")

logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger(__name__)


class FacebookMCPHandler(BaseHTTPRequestHandler):
    """HTTP request handler for Facebook MCP."""
    
    # Load credentials from environment
    PAGE_ACCESS_TOKEN = os.getenv('META_PAGE_ACCESS_TOKEN')
    PAGE_ID = os.getenv('META_PAGE_ID')
    GRAPH_URL = "https://graph.facebook.com/v19.0"
    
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
                "server": "Facebook MCP Server",
                "version": "1.0 (Simple)",
                "tools": ["facebook_post", "facebook_get_insights", "facebook_get_recent_posts", "facebook_get_comments"],
                "status": "running"
            })
        elif self.path == '/health':
            self.send_json({"status": "healthy", "token_loaded": bool(self.PAGE_ACCESS_TOKEN)})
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
            
            # Route to tool handler
            result = getattr(self, f'tool_{tool}', lambda p: {"error": f"Unknown tool: {tool}"})(params)
            self.send_json(result)
            
        except json.JSONDecodeError:
            self.send_json({"error": "Invalid JSON"}, 400)
        except Exception as e:
            logger.error(f"Error: {e}")
            self.send_json({"error": str(e)}, 500)
    
    def tool_facebook_post(self, params: dict) -> dict:
        """Post to Facebook."""
        if not self.PAGE_ACCESS_TOKEN:
            return {"status": "error", "error": "PAGE_ACCESS_TOKEN not configured"}
        
        message = params.get('message', '')
        link = params.get('link')
        photo_url = params.get('photo_url')
        
        url = f"{self.GRAPH_URL}/me/feed"
        payload = {
            "message": message,
            "access_token": self.PAGE_ACCESS_TOKEN
        }
        
        if link:
            payload["link"] = link
        if photo_url:
            payload["picture"] = photo_url
        
        try:
            response = requests.post(url, json=payload, timeout=30)
            result = response.json()
            
            if "id" in result:
                return {"status": "success", "post_id": result["id"], "message": "Posted successfully"}
            else:
                return {"status": "error", "error": result.get('error', {}).get('message', str(result))}
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    def tool_facebook_get_insights(self, params: dict) -> dict:
        """Get Facebook Page insights."""
        if not self.PAGE_ACCESS_TOKEN:
            return {"status": "error", "error": "PAGE_ACCESS_TOKEN not configured"}
        
        metrics = params.get('metrics', ['page_impressions_unique', 'page_reach', 'page_post_engagements'])
        
        url = f"{self.GRAPH_URL}/me/insights"
        payload = {
            "metric": ",".join(metrics),
            "access_token": self.PAGE_ACCESS_TOKEN
        }
        
        try:
            response = requests.get(url, params=payload, timeout=30)
            result = response.json()
            
            if "data" in result:
                return {"status": "success", "insights": result["data"]}
            else:
                return {"status": "error", "error": result.get('error', {}).get('message', str(result))}
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    def tool_facebook_get_recent_posts(self, params: dict) -> dict:
        """Get recent posts."""
        if not self.PAGE_ACCESS_TOKEN:
            return {"status": "error", "error": "PAGE_ACCESS_TOKEN not configured"}
        
        limit = params.get('limit', 5)
        
        url = f"{self.GRAPH_URL}/me/posts"
        payload = {
            "fields": "id,message,created_time,permalink_url",
            "limit": limit,
            "access_token": self.PAGE_ACCESS_TOKEN
        }
        
        try:
            response = requests.get(url, params=payload, timeout=30)
            result = response.json()
            
            if "data" in result:
                return {"status": "success", "posts": result["data"], "count": len(result["data"])}
            else:
                return {"status": "error", "error": result.get('error', {}).get('message', str(result))}
        except Exception as e:
            return {"status": "error", "error": str(e)}
    
    def tool_facebook_get_comments(self, params: dict) -> dict:
        """Get comments on a post."""
        if not self.PAGE_ACCESS_TOKEN:
            return {"status": "error", "error": "PAGE_ACCESS_TOKEN not configured"}
        
        post_id = params.get('post_id')
        if not post_id:
            return {"status": "error", "error": "post_id required"}
        
        url = f"{self.GRAPH_URL}/{post_id}/comments"
        payload = {
            "fields": "id,from,message,created_time,like_count",
            "access_token": self.PAGE_ACCESS_TOKEN
        }
        
        try:
            response = requests.get(url, params=payload, timeout=30)
            result = response.json()
            
            if "data" in result:
                return {"status": "success", "comments": result["data"], "count": len(result["data"])}
            else:
                return {"status": "error", "error": result.get('error', {}).get('message', str(result))}
        except Exception as e:
            return {"status": "error", "error": str(e)}


def main():
    parser = argparse.ArgumentParser(description="Facebook MCP Server (Simple)")
    parser.add_argument("--port", type=int, default=8812, help="HTTP server port")
    parser.add_argument("--host", default="0.0.0.0", help="Host to bind")
    
    args = parser.parse_args()
    
    # Check credentials
    print("\n" + "="*60)
    print("  FACEBOOK MCP SERVER (SIMPLE)")
    print("="*60)
    print(f"\nCredentials check:")
    print(f"  META_PAGE_ACCESS_TOKEN: {'✅ Loaded' if os.getenv('META_PAGE_ACCESS_TOKEN') else '❌ Not set'}")
    print(f"  META_PAGE_ID: {os.getenv('META_PAGE_ID') or 'Not set'}")
    print(f"\nStarting server at http://{args.host}:{args.port}")
    print("Press Ctrl+C to stop\n")
    
    server = HTTPServer((args.host, args.port), FacebookMCPHandler)
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped")
        server.shutdown()


if __name__ == "__main__":
    main()
