"""
Test Facebook Comment Monitoring

Checks your recent Facebook posts for comments.

Usage:
    python test_facebook_comments.py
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

# Get credentials
PAGE_ACCESS_TOKEN = os.getenv('META_PAGE_ACCESS_TOKEN')
GRAPH_URL = "https://graph.facebook.com/v19.0"

if not PAGE_ACCESS_TOKEN:
    print("❌ META_PAGE_ACCESS_TOKEN not found in .env")
    exit(1)

print("\n" + "="*60)
print("  FACEBOOK COMMENT MONITOR TEST")
print("="*60)

# Step 1: Get recent posts
print("\n1. Getting your recent posts...")
url = f"{GRAPH_URL}/me/posts"
params = {
    "fields": "id,message,created_time,permalink_url",
    "limit": 5,
    "access_token": PAGE_ACCESS_TOKEN
}

try:
    response = requests.get(url, params=params, timeout=30)
    result = response.json()
    
    if "data" not in result:
        print(f"❌ Error: {result}")
        exit(1)
    
    posts = result["data"]
    print(f"   ✅ Found {len(posts)} recent post(s)\n")
    
    # Step 2: Check each post for comments
    for i, post in enumerate(posts, 1):
        post_id = post.get('id')
        message = post.get('message', '')[:50]
        created = post.get('created_time', '')
        
        print(f"{'='*60}")
        print(f"POST {i}: {message}...")
        print(f"   ID: {post_id}")
        print(f"   Created: {created}")
        print()
        
        # Get comments for this post
        comments_url = f"{GRAPH_URL}/{post_id}/comments"
        comments_params = {
            "fields": "id,from,message,created_time,like_count",
            "access_token": PAGE_ACCESS_TOKEN
        }
        
        try:
            comments_response = requests.get(comments_url, params=comments_params, timeout=30)
            comments_result = comments_response.json()
            
            if "data" in comments_result and comments_result["data"]:
                comments = comments_result["data"]
                print(f"   💬 Found {len(comments)} comment(s):\n")
                
                for comment in comments:
                    from_name = comment.get('from', {}).get('name', 'Unknown')
                    message = comment.get('message', '')
                    created = comment.get('created_time', '')
                    likes = comment.get('like_count', 0)
                    
                    print(f"      From: {from_name}")
                    print(f"      Message: {message}")
                    print(f"      Time: {created}")
                    print(f"      Likes: {likes}")
                    print()
            else:
                print(f"   💬 No comments yet\n")
                
        except Exception as e:
            print(f"   ❌ Error getting comments: {e}\n")
    
    print("="*60)
    print("  TEST COMPLETE")
    print("="*60)
    print("\n💡 To monitor comments automatically:")
    print("   Run: start-facebook-watcher.bat")
    print("\n💡 The watcher checks every 5 minutes and creates")
    print("   action files in /Needs_Action/ when comments found.")
    
except Exception as e:
    print(f"❌ Error: {e}")
