"""
Facebook/Meta MCP Server - Gold Tier Integration

This MCP server provides integration with Facebook and Instagram
via the Meta Graph API for posting and analytics.

Features:
- Post to Facebook Pages
- Post to Instagram Business accounts
- Get post insights and analytics
- Monitor comments and messages
- Schedule posts

Meta Graph API Reference:
https://developers.facebook.com/docs/graph-api

Usage:
    # Start the server (HTTP mode)
    python facebook_mcp_server.py --port 8812

    # Environment variables from .env:
    # - META_APP_ID
    # - META_APP_SECRET
    # - META_PAGE_ID
    # - META_PAGE_ACCESS_TOKEN
    # - META_INSTAGRAM_ACCOUNT_ID
"""

import json
import requests
import argparse
import logging
import os
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.parse

# Load environment variables
try:
    from dotenv import load_dotenv
    # Try multiple paths to find .env
    env_paths = [
        Path(__file__).parent / '.env',
        Path(__file__).parent.parent / '.env',
        Path.cwd() / '.env'
    ]
    
    loaded = False
    for env_path in env_paths:
        logger.info(f"Checking for .env at: {env_path}")
        if env_path.exists():
            load_dotenv(str(env_path))
            logger.info(f"✅ Loaded .env file: {env_path}")
            loaded = True
            break
    
    if not loaded:
        logger.warning("⚠️  .env file not found, using environment variables only")
    
    # Debug: show loaded variables (masked)
    import os
    meta_vars = ['META_APP_ID', 'META_APP_SECRET', 'META_PAGE_ID', 'META_PAGE_ACCESS_TOKEN']
    for var in meta_vars:
        val = os.getenv(var)
        if val:
            masked = val[:10] + '...' if len(val) > 10 else '***'
            logger.info(f"  {var}: {masked}")
        else:
            logger.warning(f"  {var}: NOT SET")
    
