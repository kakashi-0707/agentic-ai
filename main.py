"""
MSIL Agentic AI Workbench - API Server Mode
============================================
Multi-Agent Orchestration Platform for Microservices Development

Author: MSIL Digital Transformation Team
Date: February 2026
Version: 2.0

This server provides REST APIs to generate microservices using 8 AI agents.
Access the examples folder to generate microservices easily.
"""

import sys
import os
from pathlib import Path

# Prevent multiprocessing issues during reload
if __name__ == "__main__":
    import multiprocessing
    multiprocessing.set_start_method('spawn', force=True)

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import box

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from config.settings import settings
from utils.logger import setup_logger

console = Console()
logger = setup_logger(__name__)


def display_banner():
    """Display the workbench banner"""
    banner = """
    ╔═══════════════════════════════════════════════════════════════╗
    ║                                                               ║
    ║        MSIL AGENTIC AI WORKBENCH v2.0                        ║
    ║        Multi-Agent Orchestration Platform                     ║
    ║                                                               ║
    ║        🤖 8 Specialized AI Agents                             ║
    ║        � API Server Mode                                     ║
    ║        🔒 Security by Design                                  ║
    ║        📊 Complete Traceability                               ║
    ║                                                               ║
    ╚═══════════════════════════════════════════════════════════════╝
    """
    console.print(banner, style="bold cyan")


def display_agent_status():
    """Display status of all agents"""
    table = Table(
        title="🤖 Active AI Agents", 
        show_header=True, 
        header_style="bold magenta",
        box=box.ROUNDED,
        border_style="cyan"
    )
    table.add_column("Agent", style="cyan", width=25)
    table.add_column("Status", width=12, justify="center")
    table.add_column("Capability", width=45)

    agents = [
        ("Requirements Agent", "✅ Active", "Parse requirements → User stories → API specs"),
        ("Design Agent", "✅ Active", "Architecture design → OpenAPI specs → Data models"),
        ("Code Generation Agent", "✅ Active", "FastAPI scaffolding → Production-ready code"),
        ("Testing Agent", "✅ Active", "Unit tests → Integration tests → API tests"),
        ("Security Agent", "✅ Active", "OWASP scans → Vulnerability checks → SOC compliance"),
        ("DevOps Agent", "✅ Active", "CI/CD pipelines → K8s → Docker automation"),
        ("Observability Agent", "✅ Active", "Logging → Prometheus metrics → Grafana dashboards"),
        ("Documentation Agent", "✅ Active", "API docs → Architecture guides → README"),
    ]

    for agent, status, capability in agents:
        table.add_row(agent, status, capability)

    console.print("\n")
    console.print(table)
    console.print("\n")


def display_configuration():
    """Display current configuration"""
    config_info = [
        ("Environment", settings.WORKBENCH_ENV, "cyan"),
        ("LLM Provider", settings.PRIMARY_LLM_PROVIDER, "green"),
        ("Model", settings.LLM_MODEL, "yellow"),
        ("API Host", f"{settings.WORKBENCH_HOST}:{settings.WORKBENCH_PORT}", "magenta"),
        ("Output Path", settings.OUTPUT_BASE_PATH, "blue"),
    ]
    
    config_table = Table(
        title="⚙️  Configuration",
        show_header=False,
        box=box.ROUNDED,
        border_style="green",
        padding=(0, 2)
    )
    config_table.add_column("Setting", style="bold", width=20)
    config_table.add_column("Value", width=40)
    
    for setting, value, color in config_info:
        config_table.add_row(setting, f"[{color}]{value}[/{color}]")
    
    console.print(config_table)
    console.print("\n")


def display_examples():
    """Display available example scripts"""
    examples_table = Table(
        title="📦 Available Example Scripts",
        show_header=True,
        header_style="bold yellow",
        box=box.ROUNDED,
        border_style="yellow"
    )
    examples_table.add_column("Example", style="cyan", width=30)
    examples_table.add_column("Command", style="green", width=50)
    examples_table.add_column("Port", style="magenta", width=8, justify="center")
    
    examples = [
        ("Car Configurator APIs", "python examples\\generate_configurator_apis.py", "8000"),
        ("MSDS Training APIs", "python examples\\generate_msds_apis.py", "8003"),
        ("Inventory Management APIs", "python examples\\generate_inventory_apis.py", "8004"),
        ("Customer Feedback APIs", "python examples\\generate_feedback_apis.py", "8006"),
    ]
    
    for name, command, port in examples:
        examples_table.add_row(name, command, port)
    
    console.print(examples_table)
    console.print("\n")


def display_quick_start():
    """Display quick start guide"""
    quick_start = """
[bold cyan]🚀 Quick Start Guide:[/bold cyan]

[bold yellow]1. Choose an example above and run it:[/bold yellow]
   [green]python examples\\generate_feedback_apis.py[/green]

[bold yellow]2. Wait for generation (60-90 seconds)[/bold yellow]
   8 AI agents will create complete microservice

[bold yellow]3. Navigate to output folder:[/bold yellow]
   [green]cd "output\\[Microservice Name]"[/green]

[bold yellow]4. Install dependencies:[/bold yellow]
   [green]pip install -r requirements.txt[/green]

[bold yellow]5. Run the microservice:[/bold yellow]
   [green]python -m uvicorn src.main:app --reload --port [PORT][/green]

[bold yellow]6. Access Swagger UI:[/bold yellow]
   [blue]http://127.0.0.1:[PORT]/docs[/blue]

[bold cyan]📝 Create Your Own:[/bold cyan]
   Copy any example script and modify the requirements dict!
   
[bold cyan]📖 Documentation:[/bold cyan]
   See [green]examples/README.md[/green] for detailed guide
    """
    
    panel = Panel(
        quick_start,
        title="💡 How to Use",
        border_style="cyan",
        padding=(1, 2)
    )
    console.print(panel)
    console.print("\n")


def main():
    """Main entry point - API Server Mode"""
    try:
        # Display welcome information
        display_banner()
        display_configuration()
        display_agent_status()
        display_examples()
        display_quick_start()
        
        # Server startup message
        console.print("[bold green]" + "=" * 70 + "[/bold green]")
        console.print(f"[bold cyan]  � Starting API Server...[/bold cyan]")
        console.print(f"[bold yellow]     Access at: http://{settings.WORKBENCH_HOST}:{settings.WORKBENCH_PORT}[/bold yellow]")
        console.print(f"[bold yellow]     API Docs:  http://{settings.WORKBENCH_HOST}:{settings.WORKBENCH_PORT}/docs[/bold yellow]")
        console.print("[bold green]" + "=" * 70 + "[/bold green]\n")
        
        # Start API server
        import uvicorn
        
        # Configure uvicorn
        # IMPORTANT: Disable auto-reload to prevent multiprocessing errors during code generation
        # The generated files in output/ folder would trigger reloads and cancel running workflows
        uvicorn.run(
            "orchestrator.api:app",
            host=settings.WORKBENCH_HOST,
            port=settings.WORKBENCH_PORT,
            reload=False,  # Disabled to prevent workflow cancellation
            log_level="info"
        )
            
    except KeyboardInterrupt:
        console.print("\n\n[bold yellow]🛑 Server stopped by user[/bold yellow]")
    except Exception as e:
        console.print(f"\n[bold red]❌ Fatal error: {str(e)}[/bold red]")
        logger.exception("Fatal error in main")
        sys.exit(1)


if __name__ == "__main__":
    main()
