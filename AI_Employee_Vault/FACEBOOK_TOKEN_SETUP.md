# How to Get Facebook Access Token with Correct Permissions

**Your token expired or missing required permissions**

---

## ⚠️ Current Issue

```
(#200) If posting to a page, requires both pages_read_engagement 
and pages_manage_posts as an admin with sufficient administrative permission
```

This means your token doesn't have the **posting permissions**.

---

## ✅ Solution: Get Token with All Permissions

### Step 1: Go to Graph API Explorer

Open: **https://developers.facebook.com/tools/explorer/**

### Step 2: Select Your App

From the dropdown at top, select: **AI Employee Social** (or your app name)

### Step 3: Get Page Access Token

1. Click **"Get Token"** button
2. Click **"Get Page Access Token"**
3. A popup will appear

### Step 4: Grant ALL Required Permissions

In the popup, you'll see permission checkboxes. **Check ALL of these:**

- ✅ **pages_manage_posts** (REQUIRED for posting)
- ✅ **pages_read_engagement** (REQUIRED for reading insights)
- ✅ **pages_read_user_content** (REQUIRED for reading comments)
- ✅ **publish_to_groups** (Optional, for group posting)
- ✅ **pages_show_list** (Optional)

**IMPORTANT:** You must check `pages_manage_posts` or posting will fail!

### Step 5: Select Your Page

1. After granting permissions, you'll see a list of pages you admin
2. Select: **Faizan Anjum** (or your page name)
3. Click **"Allow"** or **"Continue"**

### Step 6: Copy the Access Token

The token field will now show a **long string** starting with:
```
EAANkEd4ch3oBQ...
```

**Copy this entire string** - this is your new `META_PAGE_ACCESS_TOKEN`

### Step 7: Update .env File

1. Open: `G:\gitub-desktop\Personal-AI-Employee-FTEs\AI_Employee_Vault\.env`

2. Find this line:
   ```
   META_PAGE_ACCESS_TOKEN=old_token_here
   ```

3. **Replace with your new token**:
   ```
   META_PAGE_ACCESS_TOKEN=EAANkEd4ch3oBQw...YOUR_NEW_TOKEN
   ```

4. **Save the file**

### Step 8: Restart the Server

**Important:** The server must be restarted to load the new token!

```powershell
# Kill old server
taskkill /F /IM python.exe

# Start new server
cd G:\gitub-desktop\Personal-AI-Employee-FTEs\AI_Employee_Vault
python mcp_servers\facebook_mcp_simple.py --port 8812
```

### Step 9: Test Posting

```powershell
python test_facebook_post.py "Testing new permissions!"
```

You should see:
```
✅ Success!
{
  "status": "success",
  "post_id": "1034396303089148_123456789",
  "message": "Posted successfully"
}
```

---

## 🔍 Verify Your Permissions

After getting the token, verify it has correct permissions:

```
GET https://graph.facebook.com/v19.0/me/permissions?access_token=YOUR_TOKEN
```

You should see:
```json
{
  "data": [
    {"permission": "pages_manage_posts", "status": "granted"},
    {"permission": "pages_read_engagement", "status": "granted"},
    ...
  ]
}
```

---

## ⏰ Token Expiration

**Short-lived tokens** expire in **1-2 hours**.

**To get a 60-day token:**

1. Go to: https://developers.facebook.com/tools/access_token/
2. Find your short-lived token
3. Click **"Extend Access Token"**
4. Copy the new long-lived token
5. Update `.env` file
6. Restart server

---

## 🆘 Still Getting Errors?

### Error: "Invalid OAuth Access Token"

**Solution:** Token format is wrong. Make sure:
- No extra spaces
- Starts with `EAAN`
- Copied entire string

### Error: "Session has expired"

**Solution:** Get a new token following steps above.

### Error: "Missing permissions"

**Solution:** Make sure you checked `pages_manage_posts` permission in Step 4.

### Error: "User is not an admin"

**Solution:** You must be an **admin** of the Facebook Page, not just an editor.

---

## 📞 Quick Checklist

Before posting, verify:

- [ ] Token starts with `EAAN`
- [ ] `pages_manage_posts` permission granted
- [ ] `pages_read_engagement` permission granted
- [ ] You are admin of the page
- [ ] Server restarted after updating `.env`
- [ ] Server running on port 8812

---

*Facebook Token Setup Guide*  
**Updated:** March 17, 2026