except ImportError:
    logger.warning("⚠️  python-dotenv not installed, using environment variables only")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MetaClient:
    """Client for Meta Graph API."""

    def __init__(
        self,
        app_id: str = None,
        app_secret: str = None,
        page_id: str = None,
        page_access_token: str = None,
        instagram_account_id: str = None
    ):
        """Initialize Meta Graph API client."""
        self.app_id = app_id or os.getenv("META_APP_ID")
        self.app_secret = app_secret or os.getenv("META_APP_SECRET")
        self.page_id = page_id or os.getenv("META_PAGE_ID")
        self.page_access_token = page_access_token or os.getenv("META_PAGE_ACCESS_TOKEN")
        self.instagram_account_id = instagram_account_id or os.getenv("META_INSTAGRAM_ACCOUNT_ID")

        self.graph_url = "https://graph.facebook.com/v19.0"
        self.session = requests.Session()
        
        # Auto-detect page ID if not provided
        if not self.page_id and self.page_access_token:
            self.page_id = self._get_page_id()
    
    def _get_page_id(self) -> str:
        """Get the Page ID from the access token."""
        try:
            url = f"{self.graph_url}/me"
            params = {"fields": "id", "access_token": self.page_access_token}
            response = self.session.get(url, params=params, timeout=30)
            result = response.json()
            if "id" in result:
                logger.info(f"Auto-detected Page ID: {result['id']}")
                return result["id"]
            return None
        except Exception as e:
            logger.warning(f"Could not auto-detect Page ID: {e}")
            return None
    
    def get_long_lived_token(self, short_lived_token: str) -> str:
        """Exchange short-lived token for long-lived token (60 days)."""
        url = f"{self.graph_url}/oauth/access_token"
        params = {
            "grant_type": "fb_exchange_token",
            "client_id": self.app_id,
            "client_secret": self.app_secret,
            "fb_exchange_token": short_lived_token
        }
        response = self.session.get(url, params=params, timeout=30)
        result = response.json()
        if "access_token" in result:
            logger.info("Got long-lived token")
            return result["access_token"]
        else:
            raise Exception(f"Failed to get long-lived token: {result}")
    
    def post_to_facebook(self, message: str, link: str = None, photo_url: str = None,
                        scheduled_time: str = None) -> Dict[str, Any]:
        """Post to Facebook Page."""
        if not self.page_access_token:
            raise Exception("Page access token not configured")
        
        url = f"https://graph.facebook.com/v19.0/me/feed"
        params = {"message": message, "access_token": self.page_access_token}
        
        if link:
            params["link"] = link
        if photo_url:
            params["picture"] = photo_url
        if scheduled_time:
            params["scheduled_publish_time"] = scheduled_time
            params["published"] = False
        
        response = self.session.post(url, json=params, timeout=30)
        result = response.json()
        
        if "id" in result:
            return {"status": "success", "post_id": result["id"], "platform": "facebook"}
        else:
            raise Exception(f"Failed to post: {result}")
    
    def get_page_insights(self, metrics: List[str] = None) -> Dict[str, Any]:
        """Get Facebook Page insights/analytics."""
        if not self.page_access_token:
            raise Exception("Page access token not configured")
        
        if metrics is None:
            metrics = ["page_impressions_unique", "page_reach", "page_post_engagements", "page_likes"]
        
        url = f"{self.graph_url}/me/insights"
        params = {"metric": ",".join(metrics), "access_token": self.page_access_token}
        
        response = self.session.get(url, params=params, timeout=30)
        result = response.json()
        
        if "data" in result:
            return {"status": "success", "insights": result["data"], "platform": "facebook"}
        else:
            raise Exception(f"Failed to get insights: {result}")
    
    def get_recent_posts(self, limit: int = 10) -> Dict[str, Any]:
        """Get recent posts from Page."""
        if not self.page_access_token:
            raise Exception("Page access token not configured")
        
        url = f"{self.graph_url}/me/posts"
        params = {
            "access_token": self.page_access_token,
            "fields": "id,message,created_time,permalink_url",
            "limit": limit
        }
        
        response = self.session.get(url, params=params, timeout=30)
        result = response.json()
        
        if "data" in result:
            return {"status": "success", "posts": result["data"], "count": len(result["data"])}
        else:
            raise Exception(f"Failed to get posts: {result}")
    
    def get_comments(self, post_id: str) -> Dict[str, Any]:
        """Get comments on a post."""
        if not self.page_access_token:
            raise Exception("Page access token not configured")
        
        url = f"{self.graph_url}/{post_id}/comments"
        params = {
            "access_token": self.page_access_token,
            "fields": "id,from,message,created_time,like_count"
        }
        
        response = self.session.get(url, params=params, timeout=30)
        result = response.json()
        
        if "data" in result:
            return {"status": "success", "comments": result["data"], "count": len(result["data"])}
        else:
            raise Exception(f"Failed to get comments: {result}")
    
    def reply_to_comment(self, comment_id: str, message: str) -> Dict[str, Any]:
        """Reply to a comment."""
        if not self.page_access_token:
            raise Exception("Page access token not configured")
        
        url = f"{self.graph_url}/{comment_id}/comments"
        params = {"message": message, "access_token": self.page_access_token}
        
        response = self.session.post(url, json=params, timeout=30)
        result = response.json()
        
        if "id" in result:
            return {"status": "success", "reply_id": result["id"]}
        else:
            raise Exception(f"Failed to reply: {result}")


# Global Meta client
meta_client: Optional[MetaClient] = None


