"""
Example: Generate MSDS Training APIs Microservice
=================================================
This example demonstrates how to use the Agentic AI Workbench
to generate a complete microservice for MSDS Training APIs
"""

import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import asyncio
from orchestrator.workflow_engine import WorkflowEngine
from rich.console import Console

console = Console()


async def generate_msds_apis():
    """Generate MSDS Training APIs microservice"""
    
    console.print("\n[bold cyan]╔═══════════════════════════════════════════════════════╗[/bold cyan]")
    console.print("[bold cyan]║  Generating MSDS Training APIs Microservice          ║[/bold cyan]")
    console.print("[bold cyan]╚═══════════════════════════════════════════════════════╝[/bold cyan]\n")
    
    # Define requirements
    requirements = {
        "name": "MSDS Training APIs",
        "description": """
        Comprehensive API suite for Maruti Suzuki Driving School (MSDS) training management system.
        
        Required APIs:
        1. Training Schedule Management:
           - GET /api/v1/schedules - List all training schedules
           - POST /api/v1/schedules - Create new schedule
           - PUT /api/v1/schedules/{id} - Update schedule
           - DELETE /api/v1/schedules/{id} - Delete schedule
        
        2. Trainee Information:
           - GET /api/v1/trainees - List all trainees with pagination
           - GET /api/v1/trainees/{id} - Get detailed trainee information
           - POST /api/v1/trainees - Register new trainee
           - PUT /api/v1/trainees/{id} - Update trainee information
        
        3. Online Sessions:
           - GET /api/v1/sessions/online - Fetch online session details
           - POST /api/v1/sessions/online - Create online session
           - GET /api/v1/sessions/online/{id}/participants - Get session participants
        
        4. Examinations:
           - GET /api/v1/examinations - List examinations
           - POST /api/v1/examinations - Create examination
           - POST /api/v1/examinations/{id}/complete - Complete examination
           - GET /api/v1/examinations/{id}/results - Get examination results
        
        5. Pricing:
           - GET /api/v1/pricing/list - Access price list
           - GET /api/v1/pricing/packages - Get available packages
        
        6. Digital Certificates:
           - POST /api/v1/certificates/issue - Issue digital certificate
           - GET /api/v1/certificates/{id} - Retrieve certificate
           - GET /api/v1/certificates/verify/{code} - Verify certificate
        
        7. Gamification:
           - GET /api/v1/gamification/leaderboard - Get leaderboard
           - POST /api/v1/gamification/achievements - Record achievement
           - GET /api/v1/gamification/badges/{trainee_id} - Get trainee badges
        
        8. Payment Processing:
           - POST /api/v1/payments/process - Process payment
           - GET /api/v1/payments/{id} - Get payment status
           - POST /api/v1/payments/refund - Process refund
        
        Security Requirements:
        - OAuth2 authentication for all endpoints
        - Role-based access control (Admin, Instructor, Trainee)
        - JWT token validation
        - Rate limiting (100 requests/minute per user)
        - HTTPS only
        
        Integration Requirements:
        - Mule ESB wrapper APIs for legacy system integration
        - Payment gateway integration (Razorpay/PayU)
        - SMS notification service
        - Email notification service
        - Certificate generation service
        
        Performance Requirements:
        - Response time: < 500ms for 95th percentile
        - Throughput: 1000 requests/second
        - Uptime: 99.9% SLA
        
        Compliance:
        - OWASP Top 10 compliance
        - PCI-DSS for payment processing
        - Data privacy regulations
        """,
        "category": "Presales",
        "type": "new_microservice",
        "additional_context": """
        This microservice will be used by:
        - MSDS mobile application
        - MSDS web portal
        - Admin dashboard
        - Third-party integrations
        
        Expected load:
        - 10,000 active trainees
        - 500 concurrent users during peak hours
        - 1 million API calls per day
        """
    }
    
    # Initialize workflow engine
    console.print("[yellow]Initializing Workflow Engine...[/yellow]")
    engine = WorkflowEngine()
    
    console.print("[green]✓ Workflow Engine initialized[/green]")
    console.print(f"[green]✓ {len(engine.agents)} agents loaded[/green]\n")
    
    # Execute workflow
    console.print("[bold yellow]Starting Multi-Agent Workflow...[/bold yellow]\n")
    
    try:
        result = await engine.execute_workflow(requirements)
        
        console.print("\n[bold green]╔═══════════════════════════════════════════════════════╗[/bold green]")
        console.print("[bold green]║  ✅ Microservice Generated Successfully!              ║[/bold green]")
        console.print("[bold green]╚═══════════════════════════════════════════════════════╝[/bold green]\n")
        
        console.print("[cyan]Workflow ID:[/cyan]", result.workflow_id)
        console.print("[cyan]Status:[/cyan]", result.status)
        console.print("[cyan]Completed at:[/cyan]", result.updated_at)
        
        if result.errors:
            console.print("\n[yellow]Warnings/Errors:[/yellow]")
            for error in result.errors:
                console.print(f"  • {error}")
        
        console.print("\n[bold cyan]Generated Artifacts:[/bold cyan]")
        
        if result.parsed_requirements:
            console.print("  ✓ Requirements parsed and structured")
        
        if result.design_artifacts:
            console.print("  ✓ Architecture designed")
            console.print("  ✓ OpenAPI specification generated")
            console.print("  ✓ Data models created")
        
        # Handle generated_code safely
        gen_code = None
        if isinstance(result, dict):
            gen_code = result.get('generated_code', {})
        else:
            gen_code = getattr(result, 'generated_code', None)
        
        if gen_code:
            console.print("  ✓ Source code generated")
            try:
                if isinstance(gen_code, dict):
                    output_path = gen_code.get('data', {}).get('output_path', 'N/A')
                else:
                    output_path = 'N/A'
                console.print(f"  ✓ Output: {output_path}")
            except (AttributeError, TypeError):
                console.print("  ✓ Output: ./output/MSDS Training APIs")
        
        # Handle test_artifacts safely
        test_artifacts = None
        if isinstance(result, dict):
            test_artifacts = result.get('test_artifacts')
        else:
            test_artifacts = getattr(result, 'test_artifacts', None)
        
        if test_artifacts:
            console.print("  ✓ Test suites generated")
            console.print("  ✓ Unit tests created")
            console.print("  ✓ Integration tests created")
            console.print("  ✓ API tests created")
        
        # Handle security_report safely
        sec_report = None
        if isinstance(result, dict):
            sec_report = result.get('security_report')
        else:
            sec_report = getattr(result, 'security_report', None)
        
        if sec_report:
            if isinstance(sec_report, dict):
                report = sec_report.get('data', {})
            else:
                report = {}
            console.print("  ✓ Security scan completed")
            console.print(f"    - Vulnerabilities: {report.get('total_issues', 0)}")
            console.print(f"    - OWASP Compliant: {report.get('owasp_compliance', {}).get('compliant', False)}")
        
        if result.devops_config:
            console.print("  ✓ CI/CD pipeline configured")
            console.print("  ✓ Kubernetes manifests generated")
            console.print("  ✓ Helm charts created")
        
        if result.observability_config:
            console.print("  ✓ Logging configured")
            console.print("  ✓ Metrics endpoint setup")
            console.print("  ✓ Distributed tracing enabled")
        
        if result.documentation:
            console.print("  ✓ Documentation generated")
            console.print("  ✓ README.md created")
            console.print("  ✓ API documentation created")
            console.print("  ✓ Deployment guide created")
        
        console.print("\n[bold green]Next Steps:[/bold green]")
        console.print("  1. Review generated code in output directory")
        console.print("  2. Run tests: pytest")
        console.print("  3. Start service: uvicorn src.main:app --reload")
        console.print("  4. Access API docs: http://localhost:8000/docs")
        console.print("  5. Deploy to K8s: kubectl apply -f k8s/")
        
    except Exception as e:
        console.print(f"\n[bold red]❌ Error: {str(e)}[/bold red]")
        raise


