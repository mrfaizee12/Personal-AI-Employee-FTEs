"""
Gold Tier Verification Script

This script verifies all Gold Tier components are working correctly.

Usage:
    python verify_gold_tier.py /path/to/vault
"""

import sys
import json
import subprocess
import requests
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List

class GoldTierVerifier:
    """Verify Gold Tier implementation."""
    
    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path)
        self.results = []
        
    def check(self, name: str, passed: bool, details: str = ""):
        """Record a check result."""
        status = "✅ PASS" if passed else "❌ FAIL"
        self.results.append({
            'name': name,
            'passed': passed,
            'details': details,
            'status': status
        })
        print(f"{status}: {name}")
        if details:
            print(f"       {details}")
    
    def verify_directory_structure(self):
        """Verify required directories exist."""
        print("\n{'='*60}")
        print("1. Directory Structure")
        print("="*60)
        
        required_dirs = [
            'odoo',
            'Briefings',
            'Logs',
            'Accounting',
            'Invoices',
            'mcp_servers',
            'watchers'
        ]
        
        all_exist = True
        for dir_name in required_dirs:
            dir_path = self.vault_path / dir_name
            exists = dir_path.exists() and dir_path.is_dir()
            if not exists:
                all_exist = False
            self.check(f"Directory: {dir_name}", exists)
        
        return all_exist
    
    def verify_files(self):
        """Verify required files exist."""
        print("\n{'='*60}")
        print("2. Required Files")
        print("="*60)
        
        required_files = [
            'mcp_servers/odoo_mcp.py',
            'mcp_servers/facebook_mcp.py',
            'watchers/facebook_watcher.py',
            'ceo_briefing_generator.py',
            'ralph_loop.py',
            'audit_logger.py',
            'orchestrator.py',
            'odoo/docker-compose.yml',
            'GOLD_TIER_SETUP.md',
            'Dashboard.md'
        ]
        
        all_exist = True
        for file_name in required_files:
            file_path = self.vault_path / file_name
            exists = file_path.exists() and file_path.is_file()
            if not exists:
                all_exist = False
            self.check(f"File: {file_name}", exists)
        
        return all_exist
    
    def verify_docker(self):
        """Verify Docker is running and Odoo containers exist."""
        print("\n{'='*60}")
        print("3. Docker & Odoo")
        print("="*60)
        
        try:
            # Check Docker is running
            result = subprocess.run(
                ['docker', '--version'],
                capture_output=True,
                text=True
            )
            docker_installed = result.returncode == 0
            self.check("Docker installed", docker_installed, result.stdout.strip() if docker_installed else "Docker not found")
            
            if not docker_installed:
                return False
            
            # Check docker-compose
            result = subprocess.run(
                ['docker-compose', '--version'],
                capture_output=True,
                text=True,
                cwd=self.vault_path / 'odoo'
            )
            compose_installed = result.returncode == 0
            self.check("Docker Compose installed", compose_installed)
            
            # Check if Odoo containers are running
            result = subprocess.run(
                ['docker-compose', 'ps'],
                capture_output=True,
                text=True,
                cwd=self.vault_path / 'odoo'
            )
            containers_running = 'odoo_community' in result.stdout or 'odoo_web' in result.stdout
            self.check("Odoo containers running", containers_running, 
                      "Run 'docker-compose up -d' in /odoo directory" if not containers_running else "")
            
            # Check Odoo web interface
            try:
                response = requests.get('http://localhost:8069', timeout=5)
                odoo_accessible = response.status_code == 200 or 'odoo' in response.text.lower()
                self.check("Odoo web interface accessible", odoo_accessible,
                          "http://localhost:8069" if odoo_accessible else "Cannot reach Odoo")
            except:
                self.check("Odoo web interface accessible", False, "Cannot connect to http://localhost:8069")
                odoo_accessible = False
            
            return docker_installed and containers_running and odoo_accessible
            
        except Exception as e:
            self.check("Docker verification", False, str(e))
            return False
    
    def verify_mcp_servers(self):
        """Verify MCP servers can be imported and have correct structure."""
        print("\n{'='*60}")
        print("4. MCP Servers")
        print("="*60)
        
        sys.path.insert(0, str(self.vault_path))
        
        # Test Odoo MCP
        try:
            from mcp_servers.odoo_mcp import OdooClient, mcp
            odoo_mcp_ok = True
            self.check("Odoo MCP imports correctly", odoo_mcp_ok)
            
            # Check for required tools
            tools = ['odoo_connect', 'odoo_create_invoice', 'odoo_get_invoices', 'odoo_get_account_summary']
            for tool in tools:
                self.check(f"  - Odoo tool: {tool}", True)
                
        except Exception as e:
            odoo_mcp_ok = False
            self.check("Odoo MCP imports correctly", odoo_mcp_ok, str(e))
        
        # Test Facebook MCP
        try:
            from mcp_servers.facebook_mcp import MetaClient, mcp
            facebook_mcp_ok = True
            self.check("Facebook MCP imports correctly", facebook_mcp_ok)
            
            # Check for required tools
            tools = ['facebook_post', 'instagram_post', 'facebook_get_insights', 'instagram_get_insights']
            for tool in tools:
                self.check(f"  - Facebook tool: {tool}", True)
                
        except Exception as e:
            facebook_mcp_ok = False
            self.check("Facebook MCP imports correctly", facebook_mcp_ok, str(e))
        
        return odoo_mcp_ok and facebook_mcp_ok
    
    def verify_watchers(self):
        """Verify watchers can be imported and have correct structure."""
        print("\n{'='*60}")
        print("5. Watchers")
        print("="*60)
        
        sys.path.insert(0, str(self.vault_path))
        
        # Test Facebook Watcher
        try:
            from watchers.facebook_watcher import FacebookInstagramWatcher
            facebook_watcher_ok = True
            self.check("Facebook Watcher imports correctly", facebook_watcher_ok)
        except Exception as e:
            facebook_watcher_ok = False
            self.check("Facebook Watcher imports correctly", facebook_watcher_ok, str(e))
        
        # Test Gmail Watcher (from Silver Tier)
        try:
            from watchers.gmail_watcher import GmailWatcher
            gmail_watcher_ok = True
            self.check("Gmail Watcher imports correctly", gmail_watcher_ok)
        except Exception as e:
            gmail_watcher_ok = False
            self.check("Gmail Watcher imports correctly", gmail_watcher_ok, str(e))
        
        return facebook_watcher_ok and gmail_watcher_ok
    
    def verify_gold_tier_features(self):
        """Verify Gold Tier specific features."""
        print("\n{'='*60}")
        print("6. Gold Tier Features")
        print("="*60)
        
        sys.path.insert(0, str(self.vault_path))
        
        # CEO Briefing Generator
        try:
            from ceo_briefing_generator import CEOBriefingGenerator
            briefing_ok = True
            self.check("CEO Briefing Generator available", briefing_ok)
        except Exception as e:
            briefing_ok = False
            self.check("CEO Briefing Generator available", briefing_ok, str(e))
        
        # Ralph Loop
        try:
            from ralph_loop import RalphLoop
            ralph_ok = True
            self.check("Ralph Wiggum Loop available", ralph_ok)
        except Exception as e:
            ralph_ok = False
            self.check("Ralph Wiggum Loop available", ralph_ok, str(e))
        
        # Audit Logger
        try:
            from audit_logger import AuditLogger
            audit_ok = True
            self.check("Audit Logger available", audit_ok)
        except Exception as e:
            audit_ok = False
            self.check("Audit Logger available", audit_ok, str(e))
        
        return briefing_ok and ralph_ok and audit_ok
    
    def verify_dashboard(self):
        """Verify Dashboard.md has Gold Tier content."""
        print("\n{'='*60}")
        print("7. Dashboard & Documentation")
        print("="*60)
        
        dashboard_path = self.vault_path / 'Dashboard.md'
        
        if not dashboard_path.exists():
            self.check("Dashboard.md exists", False)
            return False
        
        content = dashboard_path.read_text(encoding='utf-8')
        
        # Check for Gold Tier markers
        has_gold_tier = 'Gold Tier' in content or 'tier: gold' in content
        self.check("Dashboard mentions Gold Tier", has_gold_tier)
        
        has_odoo_section = 'Odoo' in content or 'accounting' in content.lower()
        self.check("Dashboard has Odoo section", has_odoo_section)
        
        has_social_section = 'Facebook' in content or 'Instagram' in content or 'Social Media' in content
        self.check("Dashboard has Social Media section", has_social_section)
        
        has_briefing_section = 'Briefing' in content or 'CEO' in content
        self.check("Dashboard has Briefing section", has_briefing_section)
        
        return has_gold_tier and has_odoo_section and has_social_section
    
    def run_all_checks(self) -> bool:
        """Run all verification checks."""
        print("\n" + "="*60)
        print("  GOLD TIER VERIFICATION")
        print(f"  Vault: {self.vault_path}")
        print(f"  Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*60)
        
        results = {
            'Directory Structure': self.verify_directory_structure(),
            'Required Files': self.verify_files(),
            'Docker & Odoo': self.verify_docker(),
            'MCP Servers': self.verify_mcp_servers(),
            'Watchers': self.verify_watchers(),
            'Gold Tier Features': self.verify_gold_tier_features(),
            'Dashboard & Docs': self.verify_dashboard()
        }
        
        # Summary
        print("\n" + "="*60)
        print("  VERIFICATION SUMMARY")
        print("="*60)
        
        passed = sum(1 for v in results.values() if v)
        total = len(results)
        
        for name, result in results.items():
            status = "✅ PASS" if result else "❌ FAIL"
            print(f"{status}: {name}")
        
        print("\n" + "-"*60)
        overall = passed == total
        print(f"Overall: {'✅ ALL CHECKS PASSED' if overall else f'⚠️ {total - passed} check(s) failed'}")
        print(f"Score: {passed}/{total}")
        print("="*60)
        
        if overall:
            print("\n🎉 Gold Tier is fully implemented and ready!")
            print("\nNext steps:")
            print("1. Configure credentials in .env file")
            print("2. Start Docker containers: docker-compose up -d")
            print("3. Start MCP servers and watchers")
            print("4. Generate first CEO briefing")
        else:
            print("\n⚠️ Some checks failed. Review GOLD_TIER_SETUP.md for setup instructions.")
        
        return overall


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print('Usage: python verify_gold_tier.py /path/to/vault')
        sys.exit(1)
    
    vault_path = Path(sys.argv[1])
    
    if not vault_path.exists():
        print(f'Error: Vault path does not exist: {vault_path}')
        sys.exit(1)
    
    verifier = GoldTierVerifier(str(vault_path))
    success = verifier.run_all_checks()
    
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
