"""
Simple Facebook POST Test - No Playwright

Tests Facebook MCP server directly using requests library.
"""

import requests
import json
import sys
from pathlib import Path

# Configuration
MCP_SERVER_URL = "http://localhost:8812"

def test_facebook_post(message: str):
    """Test posting to Facebook via MCP server."""
    
    url = f"{MCP_SERVER_URL}/"
    
    payload = {
        "tool": "facebook_post",
        "params": {
            "message": message
        }
    }
    
    try:
        response = requests.post(url, json=payload, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Success!")
            print(json.dumps(result, indent=2))
            return result.get("status") != "error"
        else:
            print(f"❌ Error: {response.status_code}")
            print(response.text)
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Connection refused - Is the MCP server running?")
        print(f"   URL: {url}")
        print("\nStart the server with:")
        print("   python mcp_servers\\facebook_mcp_server.py --port 8812")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def test_facebook_connect():
    """Test Facebook connection."""
    
    url = f"{MCP_SERVER_URL}/"
    
    try:
        response = requests.get(url, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Server info:")
            print(json.dumps(result, indent=2))
            return True
        else:
            print(f"❌ Error: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


if __name__ == "__main__":
    print("="*60)
    print("  FACEBOOK MCP SERVER TEST")
    print("="*60)
    print()
    
    # Test 1: Connection
    print("1. Testing connection...")
    if test_facebook_connect():
        print("   ✅ Connected to Facebook\n")
    else:
        print("   ❌ Connection failed\n")
        sys.exit(1)
    
    # Test 2: Post
    message = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "Hello from AI Employee Gold Tier! Testing auto-post."
    
    print(f"2. Posting message: {message[:50]}...")
    if test_facebook_post(message):
        print("   ✅ Post successful!\n")
    else:
        print("   ❌ Post failed\n")
    
    print("="*60)
    print("  TEST COMPLETE")
    print("="*60)
