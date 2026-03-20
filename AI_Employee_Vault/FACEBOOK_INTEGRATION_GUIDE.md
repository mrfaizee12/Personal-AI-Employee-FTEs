# Facebook Integration Guide

**Complete Guide to Auto-Posting and Comment Monitoring**

---

## 📘 How Facebook Integration Works

Your AI Employee uses the **Meta Graph API** to:
1. **Post automatically** to your Facebook Page
2. **Monitor comments** on your posts
3. **Track engagement** (likes, shares, reactions)
4. **Post to Instagram** (if connected)

---

## 🔑 Required Facebook Credentials

You need to obtain these from Meta Developer Platform:

| Variable | Description | Where to Find |
|----------|-------------|---------------|
| `META_APP_ID` | Facebook App ID | Meta Developer Dashboard |
| `META_APP_SECRET` | Facebook App Secret | Meta Developer Dashboard → Settings |
| `META_PAGE_ID` | Your Facebook Page ID | Graph API Explorer or Page Settings |
| `META_PAGE_ACCESS_TOKEN` | Page Access Token | Graph API Explorer |
| `META_INSTAGRAM_ACCOUNT_ID` | Instagram Business ID | Graph API (if using Instagram) |

---

## 📝 Step-by-Step: Get Facebook Credentials

### Step 1: Create Meta Developer App

1. Go to **https://developers.facebook.com**
2. Click **My Apps** → **Create App**
3. Select **Business** as app type
4. Fill in:
   - **App Name:** AI Employee Social
   - **App Contact Email:** your-email@example.com
5. Click **Create App**
6. Copy **App ID** and **App Secret** to `.env`

---

### Step 2: Get Page Access Token

1. Go to **Graph API Explorer**:
   https://developers.facebook.com/tools/explorer/

2. Select your app from dropdown

3. Click **Get Token** → **Get Page Access Token**

4. Select your Facebook Page

5. Grant these permissions:
   - ✅ `pages_manage_posts` - Create posts
   - ✅ `pages_read_engagement` - Read comments/likes
   - ✅ `pages_read_user_content` - Read user posts
   - ✅ `publish_to_groups` - Post to groups (optional)
   - ✅ `instagram_basic` - Basic Instagram info
   - ✅ `instagram_content_publish` - Post to Instagram

6. Copy the **Access Token** → This is your `META_PAGE_ACCESS_TOKEN`

---

### Step 3: Get Your Page ID

**Method 1: From Graph API Explorer**

```
GET https://graph.facebook.com/v19.0/me?access_token=YOUR_PAGE_ACCESS_TOKEN
```

Response:
```json
{
  "id": "123456789012345",
  "name": "Your Page Name"
}
```

The `id` is your **Page ID** → `META_PAGE_ID`

**Method 2: From Page Settings**

1. Go to your Facebook Page
2. Click **Settings** → **Page Info**
3. Scroll down to find **Facebook Page ID**

---

### Step 4: Connect Instagram (Optional)

1. Convert Instagram to **Business Account**:
   - Instagram Settings → Account → Switch to Professional Account
   - Select **Business** category

2. Connect Instagram to Facebook Page:
   - Facebook Page → Settings → Instagram
   - Click **Connect Account**
   - Login to Instagram

3. Get Instagram Account ID:

```
GET https://graph.facebook.com/v19.0/me?fields=instagram_business_account&access_token=YOUR_PAGE_ACCESS_TOKEN
```

Response:
```json
{
  "instagram_business_account": {
    "id": "17841405822304914"
  }
}
```

Copy the `id` → `META_INSTAGRAM_ACCOUNT_ID`

---

## 🔧 How Auto-Posting Works

### Facebook MCP Server Flow

```
User/Claude → facebook_post() → Meta Graph API → Facebook Page
                                    ↓
                            Returns Post ID
                                    ↓
                            Logs to Audit
```

### Example: Post to Facebook

```python
# Start Facebook MCP Server
python mcp_servers/facebook_mcp.py --http-port 8812

# Post via MCP Client
python mcp-client.py call -u http://localhost:8812 \
  -t facebook_post \
  -p '{"message": "Exciting news! Check out our latest product."}'
```

