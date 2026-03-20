"""
Ralph Wiggum Persistence Loop - Gold Tier

This module implements the Ralph Wiggum pattern for keeping Claude Code
working autonomously until a task is complete.

The pattern works by:
1. Creating a state file with the task prompt
2. Running Claude Code with a stop hook
3. Checking if task is complete (file moved to /Done)
4. If not complete, re-injecting the prompt
5. Repeating until complete or max iterations

Reference:
https://github.com/anthropics/claude-code/tree/main/.claude/plugins/ralph-wiggum

Usage:
    python ralph_loop.py /path/to/vault "Process all files in Needs_Action"
"""

import sys
import subprocess
import json
import logging
import time
from pathlib import Path
from datetime import datetime
from typing import Optional, Callable

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RalphLoop:
    """Ralph Wiggum persistence loop for autonomous task completion."""
    
    def __init__(
        self,
        vault_path: str,
        prompt: str,
        completion_promise: str = "TASK_COMPLETE",
        max_iterations: int = 10,
        completion_checker: Optional[Callable] = None
    ):
        """
        Initialize Ralph loop.
        
        Args:
            vault_path: Path to Obsidian vault
            prompt: Initial prompt for Claude
            completion_promise: String Claude should output when done
            max_iterations: Maximum loop iterations
            completion_checker: Optional custom completion checker function
        """
        self.vault_path = Path(vault_path)
        self.prompt = prompt
        self.completion_promise = completion_promise
        self.max_iterations = max_iterations
        self.completion_checker = completion_checker
        
        # State files
        self.state_dir = self.vault_path / '.ralph_state'
        self.state_dir.mkdir(parents=True, exist_ok=True)
        
        self.state_file = self.state_dir / 'current_task.json'
        self.output_file = self.state_dir / 'claude_output.md'
        
    def save_state(self, iteration: int, status: str = 'in_progress'):
        """Save current state to file."""
        state = {
            'prompt': self.prompt,
            'iteration': iteration,
            'max_iterations': self.max_iterations,
            'status': status,
            'started': datetime.now().isoformat(),
            'last_updated': datetime.now().isoformat()
        }
        
        self.state_file.write_text(
            json.dumps(state, indent=2),
            encoding='utf-8'
        )
    
    def load_state(self) -> Optional[dict]:
        """Load state from file."""
        if not self.state_file.exists():
            return None
        
        try:
            content = self.state_file.read_text(encoding='utf-8')
            return json.loads(content)
        except:
            return None
    
    def is_task_complete(self) -> bool:
        """Check if task is complete."""
        # Use custom checker if provided
        if self.completion_checker:
            return self.completion_checker(self.vault_path, self.prompt)
        
        # Default: check if Needs_Action is empty or state file says done
        needs_action = self.vault_path / 'Needs_Action'
        
        if needs_action.exists():
            md_files = list(needs_action.glob('*.md'))
            if len(md_files) == 0:
                return True
        
        # Check state file
        state = self.load_state()
        if state and state.get('status') == 'completed':
            return True
        
        return False
    
    def run_claude_iteration(
        self,
        iteration: int,
        previous_output: str = None
    ) -> str:
        """
        Run a single Claude Code iteration.
        
        Args:
            iteration: Current iteration number
            previous_output: Output from previous iteration
            
        Returns:
            Claude's output
        """
        # Build the prompt
        if previous_output:
            full_prompt = f"""
{self.prompt}

---
PREVIOUS ATTEMPT OUTPUT:
{previous_output}

---
Continue working on the task. Review what was done and what still needs to be done.
Remember to move completed items to /Done when finished.
"""
        else:
            full_prompt = f"""
{self.prompt}

Remember:
1. Read files in /Needs_Action
2. Process each item according to Company_Handbook.md rules
3. Create approval requests for sensitive actions
4. Move completed items to /Done
5. Update Dashboard.md
6. Output "{self.completion_promise}" when all items are processed
"""
        
        # Save prompt to file for Claude to read
        prompt_file = self.state_dir / f'prompt_{iteration}.md'
        prompt_file.write_text(full_prompt, encoding='utf-8')
        
        # Run Claude Code
        logger.info(f'Running Claude iteration {iteration}...')
        
        try:
            # Change to vault directory
            import os
            original_dir = os.getcwd()
            os.chdir(self.vault_path)
            
            # Run Claude with the prompt
            # Note: This assumes claude command is available
            result = subprocess.run(
                ['claude', '--prompt', full_prompt],
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout per iteration
            )
            
            output = result.stdout
            error = result.stderr
            
            # Save output
            self.output_file.write_text(
                f"# Iteration {iteration}\n\n{output}\n\n## Errors\n{error}",
                encoding='utf-8'
            )
            
            os.chdir(original_dir)
            
            return output
            
        except subprocess.TimeoutExpired:
            logger.error(f'Iteration {iteration} timed out')
            return "ERROR: Timeout expired"
        except FileNotFoundError:
            logger.error('Claude Code not found. Please install: npm install -g @anthropic/claude-code')
            return "ERROR: Claude Code not installed"
        except Exception as e:
            logger.error(f'Iteration {iteration} error: {e}')
            return f"ERROR: {str(e)}"
    
    def run(self) -> dict:
        """
        Run the Ralph loop until completion or max iterations.
        
        Returns:
            Final state dictionary
        """
        logger.info(f'Starting Ralph Wiggum loop')
        logger.info(f'  Vault: {self.vault_path}')
        logger.info(f'  Prompt: {self.prompt[:100]}...')
        logger.info(f'  Max iterations: {self.max_iterations}')
        
        iteration = 0
        previous_output = None
        
        while iteration < self.max_iterations:
            iteration += 1
            
            # Save state
            self.save_state(iteration, 'in_progress')
            
            # Run Claude
            output = self.run_claude_iteration(iteration, previous_output)
            
            # Check for completion promise in output
            if self.completion_promise in output:
                logger.info(f'Completion promise found in output!')
                self.save_state(iteration, 'completed')
                break
            
            # Check if task is complete
            if self.is_task_complete():
                logger.info(f'Task is complete!')
                self.save_state(iteration, 'completed')
                break
            
            # Check for errors
            if output.startswith('ERROR:'):
                logger.error(f'Error in iteration {iteration}: {output}')
                # Continue anyway, might be transient
            
            previous_output = output
            
            # Small delay between iterations
            time.sleep(2)
        
        # Final state
        final_state = self.load_state()
        
        if iteration >= self.max_iterations:
            logger.warning(f'Max iterations ({self.max_iterations}) reached')
            final_state['status'] = 'max_iterations_reached'
            self.save_state(iteration, 'max_iterations_reached')
        
        logger.info(f'Ralph loop finished after {iteration} iteration(s)')
        
        return final_state


