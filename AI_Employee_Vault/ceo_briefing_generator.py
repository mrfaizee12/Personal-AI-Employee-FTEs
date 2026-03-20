"""
Weekly Business Audit & CEO Briefing Generator - Gold Tier

This script generates comprehensive weekly business briefings including:
- Revenue and accounting summary from Odoo
- Social media performance (Facebook, Instagram, LinkedIn)
- Task completion analysis
- Bottleneck identification
- Proactive suggestions

Generates briefing files in /Briefings/ directory.

Usage:
    python ceo_briefing_generator.py /path/to/vault --odoo-host localhost --meta-token TOKEN
"""

import sys
import json
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CEOBriefingGenerator:
    """Generate weekly CEO briefings."""
    
    def __init__(
        self,
        vault_path: str,
        odoo_client=None,
        meta_client=None
    ):
        """
        Initialize briefing generator.
        
        Args:
            vault_path: Path to Obsidian vault
            odoo_client: OdooClient instance (optional)
            meta_client: MetaClient instance (optional)
        """
        self.vault_path = Path(vault_path)
        self.briefings_dir = self.vault_path / 'Briefings'
        self.done_dir = self.vault_path / 'Done'
        self.accounting_dir = self.vault_path / 'Accounting'
        self.plans_dir = self.vault_path / 'Plans'
        
        self.briefings_dir.mkdir(parents=True, exist_ok=True)
        
        self.odoo_client = odoo_client
        self.meta_client = meta_client
        
    def get_week_dates(self) -> tuple:
        """Get start and end dates for current week (Monday-Sunday)."""
        today = datetime.now()
        # Get last Monday
        last_monday = today - timedelta(days=today.weekday())
        # Get next Sunday
        next_sunday = last_monday + timedelta(days=6)
        
        return last_monday, next_sunday
    
    def get_completed_tasks_this_week(self) -> List[Dict]:
        """Get tasks completed this week from /Done folder."""
        tasks = []
        monday, _ = self.get_week_dates()
        
        try:
            for file in self.done_dir.iterdir():
                if file.suffix == '.md':
                    try:
                        mtime = datetime.fromtimestamp(file.stat().st_mtime)
                        if mtime >= monday:
                            content = file.read_text(encoding='utf-8')
                            
                            # Extract task info
                            task = {
                                'file': file.name,
                                'completed_date': mtime.strftime('%Y-%m-%d'),
                                'type': self._extract_type(content),
                                'summary': self._extract_summary(content)
                            }
                            tasks.append(task)
                    except Exception as e:
                        logger.debug(f'Error reading file {file}: {e}')
        except Exception as e:
            logger.error(f'Error reading Done folder: {e}')
        
        return tasks
    
    def _extract_type(self, content: str) -> str:
        """Extract task type from frontmatter."""
        import re
        match = re.search(r'type:\s*(\w+)', content)
        return match.group(1) if match else 'unknown'
    
    def _extract_summary(self, content: str) -> str:
        """Extract brief summary from content."""
        import re
        
        # Try to get subject or first line
        match = re.search(r'subject:\s*(.+)', content)
        if match:
            return match.group(1).strip()[:100]
        
        # Get first non-empty line after frontmatter
        lines = content.split('\n')
        for line in lines:
            if line.strip() and not line.startswith('---'):
                return line.strip()[:100]
        
        return 'Task completed'
    
    def get_odoo_accounting_summary(self) -> Dict[str, Any]:
        """Get accounting summary from Odoo."""
        if not self.odoo_client:
            return {
                'status': 'not_connected',
                'message': 'Odoo client not configured'
            }
        
        try:
            summary = self.odoo_client.odoo_get_account_summary()
            return summary
        except Exception as e:
            logger.error(f'Error getting Odoo summary: {e}')
            return {
                'status': 'error',
                'error': str(e)
            }
    
    def get_social_media_summary(self) -> Dict[str, Any]:
        """Get social media summary from Meta APIs."""
        if not self.meta_client:
            return {
                'status': 'not_connected',
                'message': 'Meta client not configured'
            }
        
        try:
            summary = self.meta_client.generate_social_media_summary()
            return summary
        except Exception as e:
            logger.error(f'Error getting social media summary: {e}')
            return {
                'status': 'error',
                'error': str(e)
            }
    
    def analyze_bottlenecks(self, tasks: List[Dict]) -> List[Dict]:
        """Analyze tasks to identify bottlenecks."""
        bottlenecks = []
        
        # Group tasks by type
        by_type = {}
        for task in tasks:
            task_type = task.get('type', 'unknown')
            if task_type not in by_type:
                by_type[task_type] = []
            by_type[task_type].append(task)
        
        # Identify patterns
        for task_type, type_tasks in by_type.items():
            count = len(type_tasks)
            
            # If many tasks of same type, might be a bottleneck
            if count >= 5:
                bottlenecks.append({
                    'type': 'high_volume',
                    'category': task_type,
                    'count': count,
                    'suggestion': f'Consider automating {task_type} tasks'
                })
        
        return bottlenecks
    
    def generate_proactive_suggestions(
        self,
        accounting: Dict,
        social: Dict,
        tasks: List[Dict]
    ) -> List[Dict]:
        """Generate proactive business suggestions."""
        suggestions = []
        
        # Accounting-based suggestions
        if accounting.get('status') == 'success':
            summary = accounting.get('summary', {})
            
            # High receivables
            if summary.get('total_receivables', 0) > 10000:
                suggestions.append({
                    'category': 'cash_flow',
                    'priority': 'high',
                    'title': 'High Accounts Receivable',
                    'description': f"${summary.get('total_receivables'):,.2f} in unpaid invoices",
                    'action': 'Consider sending payment reminders to customers'
                })
            
            # Low monthly revenue
            if summary.get('monthly_revenue', 0) < 5000:
                suggestions.append({
                    'category': 'revenue',
                    'priority': 'high',
                    'title': 'Revenue Below Target',
                    'description': f"MTD revenue: ${summary.get('monthly_revenue'):,.2f}",
                    'action': 'Review sales pipeline and marketing efforts'
                })
        
        # Social media suggestions
        if social.get('status') == 'success':
            suggestions.append({
                'category': 'social_media',
                'priority': 'medium',
                'title': 'Social Media Activity',
                'description': 'Review engagement metrics for optimization',
                'action': 'Consider increasing posting frequency'
            })
        
        # Task-based suggestions
        if len(tasks) < 10:
            suggestions.append({
                'category': 'productivity',
                'priority': 'low',
                'title': 'Low Task Volume',
                'description': f'Only {len(tasks)} tasks completed this week',
                'action': 'Review business development activities'
            })
        
        return suggestions
    
    def generate_briefing(self) -> Path:
        """
        Generate the weekly CEO briefing.
        
        Returns:
            Path to generated briefing file
        """
        # Get dates
        monday, sunday = self.get_week_dates()
        week_start = monday.strftime('%Y-%m-%d')
        week_end = sunday.strftime('%Y-%m-%d')
        
        # Get data
        tasks = self.get_completed_tasks_this_week()
        accounting = self.get_odoo_accounting_summary()
        social = self.get_social_media_summary()
        bottlenecks = self.analyze_bottlenecks(tasks)
        suggestions = self.generate_proactive_suggestions(accounting, social, tasks)
        
        # Generate briefing content
        briefing_date = datetime.now().strftime('%Y-%m-%d')
        filename = f"{briefing_date}_Weekly_CEO_Briefing.md"
        
        # Calculate metrics
        total_tasks = len(tasks)
        revenue_mtd = accounting.get('summary', {}).get('monthly_revenue', 0) if accounting.get('status') == 'success' else 0
        receivables = accounting.get('summary', {}).get('total_receivables', 0) if accounting.get('status') == 'success' else 0
        
        content = f'''---
generated: {datetime.now().isoformat()}
period: {week_start} to {week_end}
type: weekly_ceo_briefing
---

# 📊 Weekly CEO Briefing

**Generated:** {briefing_date}  
**Period:** {week_start} to {week_end}

---

## 🎯 Executive Summary

{self._generate_executive_summary(tasks, accounting, social)}

---

## 💰 Revenue & Accounting

### Key Metrics

| Metric | Value | Status |
|--------|-------|--------|
| MTD Revenue | ${revenue_mtd:,.2f} | {self._revenue_status(revenue_mtd)} |
| Accounts Receivable | ${receivables:,.2f} | {"⚠️ High" if receivables > 10000 else "✅ Normal"} |
| Tasks Completed | {total_tasks} | {"✅ Good" if total_tasks >= 10 else "⚠️ Low"} |

### Odoo Accounting Summary

{self._format_accounting_details(accounting)}

---

## ✅ Completed Tasks This Week

**Total:** {total_tasks} tasks

{self._format_tasks_list(tasks)}

---

## 📱 Social Media Performance

{self._format_social_media_details(social)}

---

## ⚠️ Bottlenecks Identified

{self._format_bottlenecks(bottlenecks)}

---

## 💡 Proactive Suggestions

{self._format_suggestions(suggestions)}

---

## 📅 Upcoming Deadlines

{self._get_upcoming_deadlines()}

---

## 🎯 Business Goals Progress

{self._get_goals_progress()}

---

*Generated by AI Employee v1.0 (Gold Tier)*  
*Next briefing: {(datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d')}*
'''
        
        # Write briefing
        filepath = self.briefings_dir / filename
        filepath.write_text(content, encoding='utf-8')
        
        logger.info(f'Generated CEO briefing: {filename}')
        
        return filepath
    
    def _generate_executive_summary(self, tasks, accounting, social) -> str:
        """Generate executive summary paragraph."""
        revenue = accounting.get('summary', {}).get('monthly_revenue', 0) if accounting.get('status') == 'success' else 0
        
        summary_parts = []
        
        if revenue > 10000:
            summary_parts.append(f"Strong revenue performance with ${revenue:,.2f} MTD.")
        elif revenue > 5000:
            summary_parts.append(f"Steady revenue at ${revenue:,.2f} MTD.")
        else:
            summary_parts.append(f"Revenue opportunity identified at ${revenue:,.2f} MTD.")
        
        if len(tasks) >= 15:
            summary_parts.append(f"High productivity with {len(tasks)} tasks completed.")
        elif len(tasks) >= 5:
            summary_parts.append(f"Moderate activity with {len(tasks)} tasks completed.")
        else:
            summary_parts.append(f"Low activity level with only {len(tasks)} tasks completed.")
        
        return " ".join(summary_parts)
    
    def _revenue_status(self, revenue: float) -> str:
        """Get revenue status emoji."""
        if revenue >= 10000:
            return "✅ Excellent"
        elif revenue >= 5000:
            return "✅ Good"
        else:
            return "⚠️ Needs Attention"
    
    def _format_accounting_details(self, accounting: Dict) -> str:
        """Format accounting details for briefing."""
        if accounting.get('status') != 'success':
            return "*Odoo integration not configured or error occurred*"
        
        summary = accounting.get('summary', {})
        
        return f"""
- **Total Receivables:** ${summary.get('total_receivables', 0):,.2f}
- **Total Payables:** ${summary.get('total_payables', 0):,.2f}
- **Monthly Revenue:** ${summary.get('monthly_revenue', 0):,.2f}
- **Unpaid Invoices:** {summary.get('unpaid_invoices', 0)}
- **Unpaid Bills:** {summary.get('unpaid_bills', 0)}
"""
    
    def _format_tasks_list(self, tasks: List[Dict]) -> str:
        """Format tasks list for briefing."""
        if not tasks:
            return "*No tasks completed this week*"
        
        # Group by type
        by_type = {}
        for task in tasks:
            task_type = task.get('type', 'unknown')
            if task_type not in by_type:
                by_type[task_type] = []
            by_type[task_type].append(task)
        
        output = []
        for task_type, type_tasks in by_type.items():
            output.append(f"\n### {task_type.replace('_', ' ').title()}\n")
            for task in type_tasks[:5]:  # Show max 5 per type
                output.append(f"- [{task.get('completed_date')}] {task.get('summary', 'Task')[:60]}")
        
        return "\n".join(output)
    
    def _format_social_media_details(self, social: Dict) -> str:
        """Format social media details for briefing."""
        if social.get('status') != 'success':
            return "*Social media integration not configured*"
        
        summary = social.get('summary', {})
        
        fb_posts = summary.get('facebook', {}).get('recent_posts_count', 0)
        ig_posts = summary.get('instagram', {}).get('recent_posts_count', 0)
        
        return f"""
- **Facebook Posts:** {fb_posts} recent posts
- **Instagram Posts:** {ig_posts} recent posts
- **Platforms Active:** {"Facebook" if fb_posts else ""}{" & " if fb_posts and ig_posts else ""}{"Instagram" if ig_posts else ""}
"""
    
    def _format_bottlenecks(self, bottlenecks: List[Dict]) -> str:
        """Format bottlenecks for briefing."""
        if not bottlenecks:
            return "*No significant bottlenecks identified*"
        
        output = []
        for bottleneck in bottlenecks:
            output.append(f"- **{bottleneck.get('title', bottleneck.get('category'))}:** {bottleneck.get('description', '')}")
            output.append(f"  - Suggestion: {bottleneck.get('suggestion', '')}")
        
        return "\n".join(output)
    
    def _format_suggestions(self, suggestions: List[Dict]) -> str:
        """Format suggestions for briefing."""
        if not suggestions:
            return "*No additional suggestions at this time*"
        
        output = []
        for suggestion in suggestions:
            priority_emoji = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(suggestion.get('priority'), "⚪")
            output.append(f"- {priority_emoji} **{suggestion.get('title', suggestion.get('category'))}:** {suggestion.get('description', '')}")
            output.append(f"  - Action: {suggestion.get('action', '')}")
        
        return "\n".join(output)
    
    def _get_upcoming_deadlines(self) -> str:
        """Get upcoming deadlines from business goals."""
        goals_file = self.vault_path / 'Business_Goals.md'
        
        if not goals_file.exists():
            return "*No business goals file found*"
        
        content = goals_file.read_text(encoding='utf-8')
        
        # Look for dates in content
        import re
        dates = re.findall(r'(\d{4}-\d{2}-\d{2}|\w+ \d+, \d{4})', content)
        
        if dates:
            return "\n".join([f"- {date}" for date in dates[:5]])
        else:
            return "*No specific deadlines found in Business_Goals.md*"
    
    def _get_goals_progress(self) -> str:
        """Get progress on business goals."""
        goals_file = self.vault_path / 'Business_Goals.md'
        
        if not goals_file.exists():
            return "*No business goals file found*"
        
        content = goals_file.read_text(encoding='utf-8')
        
        # Extract objectives section
        import re
        match = re.search(r'##.*?Objectives(.*?)(?=##|$)', content, re.DOTALL)
        
        if match:
            objectives = match.group(1).strip()[:500]
            return f"```\n{objectives}\n```"
        else:
            return "*Review Business_Goals.md for current objectives*"


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description='CEO Briefing Generator')
    parser.add_argument('vault_path', help='Path to Obsidian vault')
    parser.add_argument('--odoo-host', help='Odoo server host')
    parser.add_argument('--odoo-port', type=int, default=8069, help='Odoo server port')
    parser.add_argument('--odoo-db', default='odoo', help='Odoo database')
    parser.add_argument('--odoo-user', default='admin', help='Odoo username')
    parser.add_argument('--odoo-password', help='Odoo password')
    parser.add_argument('--meta-token', help='Meta Page Access Token')
    parser.add_argument('--instagram-id', help='Instagram Business Account ID')
    
    args = parser.parse_args()
    
    vault_path = Path(args.vault_path)
    
    if not vault_path.exists():
        print(f'Error: Vault path does not exist: {vault_path}')
        sys.exit(1)
    
    # Initialize clients
    odoo_client = None
    meta_client = None
    
    if args.odoo_host:
        try:
            sys.path.insert(0, str(vault_path))
            from mcp_servers.odoo_mcp import OdooClient
            odoo_client = OdooClient(
                host=args.odoo_host,
                port=args.odoo_port,
                db=args.odoo_db,
                username=args.odoo_user,
                password=args.odoo_password
            )
            odoo_client.authenticate()
            logger.info('Connected to Odoo')
        except Exception as e:
            logger.warning(f'Could not connect to Odoo: {e}')
    
    if args.meta_token:
        try:
            sys.path.insert(0, str(vault_path))
            from mcp_servers.facebook_mcp import MetaClient
            meta_client = MetaClient(
                page_access_token=args.meta_token,
                instagram_account_id=args.instagram_id
            )
            logger.info('Connected to Meta APIs')
        except Exception as e:
            logger.warning(f'Could not connect to Meta APIs: {e}')
    
    # Generate briefing
    generator = CEOBriefingGenerator(
        vault_path=str(vault_path),
        odoo_client=odoo_client,
        meta_client=meta_client
    )
    
    briefing_path = generator.generate_briefing()
    print(f'\n✅ CEO Briefing generated: {briefing_path}')


if __name__ == '__main__':
    main()
