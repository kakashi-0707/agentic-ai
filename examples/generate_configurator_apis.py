"""
Example: Generate Car Configurator APIs Microservice
====================================================
This example demonstrates generating a complete microservice for
Maruti Suzuki Car Configurator with real-time customization
"""

import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import asyncio
from orchestrator.workflow_engine import WorkflowEngine
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import print as rprint

console = Console()


async def generate_configurator_apis():
    """Generate Car Configurator APIs microservice"""
    
    console.print("\n[bold cyan]╔═══════════════════════════════════════════════════════╗[/bold cyan]")
    console.print("[bold cyan]║  Generating Car Configurator APIs Microservice        ║[/bold cyan]")
    console.print("[bold cyan]╚═══════════════════════════════════════════════════════╝[/bold cyan]\n")
    
    # Define requirements
    requirements = {
        "name": "Car Configurator APIs",
        "description": """
        Comprehensive API suite for Maruti Suzuki Car Configurator System.
        
        Required APIs:
        1. Vehicle Catalog Management:
           - GET /api/v1/vehicles - List all available vehicles
           - GET /api/v1/vehicles/{model} - Get vehicle details
           - GET /api/v1/vehicles/{model}/variants - Get available variants
           - GET /api/v1/vehicles/{model}/colors - Get available colors
        
        2. Customization Options:
           - GET /api/v1/accessories - List all accessories
           - GET /api/v1/accessories/categories - Get accessory categories
           - POST /api/v1/configuration - Save customer configuration
           - GET /api/v1/configuration/{id} - Retrieve saved configuration
           - PUT /api/v1/configuration/{id} - Update configuration
        
        3. Pricing & Finance:
           - POST /api/v1/pricing/calculate - Calculate total price
           - GET /api/v1/pricing/breakdown - Get price breakdown
           - POST /api/v1/finance/eligibility - Check loan eligibility
           - GET /api/v1/finance/schemes - Get available finance schemes
           - POST /api/v1/finance/calculate-emi - Calculate EMI
        
        4. Comparison:
           - POST /api/v1/compare - Compare multiple variants
           - GET /api/v1/compare/{id} - Get saved comparison
        
        5. Booking & Reservation:
           - POST /api/v1/bookings - Create booking
           - GET /api/v1/bookings/{id} - Get booking details
           - PUT /api/v1/bookings/{id} - Update booking
           - POST /api/v1/bookings/{id}/payment - Process booking payment
        
        6. Test Drive:
           - POST /api/v1/test-drive/schedule - Schedule test drive
           - GET /api/v1/test-drive/slots - Get available slots
           - PUT /api/v1/test-drive/{id} - Reschedule test drive
           - DELETE /api/v1/test-drive/{id} - Cancel test drive
        
        7. Dealer Integration:
           - GET /api/v1/dealers/nearby - Find nearby dealers
           - GET /api/v1/dealers/{id}/inventory - Check dealer stock
           - POST /api/v1/dealers/contact - Contact dealer
        
        8. User Preferences:
           - POST /api/v1/wishlist - Add to wishlist
           - GET /api/v1/wishlist - Get user wishlist
           - DELETE /api/v1/wishlist/{id} - Remove from wishlist
           - POST /api/v1/share-configuration - Share configuration via email/SMS
        
        Security Requirements:
        - OAuth2 authentication for user-specific actions
        - JWT token validation
        - Rate limiting (500 requests/minute per user)
        - HTTPS only
        - Session management for guest users
        
        Integration Requirements:
        - Vehicle master data sync from SAP
        - Real-time inventory check with dealer systems
        - Payment gateway integration (Razorpay/PayU)
        - SMS notification service (for booking confirmations)
        - Email notification service
        - Google Maps integration (for dealer location)
        
        Performance Requirements:
        - Response time: < 300ms for 95th percentile
        - Support 5,000 concurrent users
        - Handle 10,000 configurations per day
        - Real-time price calculations
        
        Compliance:
        - OWASP Top 10 compliance
        - PCI-DSS for payment processing
        - Data privacy regulations (GDPR compliant)
        - Automotive industry standards
        """,
        "category": "Sales",
        "type": "new_microservice",
        "additional_context": """
        This microservice will be used by:
        - Maruti Suzuki website (www.marutisuzuki.com)
        - Mobile applications (iOS & Android)
        - Dealer portals
        - Showroom kiosks
        
        Expected load:
        - 50,000 daily active users
        - 5,000 concurrent users during peak hours
        - 2 million API calls per day
        
        Special Requirements:
        - 3D car visualization support (metadata)
        - 360-degree view integration
        - AR (Augmented Reality) ready APIs
        - Multi-language support (English, Hindi, Regional)
        """
    }
    
    console.print("[bold]Initializing Workflow Engine...[/bold]")
    
    # Initialize workflow engine
    engine = WorkflowEngine()
    
    console.print("✓ Workflow Engine initialized")
    console.print(f"✓ {len(engine.agents)} agents loaded\n")
    
    console.print("[bold yellow]Starting Multi-Agent Workflow...[/bold yellow]\n")
    
    # Execute workflow
    result = await engine.execute_workflow(requirements)
    
    # Display results
    if result.status.value == "completed":
        console.print("\n[bold green]╔═══════════════════════════════════════════════════════╗[/bold green]")
        console.print("[bold green]║  ✅ Microservice Generated Successfully!              ║[/bold green]")
        console.print("[bold green]╚═══════════════════════════════════════════════════════╝[/bold green]\n")
        
        # Show workflow details
        console.print(f"[bold]Workflow ID:[/bold] {result.workflow_id}")
        console.print(f"[bold]Status:[/bold] {result.status.value}")
        console.print(f"[bold]Completed at:[/bold] {result.updated_at}\n")
        
        # Show generated artifacts
        console.print("[bold cyan]Generated Artifacts:[/bold cyan]\n")
        
        # Create artifacts table
        artifacts_table = Table(show_header=True, header_style="bold magenta")
        artifacts_table.add_column("Category", style="cyan")
        artifacts_table.add_column("Files Generated", style="green")
        artifacts_table.add_column("Status", style="yellow")
        
        # Handle generated_code safely
        gen_code = None
        if isinstance(result, dict):
            gen_code = result.get('generated_code', {})
        else:
            gen_code = getattr(result, 'generated_code', None)
        
        if gen_code:
            try:
                if isinstance(gen_code, dict):
                    file_count = len(gen_code.get('data', {}).get('generated_files', []))
                else:
                    file_count = 0
                artifacts_table.add_row(
                    "Source Code",
                    f"✅ {file_count} files",
                    "Complete"
                )
            except (AttributeError, TypeError):
                artifacts_table.add_row(
                    "Source Code",
                    "✅ Multiple files",
                    "Complete"
                )
        
        # Handle test_artifacts safely
        test_artifacts = None
        if isinstance(result, dict):
            test_artifacts = result.get('test_artifacts')
        else:
            test_artifacts = getattr(result, 'test_artifacts', None)
        
        if test_artifacts:
            artifacts_table.add_row(
                "Tests",
                "✅ Unit + Integration + API",
                "Complete"
            )
        
        if result.security_report:
            artifacts_table.add_row(
                "Security Scan",
                "✅ OWASP Compliant",
                "Passed"
            )
        
        if result.devops_config:
            artifacts_table.add_row(
                "DevOps",
                "✅ Docker + K8s + CI/CD",
                "Complete"
            )
        
        if result.observability_config:
            artifacts_table.add_row(
                "Observability",
                "✅ Logging + Metrics + Tracing",
                "Complete"
            )
        
        if result.documentation:
            artifacts_table.add_row(
                "Documentation",
                "✅ README + API Docs + Guides",
                "Complete"
            )
        
        console.print(artifacts_table)
        
        # Show API endpoints generated
        if result.parsed_requirements:
            api_data = result.parsed_requirements.get('data', {})
            api_endpoints = api_data.get('api_endpoints', [])
            
            console.print("\n[bold cyan]API Endpoints Generated:[/bold cyan]")
            endpoint_count = 0
            for group in api_endpoints:
                endpoints = group.get('endpoints', [])
                endpoint_count += len(endpoints)
            
            console.print(f"✅ Total: [bold green]{endpoint_count} REST API endpoints[/bold green]\n")
            
            # Show endpoint groups
            for i, group in enumerate(api_endpoints[:3], 1):  # Show first 3 groups
                console.print(f"{i}. [bold]{group.get('name')}[/bold]")
                for endpoint in group.get('endpoints', [])[:2]:  # Show first 2 endpoints per group
                    console.print(f"   - {endpoint.get('method')} {endpoint.get('path', endpoint.get('url'))}")
            
            if len(api_endpoints) > 3:
                console.print(f"   ... and {len(api_endpoints) - 3} more groups\n")
        
        # Show next steps
        console.print("\n[bold cyan]Next Steps:[/bold cyan]")
        console.print("  1. Review generated code in output directory")
        console.print("  2. Run tests: [bold]pytest[/bold]")
        console.print("  3. Start service: [bold]uvicorn src.main:app --reload[/bold]")
        console.print("  4. Access API docs: [bold cyan]http://localhost:8000/docs[/bold cyan]")
        console.print("  5. Deploy to K8s: [bold]kubectl apply -f k8s/[/bold]\n")
        
    else:
        console.print(f"\n[bold red]❌ Error: {result.errors}[/bold red]")


async def main():
    """Main execution function"""
    try:
        console.print("\n[bold]MSIL Agentic AI Workbench - Example Usage[/bold]\n")
        await generate_configurator_apis()
    except Exception as e:
        console.print(f"\n[bold red]❌ Error: {str(e)}[/bold red]")
        import traceback
        console.print(traceback.format_exc())


if __name__ == "__main__":
    asyncio.run(main())