class MCPRequestHandler(BaseHTTPRequestHandler):
    """HTTP request handler for MCP server."""
    
    def log_message(self, format, *args):
        """Custom log format."""
        logger.info(f"{self.address_string()} - {args[0]}")
    
    def send_json_response(self, data: Dict, status: int = 200):
        """Send JSON response."""
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(data, indent=2).encode())
    
    def do_GET(self):
        """Handle GET requests."""
        if self.path == '/':
            self.send_json_response({
                "server": "Facebook MCP Server",
                "version": "1.0",
                "tools": [
                    "facebook_connect",
                    "facebook_post",
                    "facebook_get_insights",
                    "facebook_get_recent_posts",
                    "facebook_get_comments",
                    "facebook_reply_to_comment",
                    "instagram_post",
                    "generate_social_media_summary"
                ]
            })
        elif self.path == '/health':
            self.send_json_response({"status": "healthy", "connected": meta_client is not None})
        else:
            self.send_json_response({"error": "Not found"}, 404)
    
    def do_POST(self):
        """Handle POST requests for tool calls."""
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)
        
        try:
            request_data = json.loads(post_data.decode())
            tool_name = request_data.get('tool') or request_data.get('method')
            params = request_data.get('params') or request_data.get('arguments', {})
            
            if not tool_name:
                self.send_json_response({"error": "No tool specified"}, 400)
                return
            
            logger.info(f"Tool call: {tool_name}")
            
            # Route to appropriate tool
            result = self.call_tool(tool_name, params)
            self.send_json_response(result)
            
        except json.JSONDecodeError:
            self.send_json_response({"error": "Invalid JSON"}, 400)
        except Exception as e:
            logger.error(f"Error executing tool: {e}")
            self.send_json_response({"error": str(e)}, 500)
    
    def call_tool(self, tool_name: str, params: Dict) -> Dict:
        """Call a tool by name."""
        global meta_client
        
        if tool_name == "facebook_connect":
            # Initialize or reinitialize client
            meta_client = MetaClient(
                app_id=params.get('app_id'),
                app_secret=params.get('app_secret'),
                page_id=params.get('page_id'),
                page_access_token=params.get('page_access_token'),
                instagram_account_id=params.get('instagram_account_id')
            )
            
            try:
                test_result = meta_client.get_page_insights(metrics=["page_follows"])
                return {
                    "status": "connected",
                    "facebook": meta_client.page_access_token is not None,
                    "instagram": meta_client.instagram_account_id is not None,
                    "page_id": meta_client.page_id,
                    "test_result": test_result.get("status")
                }
            except Exception as e:
                return {"status": "error", "error": str(e)}
        
        elif tool_name == "facebook_post":
            if not meta_client:
                return {"status": "error", "error": "Not connected. Call facebook_connect first."}
            try:
                result = meta_client.post_to_facebook(
                    message=params.get('message', ''),
                    link=params.get('link'),
                    photo_url=params.get('photo_url'),
                    scheduled_time=params.get('scheduled_time')
                )
                return result
            except Exception as e:
                return {"status": "error", "error": str(e)}
        
        elif tool_name == "facebook_get_insights":
            if not meta_client:
                return {"status": "error", "error": "Not connected"}
            try:
                return meta_client.get_page_insights(params.get('metrics'))
            except Exception as e:
                return {"status": "error", "error": str(e)}
        
        elif tool_name == "facebook_get_recent_posts":
            if not meta_client:
                return {"status": "error", "error": "Not connected"}
            try:
                return meta_client.get_recent_posts(params.get('limit', 10))
            except Exception as e:
                return {"status": "error", "error": str(e)}
        
        elif tool_name == "facebook_get_comments":
            if not meta_client:
                return {"status": "error", "error": "Not connected"}
            try:
                return meta_client.get_comments(params.get('post_id', ''))
            except Exception as e:
                return {"status": "error", "error": str(e)}
        
        elif tool_name == "facebook_reply_to_comment":
            if not meta_client:
                return {"status": "error", "error": "Not connected"}
            try:
                return meta_client.reply_to_comment(
                    params.get('comment_id', ''),
                    params.get('message', '')
                )
            except Exception as e:
                return {"status": "error", "error": str(e)}
        
        elif tool_name == "instagram_post":
            if not meta_client:
                return {"status": "error", "error": "Not connected"}
            # Instagram posting implementation would go here
            return {"status": "error", "error": "Instagram posting not yet implemented"}
        
        elif tool_name == "generate_social_media_summary":
            if not meta_client:
                return {"status": "error", "error": "Not connected"}
            try:
                insights = meta_client.get_page_insights()
                posts = meta_client.get_recent_posts(5)
                return {
                    "status": "success",
                    "summary": {
                        "insights": insights.get("insights", []),
                        "recent_posts": posts.get("posts", []),
                        "generated_at": datetime.now().isoformat()
                    }
                }
            except Exception as e:
                return {"status": "error", "error": str(e)}
        
        else:
            return {"status": "error", "error": f"Unknown tool: {tool_name}"}


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Facebook/Meta MCP Server")
    parser.add_argument("--port", type=int, default=8812, help="HTTP server port")
    parser.add_argument("--host", default="0.0.0.0", help="Host to bind to")
    
    args = parser.parse_args()
    
    # Initialize meta client from environment
    global meta_client
    meta_client = MetaClient()
    
    logger.info(f"Starting Facebook/Meta MCP Server...")
    logger.info(f"  Facebook: {'✓' if meta_client.page_access_token else '✗'}")
    logger.info(f"  Instagram: {'✓' if meta_client.instagram_account_id else '✗'}")
    logger.info(f"  Page ID: {meta_client.page_id or 'Auto-detect'}")
    logger.info(f"  Port: {args.port}")
    logger.info(f"  Host: {args.host}")
    
    # Start HTTP server
    server = HTTPServer((args.host, args.port), MCPRequestHandler)
    
    try:
        logger.info(f"Server running at http://{args.host}:{args.port}")
        logger.info("Press Ctrl+C to stop")
        server.serve_forever()
    except KeyboardInterrupt:
        logger.info("Server stopped")
        server.shutdown()


if __name__ == "__main__":
    main()
