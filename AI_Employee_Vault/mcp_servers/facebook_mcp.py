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
    # Start the server
    python facebook_mcp.py --port 8812
    
    # Set environment variables first:
    # - META_APP_ID
    # - META_APP_SECRET
    # - META_PAGE_ACCESS_TOKEN
    # - META_INSTAGRAM_ACCOUNT_ID
"""

import json
import requests
import argparse
import logging
import os
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from pathlib import Path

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
        """
        Initialize Meta Graph API client.

        Args:
            app_id: Facebook App ID
            app_secret: Facebook App Secret
            page_id: Facebook Page ID (optional, auto-detected if not provided)
            page_access_token: Page Access Token (for Facebook Page)
            instagram_account_id: Instagram Business Account ID
        """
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
        
    def get_long_lived_token(self, short_lived_token: str) -> str:
        """
        Exchange short-lived token for long-lived token (60 days).
        
        Args:
            short_lived_token: Short-lived access token
            
        Returns:
            Long-lived access token
        """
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
    
    def _get_page_id(self) -> str:
        """
        Get the Page ID from the access token.
        
        Returns:
            Page ID string
        """
        try:
            url = f"{self.graph_url}/me"
            params = {
                "fields": "id",
                "access_token": self.page_access_token
            }
            
            response = self.session.get(url, params=params, timeout=30)
            result = response.json()
            
            if "id" in result:
                logger.info(f"Auto-detected Page ID: {result['id']}")
                return result["id"]
            return None
        except Exception as e:
            logger.warning(f"Could not auto-detect Page ID: {e}")
            return None
    
    def post_to_facebook(
        self,
        message: str,
        link: str = None,
        photo_url: str = None,
        scheduled_time: str = None
    ) -> Dict[str, Any]:
        """
        Post to Facebook Page.
        
        Args:
            message: Post message/text
            link: Optional link to share
            photo_url: URL of photo to post
            scheduled_time: ISO 8601 datetime for scheduled post
            
        Returns:
            Post ID and status
        """
        if not self.page_access_token:
            raise Exception("Page access token not configured")
        
        url = f"https://graph.facebook.com/v19.0/me/feed"
        
        params = {
            "message": message,
            "access_token": self.page_access_token
        }
        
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
            return {
                "status": "success",
                "post_id": result["id"],
                "platform": "facebook",
                "scheduled": scheduled_time is not None
            }
        else:
            raise Exception(f"Failed to post: {result}")
    
    def post_to_instagram(
        self,
        caption: str,
        image_url: str = None,
        video_url: str = None,
        is_carousel: bool = False,
        carousel_media: List[str] = None
    ) -> Dict[str, Any]:
        """
        Post to Instagram Business Account.
        
        Args:
            caption: Post caption
            image_url: URL of image to post
            video_url: URL of video to post (Reels/IGTV)
            is_carousel: Whether this is a carousel post
            carousel_media: List of media URLs for carousel
            
        Returns:
            Post ID and status
        """
        if not self.instagram_account_id:
            raise Exception("Instagram account ID not configured")
        
        # Step 1: Create media container
        container_url = f"{self.graph_url}/{self.instagram_account_id}/media"
        
        if is_carousel and carousel_media:
            # Create carousel post
            children = []
            for media_url in carousel_media:
                child_params = {
                    "image_url": media_url,
                    "access_token": self.page_access_token
                }
                child_response = self.session.post(container_url, params=child_params, timeout=30)
                child_result = child_response.json()
                if "id" in child_result:
                    children.append(child_result["id"])
            
            container_params = {
                "media_type": "CAROUSEL",
                "children": ",".join(children),
                "caption": caption,
                "access_token": self.page_access_token
            }
        elif video_url:
            # Create video post (Reels/IGTV)
            container_params = {
                "media_type": "REELS" if "#reels" in caption.lower() else "IGTV",
                "video_url": video_url,
                "caption": caption,
                "access_token": self.page_access_token
            }
        else:
            # Create single image post
            container_params = {
                "media_type": "IMAGE",
                "image_url": image_url,
                "caption": caption,
                "access_token": self.page_access_token
            }
        
        container_response = self.session.post(container_url, params=container_params, timeout=30)
        container_result = container_response.json()
        
        if "id" not in container_result:
            raise Exception(f"Failed to create media container: {container_result}")
        
        container_id = container_result["id"]
        
        # Step 2: Publish the media
        publish_url = f"{self.graph_url}/{self.instagram_account_id}/media_publish"
        publish_params = {
            "creation_id": container_id,
            "access_token": self.page_access_token
        }
        
        publish_response = self.session.post(publish_url, params=publish_params, timeout=30)
        publish_result = publish_response.json()
        
        if "id" in publish_result:
            return {
                "status": "success",
                "post_id": publish_result["id"],
                "platform": "instagram",
                "container_id": container_id
            }
        else:
            raise Exception(f"Failed to publish: {publish_result}")
    
    def get_page_insights(self, metrics: List[str] = None) -> Dict[str, Any]:
        """
        Get Facebook Page insights/analytics.
        
        Args:
            metrics: List of metrics to retrieve
            
        Returns:
            Insights data
        """
        if not self.page_access_token:
            raise Exception("Page access token not configured")
        
        if metrics is None:
            metrics = [
                "page_impressions_unique",
                "page_reach",
                "page_post_engagements",
                "page_likes",
                "page_follows"
            ]
        
        url = f"{self.graph_url}/me/insights"
        params = {
            "metric": ",".join(metrics),
            "access_token": self.page_access_token
        }
        
        response = self.session.get(url, params=params, timeout=30)
        result = response.json()
        
        if "data" in result:
            return {
                "status": "success",
                "insights": result["data"],
                "platform": "facebook"
            }
        else:
            raise Exception(f"Failed to get insights: {result}")
    
    def get_instagram_insights(self, metrics: List[str] = None) -> Dict[str, Any]:
        """
        Get Instagram Business account insights.
        
        Args:
            metrics: List of metrics to retrieve
            
        Returns:
            Insights data
        """
        if not self.instagram_account_id:
            raise Exception("Instagram account ID not configured")
        
        if metrics is None:
            metrics = [
                "impressions",
                "reach",
                "profile_views",
                "follower_count",
                "website_clicks",
                "email_contacts"
            ]
        
        url = f"{self.graph_url}/{self.instagram_account_id}/insights"
        params = {
            "metric": ",".join(metrics),
            "access_token": self.page_access_token
        }
        
        response = self.session.get(url, params=params, timeout=30)
        result = response.json()
        
        if "data" in result:
            return {
                "status": "success",
                "insights": result["data"],
                "platform": "instagram"
            }
        else:
            raise Exception(f"Failed to get insights: {result}")
    
    def get_post_insights(self, post_id: str, platform: str = "facebook") -> Dict[str, Any]:
        """
        Get insights for a specific post.
        
        Args:
            post_id: Post ID
            platform: 'facebook' or 'instagram'
            
        Returns:
            Post insights
        """
        if not self.page_access_token:
            raise Exception("Page access token not configured")
        
        metrics = {
            "facebook": ["post_impressions_unique", "post_engagements", "post_clicks", "post_shares"],
            "instagram": ["impressions", "reach", "engagement", "saved"]
        }
        
        url = f"{self.graph_url}/{post_id}/insights"
        params = {
            "metric": ",".join(metrics.get(platform, metrics["facebook"])),
            "access_token": self.page_access_token
        }
        
        response = self.session.get(url, params=params, timeout=30)
        result = response.json()
        
        if "data" in result:
            return {
                "status": "success",
                "post_id": post_id,
                "platform": platform,
                "insights": result["data"]
            }
        else:
            raise Exception(f"Failed to get post insights: {result}")
    
    def get_comments(self, post_id: str, platform: str = "facebook") -> Dict[str, Any]:
        """
        Get comments on a post.
        
        Args:
            post_id: Post ID
            platform: 'facebook' or 'instagram'
            
        Returns:
            Comments list
        """
        if not self.page_access_token:
            raise Exception("Page access token not configured")
        
        if platform == "instagram":
            url = f"{self.graph_url}/{post_id}/comments"
        else:
            url = f"{self.graph_url}/{post_id}/comments"
        
        params = {
            "access_token": self.page_access_token,
            "fields": "id,from,message,created_time,like_count"
        }
        
        response = self.session.get(url, params=params, timeout=30)
        result = response.json()
        
        if "data" in result:
            return {
                "status": "success",
                "post_id": post_id,
                "platform": platform,
                "comments": result["data"],
                "count": len(result["data"])
            }
        else:
            raise Exception(f"Failed to get comments: {result}")
    
    def reply_to_comment(self, comment_id: str, message: str, platform: str = "facebook") -> Dict[str, Any]:
        """
        Reply to a comment.
        
        Args:
            comment_id: Comment ID
            message: Reply message
            platform: 'facebook' or 'instagram'
            
        Returns:
            Reply status
        """
        if not self.page_access_token:
            raise Exception("Page access token not configured")
        
        url = f"{self.graph_url}/{comment_id}/comments"
        params = {
            "message": message,
            "access_token": self.page_access_token
        }
        
        response = self.session.post(url, json=params, timeout=30)
        result = response.json()
        
        if "id" in result:
            return {
                "status": "success",
                "reply_id": result["id"],
                "platform": platform
            }
        else:
            raise Exception(f"Failed to reply: {result}")
    
    def get_recent_posts(self, platform: str = "facebook", limit: int = 10) -> Dict[str, Any]:
        """
        Get recent posts from Page or Instagram.
        
        Args:
            platform: 'facebook' or 'instagram'
            limit: Number of posts to retrieve
            
        Returns:
            List of recent posts
        """
        if not self.page_access_token:
            raise Exception("Page access token not configured")
        
        if platform == "instagram":
            if not self.instagram_account_id:
                raise Exception("Instagram account ID not configured")
            
            url = f"{self.graph_url}/{self.instagram_account_id}/media"
            params = {
                "access_token": self.page_access_token,
                "fields": "id,caption,media_type,media_url,permalink,timestamp,like_count,comments_count",
                "limit": limit
            }
        else:
            url = f"{self.graph_url}/me/posts"
            params = {
                "access_token": self.page_access_token,
                "fields": "id,message,story,created_time,permalink_url,shares,likes.summary(true),comments.summary(true)",
                "limit": limit
            }
        
        response = self.session.get(url, params=params, timeout=30)
        result = response.json()
        
        if "data" in result:
            return {
                "status": "success",
                "platform": platform,
                "posts": result["data"],
                "count": len(result["data"])
            }
        else:
            raise Exception(f"Failed to get posts: {result}")


# Initialize MCP Server
mcp = FastMCP("Facebook/Meta MCP")

# Global Meta client
meta_client: Optional[MetaClient] = None


@mcp.tool()
def facebook_connect(
    app_id: str = None,
    app_secret: str = None,
    page_id: str = None,
    page_access_token: str = None,
    instagram_account_id: str = None
) -> Dict[str, Any]:
    """
    Connect to Meta (Facebook/Instagram) APIs.

    Args:
        app_id: Facebook App ID
        app_secret: Facebook App Secret
        page_id: Facebook Page ID (optional, auto-detected if not provided)
        page_access_token: Page Access Token
        instagram_account_id: Instagram Business Account ID

    Returns:
        Connection status
    """
    global meta_client

    try:
        meta_client = MetaClient(app_id, app_secret, page_id, page_access_token, instagram_account_id)

        # Test connection by getting page info
        test_result = meta_client.get_page_insights(metrics=["page_follows"])

        return {
            "status": "connected",
            "facebook": page_access_token is not None,
            "instagram": instagram_account_id is not None,
            "page_id": meta_client.page_id,
            "test_result": test_result.get("status")
        }

    except Exception as e:
        return {
            "status": "error",
            "error": str(e)
        }


@mcp.tool()
def facebook_post(
    message: str,
    link: str = None,
    photo_url: str = None,
    scheduled_time: str = None
) -> Dict[str, Any]:
    """
    Post to Facebook Page.
    
    Args:
        message: Post message/text
        link: Optional link to share
        photo_url: URL of photo to post
        scheduled_time: ISO 8601 datetime for scheduled post (e.g., "2026-03-20T10:00:00+0000")
        
    Returns:
        Post ID and status
        
    Example:
        facebook_post(
            message="Exciting news! Check out our latest product.",
            link="https://example.com/product",
            photo_url="https://example.com/image.jpg"
        )
    """
    if not meta_client:
        return {"status": "error", "error": "Not connected to Meta APIs"}
    
    try:
        result = meta_client.post_to_facebook(message, link, photo_url, scheduled_time)
        return result
    except Exception as e:
        return {"status": "error", "error": str(e)}


@mcp.tool()
def instagram_post(
    caption: str,
    image_url: str = None,
    video_url: str = None,
    is_carousel: bool = False,
    carousel_media: List[str] = None
) -> Dict[str, Any]:
    """
    Post to Instagram Business Account.
    
    Args:
        caption: Post caption
        image_url: URL of image to post
        video_url: URL of video to post (for Reels)
        is_carousel: Whether this is a carousel post
        carousel_media: List of media URLs for carousel
        
    Returns:
        Post ID and status
        
    Example:
        instagram_post(
            caption="Beautiful day! #sunset #nature",
            image_url="https://example.com/sunset.jpg"
        )
    """
    if not meta_client:
        return {"status": "error", "error": "Not connected to Meta APIs"}
    
    try:
        result = meta_client.post_to_instagram(caption, image_url, video_url, is_carousel, carousel_media)
        return result
    except Exception as e:
        return {"status": "error", "error": str(e)}


@mcp.tool()
def facebook_get_insights() -> Dict[str, Any]:
    """
    Get Facebook Page insights/analytics.
    
    Returns:
        Insights data including impressions, reach, engagements
    """
    if not meta_client:
        return {"status": "error", "error": "Not connected to Meta APIs"}
    
    try:
        return meta_client.get_page_insights()
    except Exception as e:
        return {"status": "error", "error": str(e)}


@mcp.tool()
def instagram_get_insights() -> Dict[str, Any]:
    """
    Get Instagram Business account insights.
    
    Returns:
        Insights data including impressions, reach, followers
    """
    if not meta_client:
        return {"status": "error", "error": "Not connected to Meta APIs"}
    
    try:
        return meta_client.get_instagram_insights()
    except Exception as e:
        return {"status": "error", "error": str(e)}


@mcp.tool()
def facebook_get_recent_posts(limit: int = 10) -> Dict[str, Any]:
    """
    Get recent Facebook posts.
    
    Args:
        limit: Number of posts to retrieve
        
    Returns:
        List of recent posts with engagement metrics
    """
    if not meta_client:
        return {"status": "error", "error": "Not connected to Meta APIs"}
    
    try:
        return meta_client.get_recent_posts(platform="facebook", limit=limit)
    except Exception as e:
        return {"status": "error", "error": str(e)}


@mcp.tool()
def instagram_get_recent_posts(limit: int = 10) -> Dict[str, Any]:
    """
    Get recent Instagram posts.
    
    Args:
        limit: Number of posts to retrieve
        
    Returns:
        List of recent posts with engagement metrics
    """
    if not meta_client:
        return {"status": "error", "error": "Not connected to Meta APIs"}
    
    try:
        return meta_client.get_recent_posts(platform="instagram", limit=limit)
    except Exception as e:
        return {"status": "error", "error": str(e)}


@mcp.tool()
def facebook_get_post_insights(post_id: str) -> Dict[str, Any]:
    """
    Get insights for a specific Facebook post.
    
    Args:
        post_id: Facebook post ID
        
    Returns:
        Post insights including impressions, engagements, clicks
    """
    if not meta_client:
        return {"status": "error", "error": "Not connected to Meta APIs"}
    
    try:
        return meta_client.get_post_insights(post_id, platform="facebook")
    except Exception as e:
        return {"status": "error", "error": str(e)}


@mcp.tool()
def facebook_get_comments(post_id: str) -> Dict[str, Any]:
    """
    Get comments on a Facebook post.
    
    Args:
        post_id: Facebook post ID
        
    Returns:
        Comments list with count
    """
    if not meta_client:
        return {"status": "error", "error": "Not connected to Meta APIs"}
    
    try:
        return meta_client.get_comments(post_id, platform="facebook")
    except Exception as e:
        return {"status": "error", "error": str(e)}


@mcp.tool()
def facebook_reply_to_comment(comment_id: str, message: str) -> Dict[str, Any]:
    """
    Reply to a Facebook comment.
    
    Args:
        comment_id: Comment ID
        message: Reply message
        
    Returns:
        Reply status
    """
    if not meta_client:
        return {"status": "error", "error": "Not connected to Meta APIs"}
    
    try:
        return meta_client.reply_to_comment(comment_id, message, platform="facebook")
    except Exception as e:
        return {"status": "error", "error": str(e)}


@mcp.tool()
def generate_social_media_summary() -> Dict[str, Any]:
    """
    Generate a comprehensive social media summary.
    
    Returns:
        Summary of Facebook and Instagram performance
    """
    if not meta_client:
        return {"status": "error", "error": "Not connected to Meta APIs"}
    
    try:
        # Get insights from both platforms
        fb_insights = meta_client.get_page_insights()
        ig_insights = meta_client.get_instagram_insights()
        
        # Get recent posts
        fb_posts = meta_client.get_recent_posts(platform="facebook", limit=5)
        ig_posts = meta_client.get_recent_posts(platform="instagram", limit=5)
        
        summary = {
            "facebook": {
                "insights": fb_insights.get("insights", []),
                "recent_posts_count": fb_posts.get("count", 0)
            },
            "instagram": {
                "insights": ig_insights.get("insights", []),
                "recent_posts_count": ig_posts.get("count", 0)
            },
            "generated_at": datetime.now().isoformat()
        }
        
        return {
            "status": "success",
            "summary": summary
        }
        
    except Exception as e:
        return {"status": "error", "error": str(e)}


def main():
    """Main entry point."""
    import argparse
    
    # Load .env file first
    env_path = Path(__file__).parent.parent / '.env'
    if env_path.exists():
        from dotenv import load_dotenv
        load_dotenv(str(env_path))
        logger.info(f"Loaded .env file: {env_path}")

    parser = argparse.ArgumentParser(description="Facebook/Meta MCP Server")
    parser.add_argument("--app-id", help="Facebook App ID")
    parser.add_argument("--app-secret", help="Facebook App Secret")
    parser.add_argument("--page-id", help="Facebook Page ID")
    parser.add_argument("--page-token", help="Page Access Token")
    parser.add_argument("--instagram-id", help="Instagram Business Account ID")
    parser.add_argument("--transport", default="http", choices=["stdio", "http"],
                       help="Transport type (default: http)")
    parser.add_argument("--http-port", type=int, default=8812, help="HTTP transport port")

    args = parser.parse_args()

    # Initialize client with provided args or environment variables
    global meta_client
    meta_client = MetaClient(
        app_id=args.app_id,
        app_secret=args.app_secret,
        page_id=args.page_id,
        page_access_token=args.page_token,
        instagram_account_id=args.instagram_id
    )

    logger.info(f"Starting Facebook/Meta MCP Server...")
    logger.info(f"  Facebook: {'✓' if args.page_token or os.getenv('META_PAGE_ACCESS_TOKEN') else '✗'}")
    logger.info(f"  Instagram: {'✓' if args.instagram_id or os.getenv('META_INSTAGRAM_ACCOUNT_ID') else '✗'}")
    logger.info(f"  Page ID: {meta_client.page_id or 'Auto-detect'}")
    logger.info(f"  Transport: {args.transport}")
    logger.info(f"  HTTP Port: {args.http_port}")

    # Run the MCP server
    if args.transport == "http":
        logger.info(f"Starting HTTP server on port {args.http_port}...")
        mcp.run(http_port=args.http_port)
    else:
        logger.info("Starting stdio server...")
        mcp.run()


if __name__ == "__main__":
    main()