### Example: Post with Image

```python
python mcp-client.py call -u http://localhost:8812 \
  -t facebook_post \
  -p '{
    "message": "Beautiful sunset today! 🌅",
    "photo_url": "https://example.com/sunset.jpg"
  }'
```

### Example: Schedule Post

```python
python mcp-client.py call -u http://localhost:8812 \
  -t facebook_post \
  -p '{
    "message": "Tomorrow\'s webinar starts at 3 PM!",
    "scheduled_time": "2026-03-20T15:00:00+0000"
  }'
```

---

## 🔍 How Comment Monitoring Works

### Facebook Watcher Flow

```
Every 5 minutes:
  ↓
Facebook Watcher polls Graph API
  ↓
GET /posts → GET /comments for each post
  ↓
Check if comment contains keywords
  ↓
Create action file in /Needs_Action
  ↓
Claude reads and drafts response
  ↓
HITL approval → Post reply
```

### Watcher Configuration

```powershell
# Start Facebook Watcher
python watchers/facebook_watcher.py . \
  --page-token YOUR_PAGE_ACCESS_TOKEN \
  --page-id YOUR_PAGE_ID \
  --instagram-id YOUR_INSTAGRAM_ID \
  --interval 300 \
  --keywords urgent invoice payment help question complaint
```

### What Gets Monitored

The watcher looks for comments containing these keywords:
- `urgent`, `asap` - Priority responses
- `invoice`, `payment`, `price` - Sales inquiries
- `help`, `question` - Support requests
- `complaint`, `issue`, `problem` - Customer service

### Action File Created

When a matching comment is found:

```markdown
---
type: facebook_comment
platform: facebook
from: John Doe
priority: high
created: 2026-03-16T10:30:00
post_id: 123456789_987654321
comment_id: 123456789_111222333
---

# Facebook Comment

**From:** John Doe
**Message:** "Hi, do you have an invoice for my recent order?"
**Priority:** High
**Likes:** 0

## Suggested Actions

- [ ] Respond with pricing information
- [ ] Create invoice in Odoo if needed
- [ ] Move to /Done after responding
```

---

## 📊 Getting Insights/Analytics

### Facebook Page Insights

```python
python mcp-client.py call -u http://localhost:8812 \
  -t facebook_get_insights
```

Returns:
- Page impressions
- Reach
- Post engagements
- Page likes
- Page follows

### Post-Specific Insights

```python
python mcp-client.py call -u http://localhost:8812 \
  -t facebook_get_post_insights \
  -p '{"post_id": "123456789_987654321"}'
```

Returns:
- Post impressions
- Engagements
- Clicks
- Shares

### Get Recent Posts

```python
python mcp-client.py call -u http://localhost:8812 \
  -t facebook_get_recent_posts \
  -p '{"limit": 10}'
```

---

## 🔄 Automated Workflow Example

### Complete Auto-Posting + Monitoring Flow

```
1. User creates post request in /Needs_Action/social_post.md

2. Claude reads and creates approval file:
   /Pending_Approval/APPROVAL_facebook_post_001.md

3. User moves file to /Approved

4. Orchestrator executes:
   → Calls facebook_post() MCP tool
   → Post published to Facebook
   → Logs to audit

5. Facebook Watcher (running every 5 min):
   → Detects new comments on post
   → Checks for keywords
   → Creates action files for responses

6. Claude drafts responses

7. User approves responses

8. Watcher posts replies via MCP

9. Weekly CEO Briefing includes:
   → Post performance metrics
   → Comment response rate
   → Engagement trends
```

---

## 🛠️ Testing Your Integration

### Test 1: Verify Connection

```powershell
# Start MCP Server
python mcp_servers/facebook_mcp.py --http-port 8812

# Test connection
python mcp-client.py call -u http://localhost:8812 \
  -t facebook_connect \
  -p '{}'
```

Expected response:
```json
{
  "status": "connected",
  "facebook": true,
  "page_id": "123456789012345",
  "test_result": "success"
}
```

