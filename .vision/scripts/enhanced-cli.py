#!/usr/bin/env python3
"""Enhanced Interactive CLI for Vision OS"""
import sys
import time
from pathlib import Path

class Colors:
    """ANSI color codes for Windows/Unix"""
    RESET = '\033[0m'
    BOLD = '\033[1m'
    
    # Standard colors
    BLACK = '\033[30m'
    RED = '\033[31m'
    GREEN = '\033[32m'
    YELLOW = '\033[33m'
    BLUE = '\033[34m'
    MAGENTA = '\033[35m'
    CYAN = '\033[36m'
    WHITE = '\033[37m'
    
    # Bright colors
    BRIGHT_RED = '\033[91m'
    BRIGHT_GREEN = '\033[92m'
    BRIGHT_YELLOW = '\033[93m'
    BRIGHT_BLUE = '\033[94m'
    BRIGHT_MAGENTA = '\033[95m'
    BRIGHT_CYAN = '\033[96m'

class CLI:
    """Enhanced CLI with colors and formatting"""
    
    @staticmethod
    def enable_colors():
        """Enable ANSI colors on Windows"""
        if sys.platform == 'win32':
            import os
            os.system('color')
    
    @staticmethod
    def success(message):
        """Print success message"""
        print(f"{Colors.BRIGHT_GREEN}[OK]{Colors.RESET} {message}")
    
    @staticmethod
    def error(message):
        """Print error message"""
        print(f"{Colors.BRIGHT_RED}[ERROR]{Colors.RESET} {message}")
    
    @staticmethod
    def warning(message):
        """Print warning message"""
        print(f"{Colors.BRIGHT_YELLOW}[WARN]{Colors.RESET} {message}")
    
    @staticmethod
    def info(message):
        """Print info message"""
        print(f"{Colors.BRIGHT_CYAN}[INFO]{Colors.RESET} {message}")
    
    @staticmethod
    def header(message):
        """Print header"""
        print(f"\n{Colors.BOLD}{Colors.BRIGHT_BLUE}{message}{Colors.RESET}")
        print(f"{Colors.BLUE}{'='*60}{Colors.RESET}")
    
    @staticmethod
    def subheader(message):
        """Print subheader"""
        print(f"\n{Colors.BOLD}{message}{Colors.RESET}")
    
    @staticmethod
    def progress_bar(current, total, prefix='', suffix='', length=40):
        """Display progress bar"""
        percent = 100 * (current / float(total))
        filled = int(length * current // total)
        bar = '#' * filled + '-' * (length - filled)
        
        print(f'\r{prefix} |{Colors.BRIGHT_GREEN}{bar}{Colors.RESET}| {percent:.1f}% {suffix}', end='')
        
        if current == total:
            print()
    
    @staticmethod
    def spinner(message, duration=0.5):
        """Display spinner animation"""
        frames = ['|', '/', '-', '\\']
        end_time = time.time() + duration
        
        i = 0
        while time.time() < end_time:
            print(f'\r{Colors.BRIGHT_CYAN}[{frames[i % len(frames)]}]{Colors.RESET} {message}', end='')
            time.sleep(0.1)
            i += 1
        
        print(f'\r{Colors.BRIGHT_GREEN}[OK]{Colors.RESET} {message}')
    
    @staticmethod
    def menu(title, options):
        """Display interactive menu"""
        CLI.header(title)
        
        for i, option in enumerate(options, 1):
            print(f"  {Colors.BRIGHT_CYAN}{i}.{Colors.RESET} {option}")
        
        print()
        choice = input(f"{Colors.BRIGHT_YELLOW}Select option (1-{len(options)}):{Colors.RESET} ")
        
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(options):
                return idx
        except ValueError:
            pass
        
        return None
    
    @staticmethod
    def confirm(message, default=True):
        """Ask for confirmation"""
        suffix = "[Y/n]" if default else "[y/N]"
        response = input(f"{Colors.BRIGHT_YELLOW}[?]{Colors.RESET} {message} {suffix}: ").lower()
        
        if not response:
            return default
        
        return response in ['y', 'yes']
    
    @staticmethod
    def table(headers, rows):
        """Display formatted table"""
        # Calculate column widths
        widths = [len(h) for h in headers]
        for row in rows:
            for i, cell in enumerate(row):
                widths[i] = max(widths[i], len(str(cell)))
        
        # Print header
        header_line = " | ".join(f"{h:<{widths[i]}}" for i, h in enumerate(headers))
        print(f"\n{Colors.BOLD}{header_line}{Colors.RESET}")
        print(f"{Colors.BLUE}{'-' * len(header_line)}{Colors.RESET}")
        
        # Print rows
        for row in rows:
            row_line = " | ".join(f"{str(cell):<{widths[i]}}" for i, cell in enumerate(row))
            print(row_line)
        
        print()

def demo_cli():
    """Demonstrate CLI features"""
    CLI.enable_colors()
    
    # Header
    CLI.header("Vision OS - Enhanced CLI Demo")
    
    # Messages
    CLI.success("System initialized successfully")
    CLI.info("Loading configuration...")
    CLI.warning("Using default settings")
    CLI.error("Example error message")
    
    # Progress bar
    CLI.subheader("Progress Bar Demo")
    for i in range(101):
        CLI.progress_bar(i, 100, prefix='Processing:', suffix='Complete')
        time.sleep(0.02)
    
    # Spinner
    CLI.subheader("Spinner Demo")
    CLI.spinner("Loading data", 1.0)
    CLI.spinner("Processing", 1.0)
    CLI.spinner("Complete", 0.5)
    
    # Table
    CLI.subheader("Performance Metrics")
    CLI.table(
        ['Metric', 'Value', 'Status'],
        [
            ['Feature Time', '0.282s', '[OK]'],
            ['Success Rate', '100%', '[OK]'],
            ['Health Score', '100/100', '[OK]']
        ]
    )
    
    # Menu (demo only - auto select)
    CLI.subheader("Menu Demo")
    print("  1. Run Benchmark")
    print("  2. View Dashboard")
    print("  3. Check Alerts")
    print("  4. Exit")
    CLI.info("Auto-selected: Option 1")
    
    # Confirmation (demo only - auto confirm)
    CLI.subheader("Confirmation Demo")
    CLI.info("Auto-confirmed: Yes")
    
    CLI.header("Demo Complete")

if __name__ == '__main__':
    demo_cli()
