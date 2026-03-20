# Facebook MCP Server - Setup and Usage Guide

**Quick Start Guide for Facebook Auto-Posting**

---

## ✅ Your Current Status

- **Facebook Credentials:** ✅ Configured and working
- **Facebook Page:** Faizan Anjum (ID: 1034396303089148)
- **Access Token:** ✅ Valid
- **Server:** Simple HTTP MCP Server

---

## 🚀 Quick Start (3 Steps)

### Step 1: Start the Facebook MCP Server

Open **Terminal 1**:

```powershell
cd G:\gitub-desktop\Personal-AI-Employee-FTEs\AI_Employee_Vault

python mcp_servers\facebook_mcp_simple.py --port 8812
```

**Keep this terminal running!**

You should see:
```
✅ Loaded .env: G:\...\AI_Employee_Vault\.env

============================================================
  FACEBOOK MCP SERVER (SIMPLE)
============================================================

Credentials check:
  META_PAGE_ACCESS_TOKEN: ✅ Loaded
  META_PAGE_ID: 1034396303089148

Starting server at http://0.0.0.0:8812
Press Ctrl+C to stop
```

### Step 2: Test the Server

Open **Terminal 2**:

```powershell
cd G:\gitub-desktop\Personal-AI-Employee-FTEs\AI_Employee_Vault

python test_facebook_post.py "Hello from AI Employee!"
```

Expected output:
```
✅ Success!
{
  "status": "success",
  "post_id": "1034396303089148_123456789",
  "message": "Posted successfully"
}
```

### Step 3: Post to Facebook

Use the test script with your message:

```powershell
python test_facebook_post.py "Your post message here"
```

---

## 📝 How It Works

### Architecture

```
AI Employee (Claude)
       ↓
Facebook MCP Server (HTTP :8812)
       ↓
Meta Graph API
       ↓
Facebook Page
```

### Server Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/` | GET | Server info |
| `/health` | GET | Health check |
| `/` | POST | Tool calls |

### Tool Calls

**Post to Facebook:**
```json
POST http://localhost:8812/
{
  "tool": "facebook_post",
  "params": {
    "message": "Hello World!"
  }
}
```

**Get Insights:**
```json
POST http://localhost:8812/
{
  "tool": "facebook_get_insights",
  "params": {
    "metrics": ["page_impressions_unique", "page_reach"]
  }
}
```

**Get Recent Posts:**
```json
POST http://localhost:8812/
{
  "tool": "facebook_get_recent_posts",
  "params": {
    "limit": 5
  }
}
```

---

## 🛠️ Available Tools

| Tool | Description | Parameters |
|------|-------------|------------|
| `facebook_post` | Create a new post | message, link, photo_url |
| `facebook_get_insights` | Get page analytics | metrics (array) |
| `facebook_get_recent_posts` | Get recent posts | limit |
| `facebook_get_comments` | Get comments on a post | post_id |

---

## 📋 Using with Python Scripts

### Example 1: Post to Facebook

```python
import requests

url = "http://localhost:8812/"
payload = {
    "tool": "facebook_post",
    "params": {
        "message": "Exciting news! Check out our latest product."
    }
}

response = requests.post(url, json=payload)
result = response.json()

if result.get("status") == "success":
    print(f"Posted! Post ID: {result['post_id']}")
else:
    print(f"Error: {result['error']}")
```

### Example 2: Post with Image

```python
payload = {
    "tool": "facebook_post",
    "params": {
        "message": "Beautiful sunset today!",
        "photo_url": "https://example.com/sunset.jpg"
    }
}
```

### Example 3: Get Insights

```python
payload = {
    "tool": "facebook_get_insights",
    "params": {
        "metrics": ["page_impressions_unique", "page_reach", "page_post_engagements"]
    }
}

response = requests.post("http://localhost:8812/", json=payload)
insights = response.json()

print(f"Reach: {insights['insights'][0]['values'][0]['value']}")
```

---

## 🔄 Integration with AI Employee

### Claude Code Integration

When Claude wants to post to Facebook, it will:

1. **Create a plan** in `/Plans/`
2. **Create approval file** in `/Pending_Approval/`
3. **Wait for human approval**
4. **Execute via MCP** when approved

### Example Workflow

```
1. User: "Post about our new product launch"

2. Claude creates:
   /Pending_Approval/APPROVAL_facebook_post_001.md
   
3. User moves file to /Approved/

4. Orchestrator calls:
   POST http://localhost:8812/
   {
     "tool": "facebook_post",
     "params": {"message": "Exciting product launch..."}
   }

5. Result logged to /Logs/
```

---

## ⚠️ Troubleshooting

### Server Won't Start

**Error:** `.env not found`

**Solution:**
```powershell
# Make sure you're in the vault directory
cd G:\gitub-desktop\Personal-AI-Employee-FTEs\AI_Employee_Vault

# Check .env exists
dir .env

# Run server
python mcp_servers\facebook_mcp_simple.py --port 8812
```

### Connection Refused

**Error:** `Connection refused on port 8812`

**Solution:**
1. Make sure server is running in Terminal 1
2. Check port is listening: `netstat -ano | findstr :8812`
3. Kill any old servers: `taskkill /F /IM python.exe`

### Post Fails - "Token Not Configured"

**Solution:**
1. Check .env has `META_PAGE_ACCESS_TOKEN`
2. Restart server after editing .env
3. Verify token is loaded (check server startup output)

### Post Fails - "Invalid Token"

**Solution:**
1. Token may have expired
2. Generate new token from Graph API Explorer
3. Update .env file
4. Restart server

---

## 🔐 Security Notes

- **Never commit .env** to git
- **Rotate tokens** every 60 days
- **Use HTTPS** in production
- **Restrict permissions** to minimum required

---

## 📚 Files Created

| File | Purpose |
|------|---------|
| `mcp_servers/facebook_mcp_simple.py` | Simple HTTP MCP server |
| `test_facebook_post.py` | Test script |
| `test_facebook_credentials.py` | Credential verification |
| `.env` | Your credentials (DO NOT COMMIT) |

---

## 🎯 Next Steps

1. **Test posting:** Use `test_facebook_post.py`
2. **Start watcher:** Run `facebook_watcher.py` to monitor comments
3. **Integrate with orchestrator:** Connect to AI Employee workflow
4. **Schedule posts:** Add cron/Task Scheduler entries

---

## 🆘 Quick Commands

```powershell
# Start server
python mcp_servers\facebook_mcp_simple.py --port 8812

# Test post
python test_facebook_post.py "Hello World"

# Check credentials
python test_facebook_credentials.py

# Check if server is running
netstat -ano | findstr :8812

# Kill all Python servers
taskkill /F /IM python.exe
```

---

*Facebook MCP Setup Guide v1.0*  
**Date:** March 16, 2026  
**AI Employee Gold Tier**