async def generate_service_apis():
    """Generate Service Payment Settlement APIs"""
    
    requirements = {
        "name": "Service Payment Settlement APIs",
        "description": """
        APIs for service payment settlement and invoice generation.
        
        Features:
        - RSA payment settlements to technicians
        - Standard service invoice generation and retrieval
        - PMS invoice generation for Gold packages
        - CCP invoice generation for rodent-protection products
        - Payment reconciliation
        - Settlement reports
        """,
        "category": "Sales",
        "type": "new_microservice"
    }
    
    engine = WorkflowEngine()
    result = await engine.execute_workflow(requirements)
    
    console.print(f"\n[green]✓ Service APIs generated: {result.workflow_id}[/green]")


async def generate_car_configurator_apis():
    """Generate Car Configurator APIs"""
    
    requirements = {
        "name": "Car Configurator APIs",
        "description": """
        APIs for car configuration and accessory management.
        
        Features:
        - Fetch active employee details
        - Followup history against accessory enquiry
        - Check stock availability of accessories
        - Get active states and cities
        - Fetch accessories categories
        - Calculate extended warranty amount
        - Calculate MCP amount
        - Assign enquiry to MSPIN
        - Update enquiry status
        """,
        "category": "Sales",
        "type": "new_microservice"
    }
    
    engine = WorkflowEngine()
    result = await engine.execute_workflow(requirements)
    
    console.print(f"\n[green]✓ Car Configurator APIs generated: {result.workflow_id}[/green]")


async def main():
    """Main execution"""
    
    console.print("\n[bold cyan]MSIL Agentic AI Workbench - Example Usage[/bold cyan]\n")
    
    # Generate MSDS APIs (most comprehensive example)
    await generate_msds_apis()
    
    # Uncomment to generate other microservices:
    # await generate_service_apis()
    # await generate_car_configurator_apis()


if __name__ == "__main__":
    asyncio.run(main())