### Test 2: Post Test Message

```powershell
python mcp-client.py call -u http://localhost:8812 \
  -t facebook_post \
  -p '{"message": "Test post from AI Employee Gold Tier"}'
```

### Test 3: Get Insights

```powershell
python mcp-client.py call -u http://localhost:8812 \
  -t facebook_get_insights
```

### Test 4: Start Watcher

```powershell
python watchers/facebook_watcher.py . \
  --page-token YOUR_TOKEN \
  --page-id YOUR_PAGE_ID \
  --interval 60
```

Check if action files are created in `/Needs_Action/`

---

## ⚠️ Common Issues & Solutions

### Issue 1: "Invalid Access Token"

**Cause:** Token expired or wrong permissions

**Solution:**
1. Go to Graph API Explorer
2. Generate new token with all required permissions
3. Update `.env` file
4. Restart MCP server

### Issue 2: "Page Not Found"

**Cause:** Wrong Page ID or token doesn't have page access

**Solution:**
1. Verify Page ID from Graph API
2. Ensure you're admin of the page
3. Re-grant page permissions in token

### Issue 3: "Instagram Not Connected"

**Cause:** Instagram not linked to Facebook Page

**Solution:**
1. Go to Facebook Page Settings → Instagram
2. Connect Instagram Business Account
3. Get new Instagram Account ID

### Issue 4: Watcher Not Creating Files

**Cause:** No matching keywords or API error

**Solution:**
```powershell
# Check watcher logs
Get-Content watchers\*.log -Tail 50

# Test with debug mode
python watchers/facebook_watcher.py . --page-token TOKEN --debug
```

### Issue 5: Token Expires Quickly

**Cause:** Using short-lived token

**Solution:** Exchange for long-lived token (60 days):

```python
python mcp-client.py call -u http://localhost:8812 \
  -t facebook_get_long_lived_token \
  -p '{"short_lived_token": "YOUR_SHORT_TOKEN"}'
```

---

## 📅 Token Expiration Schedule

| Token Type | Expires | Action |
|------------|---------|--------|
| Short-lived | 1-2 hours | Exchange immediately |
| Long-lived | 60 days | Set reminder to refresh |
| System User | Never | Best for production |

**Recommendation:** Set calendar reminder to refresh token every 45 days.

---

## 🔐 Security Best Practices

1. **Never commit `.env` file** to git
2. **Use System User tokens** for production (never expire)
3. **Rotate tokens** every 60 days
4. **Limit permissions** to only what's needed
5. **Monitor access** via audit logs

---

## 📚 API Reference

### Graph API Endpoints Used

```
# Get Page Info
GET /v19.0/me?fields=id,name

# Create Post
POST /v19.0/me/feed?message=TEXT

# Get Comments
GET /v19.0/{post-id}/comments

# Get Insights
GET /v19.0/{page-id}/insights?metric=page_impressions_unique

# Instagram Post
POST /v19.0/{ig-account-id}/media
```

---

## 🎯 Quick Command Reference

```powershell
# Start MCP Server
python mcp_servers\facebook_mcp.py --http-port 8812

# Start Watcher
python watchers\facebook_watcher.py . --page-token TOKEN --page-id ID

# Post to Facebook
python mcp-client.py call -u http://localhost:8812 \
  -t facebook_post -p '{"message":"Hello World"}'

# Get Insights
python mcp-client.py call -u http://localhost:8812 \
  -t facebook_get_insights

# Get Recent Comments
python mcp-client.py call -u http://localhost:8812 \
  -t facebook_get_comments -p '{"post_id":"POST_ID"}'
```

---

## 🆘 Support Resources

- **Meta Graph API Docs:** https://developers.facebook.com/docs/graph-api
- **Facebook Login:** https://developers.facebook.com/docs/facebook-login
- **Instagram Graph API:** https://developers.facebook.com/docs/instagram-api
- **Graph API Explorer:** https://developers.facebook.com/tools/explorer

---

*Facebook Integration Guide v1.0*  
**Date:** March 16, 2026  
**AI Employee Gold Tier**
