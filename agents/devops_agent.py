"""
DevOps Agent
============
Sets up CI/CD pipelines, deployment configurations, and infrastructure
"""

from typing import Dict, Any
from pathlib import Path
from agents.base_agent import BaseAgent
from utils.logger import get_logger

logger = get_logger(__name__)


class DevOpsAgent(BaseAgent):
    """
    Agent responsible for DevSecOps automation
    """
    
    def __init__(self):
        super().__init__(
            name="DevOps Agent",
            description="CI/CD pipeline and deployment automation"
        )
    
    async def _execute_task(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Setup DevSecOps infrastructure"""
        logger.info("Setting up DevSecOps infrastructure...")
        
        code_data = input_data.get('data', {})
        output_path = Path(code_data.get('output_path', './output/microservice'))
        
        # Generate CI/CD pipeline
        cicd_config = await self._generate_cicd_pipeline(output_path)
        
        # Generate Kubernetes manifests
        k8s_manifests = await self._generate_k8s_manifests(output_path)
        
        # Generate Helm charts
        helm_charts = await self._generate_helm_charts(output_path)
        
        # Generate deployment scripts
        deploy_scripts = await self._generate_deployment_scripts(output_path)
        
        return {
            "cicd_config": cicd_config,
            "k8s_manifests": k8s_manifests,
            "helm_charts": helm_charts,
            "deployment_scripts": deploy_scripts
        }
    
    async def _generate_cicd_pipeline(self, base_path: Path) -> Dict[str, Any]:
        """Generate CI/CD pipeline configuration"""
        
        # Jenkins pipeline
        jenkinsfile = '''pipeline {
    agent any
    
    environment {
        DOCKER_REGISTRY = credentials('docker-registry')
        K8S_CLUSTER = 'msil-production'
    }
    
    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }
        
        stage('Build') {
            steps {
                sh 'python -m pip install -r requirements.txt'
                sh 'python -m pytest tests/'
            }
        }
        
        stage('Security Scan') {
            steps {
                sh 'bandit -r src/ -f json -o bandit-report.json'
                sh 'safety check --json > safety-report.json'
            }
        }
        
        stage('Build Docker Image') {
            steps {
                sh 'docker build -t ${DOCKER_REGISTRY}/microservice:${BUILD_NUMBER} .'
            }
        }
        
        stage('Push to Registry') {
            steps {
                sh 'docker push ${DOCKER_REGISTRY}/microservice:${BUILD_NUMBER}'
            }
        }
        
        stage('Deploy to Dev') {
            steps {
                sh 'kubectl apply -f k8s/dev/ --namespace=dev'
            }
        }
        
        stage('Integration Tests') {
            steps {
                sh 'python -m pytest tests/integration/'
            }
        }
        
        stage('Deploy to Production') {
            when {
                branch 'main'
            }
            steps {
                input message: 'Deploy to production?'
                sh 'kubectl apply -f k8s/prod/ --namespace=prod'
            }
        }
    }
    
    post {
        always {
            cleanWs()
        }
        success {
            slackSend color: 'good', message: "Deployment successful: ${env.JOB_NAME} ${env.BUILD_NUMBER}"
        }
        failure {
            slackSend color: 'danger', message: "Deployment failed: ${env.JOB_NAME} ${env.BUILD_NUMBER}"
        }
    }
}
'''
        
        jenkins_file = base_path / "Jenkinsfile"
        jenkins_file.write_text(jenkinsfile, encoding='utf-8')
        
        # GitHub Actions
        github_actions = '''name: CI/CD Pipeline

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  build-and-test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        pip install pytest pytest-cov bandit safety
    
    - name: Run tests
      run: pytest tests/ --cov=src --cov-report=xml
    
    - name: Security scan
      run: |
        bandit -r src/
        safety check
    
    - name: Build Docker image
      run: docker build -t microservice:${{ github.sha }} .
    
    - name: Deploy to staging
      if: github.ref == 'refs/heads/develop'
      run: echo "Deploy to staging"
    
    - name: Deploy to production
      if: github.ref == 'refs/heads/main'
      run: echo "Deploy to production"
'''
        
        gh_actions_dir = base_path / ".github" / "workflows"
        gh_actions_dir.mkdir(parents=True, exist_ok=True)
        (gh_actions_dir / "ci-cd.yml").write_text(github_actions, encoding='utf-8')
        
        return {
            "jenkinsfile": str(jenkins_file),
            "github_actions": str(gh_actions_dir / "ci-cd.yml")
        }
    
    async def _generate_k8s_manifests(self, base_path: Path) -> Dict[str, Any]:
        """Generate Kubernetes manifests"""
        
        k8s_dir = base_path / "k8s"
        k8s_dir.mkdir(parents=True, exist_ok=True)
        
        # Deployment
        deployment = '''apiVersion: apps/v1
kind: Deployment
metadata:
  name: microservice
  labels:
    app: microservice
spec:
  replicas: 3
  selector:
    matchLabels:
      app: microservice
  template:
    metadata:
      labels:
        app: microservice
    spec:
      containers:
      - name: microservice
        image: docker.msil.com/microservice:latest
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: db-credentials
              key: url
        resources:
          requests:
            memory: "256Mi"
            cpu: "250m"
          limits:
            memory: "512Mi"
            cpu: "500m"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
'''
        
        (k8s_dir / "deployment.yaml").write_text(deployment, encoding='utf-8')
        
        # Service
        service = '''apiVersion: v1
kind: Service
metadata:
  name: microservice
spec:
  selector:
    app: microservice
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
  type: LoadBalancer
'''
        
        (k8s_dir / "service.yaml").write_text(service, encoding='utf-8')
        
        # Ingress
        ingress = '''apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: microservice
  annotations:
    kubernetes.io/ingress.class: nginx
    cert-manager.io/cluster-issuer: letsencrypt-prod
spec:
  tls:
  - hosts:
    - api.msil.com
    secretName: api-tls
  rules:
  - host: api.msil.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: microservice
            port:
              number: 80
'''
        
        (k8s_dir / "ingress.yaml").write_text(ingress, encoding='utf-8')
        
        return {
            "deployment": str(k8s_dir / "deployment.yaml"),
            "service": str(k8s_dir / "service.yaml"),
            "ingress": str(k8s_dir / "ingress.yaml")
        }
    
    async def _generate_helm_charts(self, base_path: Path) -> Dict[str, Any]:
        """Generate Helm charts"""
        
        helm_dir = base_path / "helm" / "microservice"
        helm_dir.mkdir(parents=True, exist_ok=True)
        
        chart_yaml = '''apiVersion: v2
name: microservice
description: MSIL Microservice Helm Chart
type: application
version: 1.0.0
appVersion: "1.0.0"
'''
        
        (helm_dir / "Chart.yaml").write_text(chart_yaml, encoding='utf-8')
        
        values_yaml = '''replicaCount: 3

image:
  repository: docker.msil.com/microservice
  pullPolicy: IfNotPresent
  tag: "latest"

service:
  type: LoadBalancer
  port: 80
  targetPort: 8000

ingress:
  enabled: true
  className: nginx
  hosts:
    - host: api.msil.com
      paths:
        - path: /
          pathType: Prefix

resources:
  limits:
    cpu: 500m
    memory: 512Mi
  requests:
    cpu: 250m
    memory: 256Mi

autoscaling:
  enabled: true
  minReplicas: 3
  maxReplicas: 10
  targetCPUUtilizationPercentage: 80
'''
        
        (helm_dir / "values.yaml").write_text(values_yaml, encoding='utf-8')
        
        return {
            "chart": str(helm_dir / "Chart.yaml"),
            "values": str(helm_dir / "values.yaml")
        }
    
    async def _generate_deployment_scripts(self, base_path: Path) -> Dict[str, Any]:
        """Generate deployment scripts"""
        
        scripts_dir = base_path / "scripts"
        scripts_dir.mkdir(parents=True, exist_ok=True)
        
        deploy_sh = '''#!/bin/bash
set -e

ENVIRONMENT=${1:-dev}
VERSION=${2:-latest}

echo "Deploying to $ENVIRONMENT with version $VERSION"

# Build Docker image
docker build -t microservice:$VERSION .

# Tag image
docker tag microservice:$VERSION docker.msil.com/microservice:$VERSION

# Push to registry
docker push docker.msil.com/microservice:$VERSION

# Deploy to Kubernetes
kubectl apply -f k8s/$ENVIRONMENT/ --namespace=$ENVIRONMENT

# Wait for rollout
kubectl rollout status deployment/microservice -n $ENVIRONMENT

echo "Deployment complete!"
'''
        
        (scripts_dir / "deploy.sh").write_text(deploy_sh, encoding='utf-8')
        
        return {
            "deploy_script": str(scripts_dir / "deploy.sh")
        }