def file_based_completion_checker(vault_path: Path, prompt: str) -> bool:
    """
    Check completion based on file movement.
    
    Task is complete when:
    - All .md files moved from /Needs_Action to /Done
    - OR state file indicates completion
    """
    needs_action = vault_path / 'Needs_Action'
    done = vault_path / 'Done'
    
    if not needs_action.exists():
        return True
    
    pending = list(needs_action.glob('*.md'))
    return len(pending) == 0


def main():
    """Main entry point for Ralph loop."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Ralph Wiggum Persistence Loop')
    parser.add_argument('vault_path', help='Path to Obsidian vault')
    parser.add_argument('prompt', help='Task prompt for Claude')
    parser.add_argument(
        '--completion-promise',
        default='TASK_COMPLETE',
        help='String Claude should output when done'
    )
    parser.add_argument(
        '--max-iterations',
        type=int,
        default=10,
        help='Maximum loop iterations'
    )
    parser.add_argument(
        '--file-based',
        action='store_true',
        help='Use file-based completion checking'
    )
    
    args = parser.parse_args()
    
    vault_path = Path(args.vault_path)
    
    if not vault_path.exists():
        print(f'Error: Vault path does not exist: {vault_path}')
        sys.exit(1)
    
    # Choose completion checker
    checker = file_based_completion_checker if args.file_based else None
    
    # Create and run loop
    loop = RalphLoop(
        vault_path=str(vault_path),
        prompt=args.prompt,
        completion_promise=args.completion_promise,
        max_iterations=args.max_iterations,
        completion_checker=checker
    )
    
    result = loop.run()
    
    print(f'\n{"="*50}')
    print(f'Ralph Loop Complete')
    print(f'{"="*50}')
    print(f'Iterations: {result.get("iteration", 0)}')
    print(f'Status: {result.get("status", "unknown")}')
    print(f'Started: {result.get("started", "unknown")}')
    print(f'{"="*50}')


if __name__ == '__main__':
    main()
