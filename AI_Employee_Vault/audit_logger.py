"""
Audit Logger - Gold Tier

Comprehensive audit logging for all AI Employee actions.
Logs are stored in /Logs/ directory with daily rotation.

Features:
- All actions logged with timestamp, actor, target, parameters
- Approval status tracking
- Result and error logging
- Searchable JSON format
- 90-day retention policy

Usage:
    from audit_logger import AuditLogger
    
    logger = AuditLogger('/path/to/vault')
    logger.log_action('email_send', 'claude_code', 'client@example.com', {...})
"""

import json
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
import re

logger = logging.getLogger(__name__)


class AuditLogger:
    """Comprehensive audit logger for AI Employee."""
    
    def __init__(self, vault_path: str, retention_days: int = 90):
        """
        Initialize audit logger.
        
        Args:
            vault_path: Path to Obsidian vault
            retention_days: Days to retain logs (default: 90)
        """
        self.vault_path = Path(vault_path)
        self.logs_dir = self.vault_path / 'Logs'
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        
        self.retention_days = retention_days
        self.current_log_file = self._get_today_log_file()
        
    def _get_today_log_file(self) -> Path:
        """Get log file for today."""
        today = datetime.now().strftime('%Y-%m-%d')
        return self.logs_dir / f'audit_{today}.json'
    
    def _ensure_log_file(self) -> Dict:
        """Ensure log file exists and return current entries."""
        if not self.current_log_file.exists():
            return {'entries': []}
        
        try:
            content = self.current_log_file.read_text(encoding='utf-8')
            return json.loads(content)
        except:
            return {'entries': []}
    
    def log_action(
        self,
        action_type: str,
        actor: str,
        target: str,
        parameters: Dict[str, Any] = None,
        approval_status: str = 'auto',
        approved_by: str = None,
        result: str = 'success',
        error: str = None,
        metadata: Dict[str, Any] = None
    ) -> Path:
        """
        Log an action.
        
        Args:
            action_type: Type of action (email_send, payment, post, etc.)
            actor: Who performed the action (claude_code, orchestrator, watcher)
            target: Target of the action (email address, amount, etc.)
            parameters: Action parameters
            approval_status: 'auto', 'pending', 'approved', 'rejected'
            approved_by: Who approved (human, system)
            result: 'success', 'failed', 'pending'
            error: Error message if failed
            metadata: Additional metadata
            
        Returns:
            Path to log file
        """
        entry = {
            'timestamp': datetime.now().isoformat(),
            'action_type': action_type,
            'actor': actor,
            'target': target,
            'parameters': parameters or {},
            'approval_status': approval_status,
            'approved_by': approved_by,
            'result': result,
            'error': error,
            'metadata': metadata or {}
        }
        
        # Load existing log
        log_data = self._ensure_log_file()
        
        # Append entry
        log_data['entries'].append(entry)
        
        # Write back
        self.current_log_file.write_text(
            json.dumps(log_data, indent=2, default=str),
            encoding='utf-8'
        )
        
        logger.info(f"Audit log: {action_type} by {actor} -> {result}")
        
        return self.current_log_file
    
    def get_actions(
        self,
        date: str = None,
        action_type: str = None,
        actor: str = None,
        result: str = None,
        limit: int = 100
    ) -> List[Dict]:
        """
        Query audit logs.
        
        Args:
            date: Date filter (YYYY-MM-DD)
            action_type: Action type filter
            actor: Actor filter
            result: Result filter
            limit: Maximum results
            
        Returns:
            List of log entries
        """
        if date:
            log_file = self.logs_dir / f'audit_{date}.json'
        else:
            log_file = self.current_log_file
        
        if not log_file.exists():
            return []
        
        try:
            content = log_file.read_text(encoding='utf-8')
            log_data = json.loads(content)
            entries = log_data.get('entries', [])
            
            # Apply filters
            filtered = []
            for entry in entries:
                if action_type and entry.get('action_type') != action_type:
                    continue
                if actor and entry.get('actor') != actor:
                    continue
                if result and entry.get('result') != result:
                    continue
                filtered.append(entry)
                
                if len(filtered) >= limit:
                    break
            
            return filtered
            
        except Exception as e:
            logger.error(f'Error reading log: {e}')
            return []
    
    def get_daily_summary(self, date: str = None) -> Dict[str, Any]:
        """
        Get daily summary of actions.
        
        Args:
            date: Date (YYYY-MM-DD), defaults to today
            
        Returns:
            Summary statistics
        """
        if not date:
            date = datetime.now().strftime('%Y-%m-%d')
        
        entries = self.get_actions(date=date, limit=10000)
        
        summary = {
            'date': date,
            'total_actions': len(entries),
            'by_type': {},
            'by_actor': {},
            'by_result': {'success': 0, 'failed': 0, 'pending': 0},
            'approvals': {'auto': 0, 'pending': 0, 'approved': 0, 'rejected': 0}
        }
        
        for entry in entries:
            # Count by type
            action_type = entry.get('action_type', 'unknown')
            summary['by_type'][action_type] = summary['by_type'].get(action_type, 0) + 1
            
            # Count by actor
            actor = entry.get('actor', 'unknown')
            summary['by_actor'][actor] = summary['by_actor'].get(actor, 0) + 1
            
            # Count by result
            result = entry.get('result', 'unknown')
            if result in summary['by_result']:
                summary['by_result'][result] += 1
            
            # Count approvals
            approval = entry.get('approval_status', 'unknown')
            if approval in summary['approvals']:
                summary['approvals'][approval] += 1
        
        return summary
    
    def cleanup_old_logs(self):
        """Remove logs older than retention period."""
        cutoff = datetime.now() - timedelta(days=self.retention_days)
        
        try:
            for log_file in self.logs_dir.glob('audit_*.json'):
                # Extract date from filename
                match = re.search(r'audit_(\d{4}-\d{2}-\d{2})\.json', log_file.name)
                if match:
                    file_date = datetime.strptime(match.group(1), '%Y-%m-%d')
                    if file_date < cutoff:
                        log_file.unlink()
                        logger.info(f'Deleted old log: {log_file.name}')
        except Exception as e:
            logger.error(f'Error cleaning up logs: {e}')
    
    def export_logs(
        self,
        start_date: str,
        end_date: str,
        output_path: str
    ) -> Path:
        """
        Export logs for a date range.
        
        Args:
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            output_path: Output file path
            
        Returns:
            Path to exported file
        """
        all_entries = []
        
        current = datetime.strptime(start_date, '%Y-%m-%d')
        end = datetime.strptime(end_date, '%Y-%m-%d')
        
        while current <= end:
            date_str = current.strftime('%Y-%m-%d')
            entries = self.get_actions(date=date_str, limit=10000)
            all_entries.extend(entries)
            current += timedelta(days=1)
        
        output = Path(output_path)
        output.write_text(
            json.dumps(all_entries, indent=2, default=str),
            encoding='utf-8'
        )
        
        logger.info(f'Exported {len(all_entries)} entries to {output_path}')
        
        return output


def main():
    """Test the audit logger."""
    import sys
    
    if len(sys.argv) < 2:
        print('Usage: python audit_logger.py /path/to/vault')
        sys.exit(1)
    
    vault_path = sys.argv[1]
    audit = AuditLogger(vault_path)
    
    # Show today's summary
    summary = audit.get_daily_summary()
    print(f"\nAudit Log Summary for {summary['date']}")
    print(f"Total Actions: {summary['total_actions']}")
    print(f"By Type: {summary['by_type']}")
    print(f"By Result: {summary['by_result']}")


if __name__ == '__main__':
    main()
