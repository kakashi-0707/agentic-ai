"""
Example: Generate Customer Feedback APIs
=========================================
Simple example for customer feedback collection system.
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from orchestrator.workflow_engine import WorkflowEngine
from rich.console import Console

console = Console()


async def generate_feedback_demo():
    """Generate Customer Feedback APIs microservice"""
    
    console.print("\n[bold cyan]╔══════════════════════════════════════════════════╗[/bold cyan]")
    console.print("[bold cyan]║  Customer Feedback APIs Generation              ║[/bold cyan]")
    console.print("[bold cyan]╚══════════════════════════════════════════════════╝[/bold cyan]\n")
    
    requirements = {
        "name": "Customer Feedback APIs",
        "description": """
        REST APIs for customer feedback and rating system.
        
        Core Features:
        1. Feedback Submission - Collect customer feedback
        2. Rating System - 1-5 star ratings
        3. Category Management - Service, Product, Experience
        4. Analytics Dashboard - Sentiment analysis
        5. Admin Moderation - Review and respond
        
        Key Endpoints:
        - POST /api/v1/feedback - Submit new feedback
        - GET /api/v1/feedback - List all feedback
        - GET /api/v1/feedback/{id} - Get feedback details
        - GET /api/v1/feedback/ratings - Get ratings summary
        - GET /api/v1/feedback/analytics - Analytics data
        - PUT /api/v1/feedback/{id}/respond - Admin: Respond to feedback
        - GET /api/v1/categories - List feedback categories
        
        Security: JWT authentication, role-based access
        Database: PostgreSQL with 3 main tables
        """,
        "category": "Customer",
        "type": "new_microservice"
    }
    
    console.print("[bold yellow]📋 Generating Customer Feedback APIs...[/bold yellow]\n")
    
    engine = WorkflowEngine()
    result = await engine.execute_workflow(requirements)
    
    console.print("\n[bold green]✅ Customer Feedback APIs generated![/bold green]")
    
    # Handle both dict and object structure safely
    try:
        if isinstance(result, dict):
            gen_code = result.get('generated_code', {})
            if isinstance(gen_code, dict):
                output_path = gen_code.get('data', {}).get('output_path', './output/Customer Feedback APIs')
            else:
                output_path = './output/Customer Feedback APIs'
        else:
            gen_code = getattr(result, 'generated_code', None)
            if gen_code and isinstance(gen_code, dict):
                output_path = gen_code.get('data', {}).get('output_path', './output/Customer Feedback APIs')
            else:
                output_path = './output/Customer Feedback APIs'
        
        console.print(f"\n[bold cyan]📁 Location:[/bold cyan] {output_path}")
        console.print("\n[bold yellow]🚀 Run with:[/bold yellow]")
        console.print(f'   cd "{output_path}"')
        console.print("   python -m uvicorn src.main:app --reload --port 8006")
    except (AttributeError, TypeError, KeyError) as e:
        console.print(f"\n[yellow]Note: Output location at ./output/Customer Feedback APIs[/yellow]")
    
    return result


if __name__ == "__main__":
    asyncio.run(generate_feedback_demo())
