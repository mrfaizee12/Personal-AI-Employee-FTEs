"""
Facebook/Instagram Watcher - Gold Tier

This watcher monitors Facebook Page and Instagram Business account for:
- New comments on posts
- New messages via Messenger
- Mentions and tags
- Post engagement thresholds

Uses Meta Graph API to poll for updates.

Usage:
    python facebook_watcher.py /path/to/vault --page-token TOKEN --instagram-id ID
"""

import sys
import time
import logging
import requests
import json
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from watchers.base_watcher import BaseWatcher

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class FacebookInstagramWatcher(BaseWatcher):
    """Watcher for Facebook and Instagram activity."""

    def __init__(
        self,
        vault_path: str,
        page_access_token: str,
        page_id: str = None,
        instagram_account_id: str = None,
        check_interval: int = 300,  # 5 minutes
        keywords: List[str] = None
    ):
        """
        Initialize Facebook/Instagram watcher.

        Args:
            vault_path: Path to Obsidian vault
            page_access_token: Facebook Page Access Token
            page_id: Facebook Page ID (optional, auto-detected if not provided)
            instagram_account_id: Instagram Business Account ID (optional)
            check_interval: Seconds between checks
            keywords: Keywords to monitor for (urgent, invoice, etc.)
        """
        super().__init__(vault_path, check_interval)

        self.page_access_token = page_access_token
        self.page_id = page_id
        self.instagram_account_id = instagram_account_id
        self.graph_url = "https://graph.facebook.com/v19.0"
        self.session = requests.Session()
        
        # Auto-detect page ID if not provided
        if not self.page_id and self.page_access_token:
            self.page_id = self._get_page_id()

        # Keywords to monitor
        self.keywords = keywords or [
            'urgent', 'asap', 'invoice', 'payment', 'help',
            'question', 'complaint', 'order', 'purchase', 'buy'
        ]

        # Track last check times
        self.last_check_file = self.vault_path / '.facebook_last_check.json'
        self.last_check = self._load_last_check()

        # Track processed items to avoid duplicates
        self.processed_comments = set()
        self.processed_messages = set()
    
    def _get_page_id(self) -> str:
        """Get the Page ID from the access token."""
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
        
    def _load_last_check(self) -> Dict:
        """Load last check timestamp from file."""
        if self.last_check_file.exists():
            try:
                data = json.loads(self.last_check_file.read_text())
                return data
            except:
                pass
        
        # Default to 1 hour ago
        one_hour_ago = (datetime.now() - timedelta(hours=1)).isoformat()
        return {
            'facebook': one_hour_ago,
            'instagram': one_hour_ago,
            'last_updated': one_hour_ago
        }
    
    def _save_last_check(self):
        """Save last check timestamp to file."""
        self.last_check['last_updated'] = datetime.now().isoformat()
        self.last_check_file.write_text(json.dumps(self.last_check, indent=2))
    
    def _get_facebook_posts(self, limit: int = 10) -> List[Dict]:
        """Get recent Facebook posts."""
        url = f"{self.graph_url}/me/posts"
        params = {
            'access_token': self.page_access_token,
            'fields': 'id,message,created_time,permalink_url',
            'limit': limit
        }
        
        response = self.session.get(url, params=params, timeout=30)
        result = response.json()
        
        return result.get('data', [])
    
    def _get_post_comments(self, post_id: str, since: str = None) -> List[Dict]:
        """Get comments on a Facebook post."""
        url = f"{self.graph_url}/{post_id}/comments"
        params = {
            'access_token': self.page_access_token,
            'fields': 'id,from,message,created_time,like_count',
            'limit': 100
        }
        
        if since:
            params['since'] = since
        
        response = self.session.get(url, params=params, timeout=30)
        result = response.json()
        
        return result.get('data', [])
    
    def _get_instagram_media(self, limit: int = 10) -> List[Dict]:
        """Get recent Instagram media."""
        if not self.instagram_account_id:
            return []
        
        url = f"{self.graph_url}/{self.instagram_account_id}/media"
        params = {
            'access_token': self.page_access_token,
            'fields': 'id,caption,media_type,timestamp,permalink',
            'limit': limit
        }
        
        response = self.session.get(url, params=params, timeout=30)
        result = response.json()
        
        return result.get('data', [])
    
    def _get_instagram_comments(self, media_id: str) -> List[Dict]:
        """Get comments on Instagram media."""
        if not self.instagram_account_id:
            return []
        
        url = f"{self.graph_url}/{media_id}/comments"
        params = {
            'access_token': self.page_access_token,
            'fields': 'id,from,text,timestamp,like_count'
        }
        
        response = self.session.get(url, params=params, timeout=30)
        result = response.json()
        
        return result.get('data', [])
    
    def _contains_keyword(self, text: str) -> bool:
        """Check if text contains monitored keywords."""
        if not text:
            return False
        
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in self.keywords)
    
    def check_for_updates(self) -> List[Dict]:
        """
        Check for new Facebook/Instagram activity.
        
        Returns:
            List of new items to process
        """
        items = []
        now = datetime.now()
        
        # Check Facebook posts and comments
        try:
            logger.info('Checking Facebook for new activity...')
            posts = self._get_facebook_posts(limit=10)
            
            for post in posts:
                post_id = post.get('id')
                created_time = post.get('created_time', '')
                
                # Get comments since last check
                comments = self._get_post_comments(post_id, since=self.last_check.get('facebook'))
                
                for comment in comments:
                    comment_id = comment.get('id')
                    
                    # Skip if already processed
                    if comment_id in self.processed_comments:
                        continue
                    
                    message = comment.get('message', '')
                    
                    # Check if comment contains keywords or is recent
                    if self._contains_keyword(message) or not self.last_check.get('facebook'):
                        items.append({
                            'type': 'facebook_comment',
                            'platform': 'facebook',
                            'post_id': post_id,
                            'comment_id': comment_id,
                            'from': comment.get('from', {}).get('name', 'Unknown'),
                            'message': message,
                            'created_time': comment.get('created_time'),
                            'likes': comment.get('like_count', 0),
                            'priority': 'high' if self._contains_keyword(message) else 'normal'
                        })
                        self.processed_comments.add(comment_id)
            
            if posts:
                self.last_check['facebook'] = now.isoformat()
                
        except Exception as e:
            logger.error(f'Error checking Facebook: {e}')
        
        # Check Instagram media and comments
        if self.instagram_account_id:
            try:
                logger.info('Checking Instagram for new activity...')
                media = self._get_instagram_media(limit=10)
                
                for item in media:
                    media_id = item.get('id')
                    
                    comments = self._get_instagram_comments(media_id)
                    
                    for comment in comments:
                        comment_id = comment.get('id')
                        
                        if comment_id in self.processed_comments:
                            continue
                        
                        text = comment.get('text', '')
                        
                        if self._contains_keyword(text) or not self.last_check.get('instagram'):
                            items.append({
                                'type': 'instagram_comment',
                                'platform': 'instagram',
                                'media_id': media_id,
                                'comment_id': comment_id,
                                'from': comment.get('from', {}).get('username', 'Unknown'),
                                'message': text,
                                'created_time': comment.get('timestamp'),
                                'likes': comment.get('like_count', 0),
                                'priority': 'high' if self._contains_keyword(text) else 'normal'
                            })
                            self.processed_comments.add(comment_id)
                
                if media:
                    self.last_check['instagram'] = now.isoformat()
                    
            except Exception as e:
                logger.error(f'Error checking Instagram: {e}')
        
        # Save last check time
        self._save_last_check()
        
        logger.info(f'Found {len(items)} new items')
        return items
    
    def create_action_file(self, item: Dict) -> Path:
        """
        Create action file in Needs_Action folder.
        
        Args:
            item: Item to process
            
        Returns:
            Path to created file
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        platform = item.get('platform', 'social')
        item_type = item.get('type', 'unknown')
        
        # Create filename
        filename = f"{platform.upper()}_{item_type}_{timestamp}.md"
        filepath = self.needs_action / filename
        
        # Create content
        from_user = item.get('from', 'Unknown')
        message = item.get('message', '')
        priority = item.get('priority', 'normal')
        
        # Determine suggested actions based on content
        suggested_actions = []
        
        if any(kw in message.lower() for kw in ['invoice', 'payment', 'price', 'cost']):
            suggested_actions.append('- [ ] Respond with pricing information')
            suggested_actions.append('- [ ] Create invoice in Odoo if needed')
        
        if any(kw in message.lower() for kw in ['urgent', 'asap', 'help']):
            suggested_actions.append('- [ ] Priority response required')
            suggested_actions.append('- [ ] Escalate if needed')
        
        if any(kw in message.lower() for kw in ['question', 'how', 'what', 'when']):
            suggested_actions.append('- [ ] Answer the question')
            suggested_actions.append('- [ ] Provide helpful information')
        
        if any(kw in message.lower() for kw in ['complaint', 'issue', 'problem']):
            suggested_actions.append('- [ ] Address the concern')
            suggested_actions.append('- [ ] Offer resolution')
        
        if not suggested_actions:
            suggested_actions.append('- [ ] Review and respond appropriately')
        
        suggested_actions.append('- [ ] Move to /Done after responding')
        
        content = f'''---
type: {item_type}
platform: {platform}
from: {from_user}
priority: {priority}
created: {datetime.now().isoformat()}
status: pending
post_id: {item.get('post_id') or item.get('media_id')}
comment_id: {item.get('comment_id')}
---

# {platform.title()} {item_type.replace('_', ' ').title()}

## Details

**From:** {from_user}
**Received:** {item.get('created_time', 'Unknown')}
**Priority:** {priority.title()}
**Likes:** {item.get('likes', 0)}

## Message

{message}

## Context

**Post/Media ID:** {item.get('post_id') or item.get('media_id')}
**Comment ID:** {item.get('comment_id')}

## Suggested Actions

{chr(10).join(suggested_actions)}

## Response Template

```
Hi {from_user.split()[0]},

Thank you for reaching out! 

[Your response here]

Best regards,
The Team
```

---
*Generated by AI Employee v1.0 (Gold Tier)*
'''
        
        filepath.write_text(content, encoding='utf-8')
        logger.info(f'Created action file: {filename}')
        
        return filepath
    
    def run(self):
        """Run the watcher loop."""
        logger.info(f'Starting {self.__class__.__name__}')
        logger.info(f'  Vault: {self.vault_path}')
        logger.info(f'  Check interval: {self.check_interval}s')
        logger.info(f'  Keywords: {self.keywords}')
        
        while True:
            try:
                items = self.check_for_updates()
                for item in items:
                    self.create_action_file(item)
            except Exception as e:
                logger.error(f'Error in watcher loop: {e}')
            
            time.sleep(self.check_interval)


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(description='Facebook/Instagram Watcher')
    parser.add_argument('vault_path', help='Path to Obsidian vault')
    parser.add_argument('--page-token', required=True, help='Facebook Page Access Token')
    parser.add_argument('--page-id', help='Facebook Page ID (optional, auto-detected if not provided)')
    parser.add_argument('--instagram-id', help='Instagram Business Account ID')
    parser.add_argument('--interval', type=int, default=300, help='Check interval in seconds')
    parser.add_argument('--keywords', nargs='+', help='Keywords to monitor')

    args = parser.parse_args()

    vault_path = Path(args.vault_path)

    if not vault_path.exists():
        print(f'Error: Vault path does not exist: {vault_path}')
        sys.exit(1)

    watcher = FacebookInstagramWatcher(
        vault_path=str(vault_path),
        page_access_token=args.page_token,
        page_id=args.page_id,
        instagram_account_id=args.instagram_id,
        check_interval=args.interval,
        keywords=args.keywords
    )

    watcher.run()


if __name__ == '__main__':
    main()
