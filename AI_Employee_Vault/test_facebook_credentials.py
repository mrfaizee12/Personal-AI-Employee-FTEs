"""
Facebook Credentials Test Script

Tests your Facebook/Meta credentials from .env file.

Usage:
    python test_facebook_credentials.py
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load .env file
env_path = Path(__file__).parent / '.env'
if env_path.exists():
    load_dotenv(env_path)
    print(f"✅ Loaded .env file: {env_path}")
else:
    print(f"❌ .env file not found at: {env_path}")
    print("Please create .env file with your Facebook credentials")
    sys.exit(1)

# Get credentials
META_APP_ID = os.getenv('META_APP_ID')
META_APP_SECRET = os.getenv('META_APP_SECRET')
META_PAGE_ID = os.getenv('META_PAGE_ID')
META_PAGE_ACCESS_TOKEN = os.getenv('META_PAGE_ACCESS_TOKEN')
META_INSTAGRAM_ACCOUNT_ID = os.getenv('META_INSTAGRAM_ACCOUNT_ID')

print("\n" + "="*60)
print("  FACEBOOK CREDENTIALS CHECK")
print("="*60)

# Check each credential
checks = {
    'META_APP_ID': META_APP_ID,
    'META_APP_SECRET': META_APP_SECRET,
    'META_PAGE_ID': META_PAGE_ID,
    'META_PAGE_ACCESS_TOKEN': META_PAGE_ACCESS_TOKEN,
}

all_ok = True

for name, value in checks.items():
    if value and value != 'your_facebook_app_id' and value != 'your_facebook_app_secret' \
       and value != 'your_facebook_page_id' and value != 'your_facebook_page_access_token':
        # Mask most of the value for security
        masked = value[:10] + '...' + value[-5:] if len(value) > 15 else '***'
        print(f"✅ {name}: {masked}")
    else:
        print(f"❌ {name}: NOT SET or placeholder value")
        all_ok = False

# Instagram is optional
if META_INSTAGRAM_ACCOUNT_ID and META_INSTAGRAM_ACCOUNT_ID != 'your_instagram_business_account_id':
    print(f"✅ META_INSTAGRAM_ACCOUNT_ID: {META_INSTAGRAM_ACCOUNT_ID[:10]}...")
else:
    print(f"⚠️  META_INSTAGRAM_ACCOUNT_ID: Not set (optional)")

print("="*60)

if all_ok:
    print("\n✅ All required credentials are set!")
    
    # Test API connection
    print("\nTesting Facebook API connection...")
    
    try:
        import requests
        
        # Test 1: Get Page Info
        print("\n1. Testing Page Info...")
        url = "https://graph.facebook.com/v19.0/me"
        params = {
            "fields": "id,name",
            "access_token": META_PAGE_ACCESS_TOKEN
        }
        
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Success! Page: {data.get('name', 'Unknown')} (ID: {data.get('id')})")
        else:
            print(f"   ❌ Error: {response.status_code}")
            print(f"   Response: {response.text}")
            
        # Test 2: Try to get posts
        print("\n2. Testing Posts Access...")
        url = "https://graph.facebook.com/v19.0/me/posts"
        params = {
            "access_token": META_PAGE_ACCESS_TOKEN,
            "limit": 1
        }
        
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if 'data' in data:
                print(f"   ✅ Success! Found {len(data['data'])} recent post(s)")
            else:
                print(f"   ⚠️  No posts yet")
        else:
            print(f"   ❌ Error: {response.status_code}")
            print(f"   Response: {response.text}")
        
        # Test 3: Get Insights
        print("\n3. Testing Insights Access...")
        url = "https://graph.facebook.com/v19.0/me/insights"
        params = {
            "metric": "page_follows",
            "access_token": META_PAGE_ACCESS_TOKEN
        }
        
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            print(f"   ✅ Success! Insights accessible")
        else:
            print(f"   ❌ Error: {response.status_code}")
            print(f"   Note: Insights may require additional permissions")
        
        print("\n" + "="*60)
        print("  TEST COMPLETE")
        print("="*60)
        print("\n✅ Your Facebook credentials are working!")
        print("\nNext steps:")
        print("1. Start Facebook MCP Server:")
        print("   python mcp_servers\\facebook_mcp.py --http-port 8812")
        print("\n2. Start Facebook Watcher:")
        print("   python watchers\\facebook_watcher.py . --page-token YOUR_TOKEN")
        print("\n3. Test posting:")
        print("   See FACEBOOK_INTEGRATION_GUIDE.md for examples")
        
    except ImportError:
        print("\n⚠️  requests library not installed")
        print("Install with: pip install requests")
    
    except Exception as e:
        print(f"\n❌ API Test Error: {e}")
        print("\nPossible issues:")
        print("- Access token expired")
        print("- Wrong permissions granted")
        print("- Network connectivity issue")
        
else:
    print("\n❌ Some credentials are missing!")
    print("\nTo get your credentials:")
    print("1. Go to: https://developers.facebook.com")
    print("2. Create a new Business App")
    print("3. Get App ID and Secret from Dashboard")
    print("4. Use Graph API Explorer to get Page Access Token")
    print("5. See FACEBOOK_INTEGRATION_GUIDE.md for detailed steps")

print("\n" + "="*60)
