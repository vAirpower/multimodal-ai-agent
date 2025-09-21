#!/bin/bash

# Deployment Script for Multimodal AI Agent
# This script handles deployment to different environments

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PROJECT_NAME="multimodal-ai-agent"
DOCKER_REGISTRY="${DOCKER_REGISTRY:-ghcr.io}"
DOCKER_NAMESPACE="${DOCKER_NAMESPACE:-$GITHUB_REPOSITORY}"

# Function to print colored output
print_color() {
    color=$1
    message=$2
    echo -e "${color}${message}${NC}"
}

# Function to check prerequisites
check_prerequisites() {
    print_color "$BLUE" "Checking prerequisites..."
    
    # Check Docker
    if ! command -v docker &> /dev/null; then
        print_color "$RED" "Docker is not installed. Please install Docker first."
        exit 1
    fi
    
    # Check Docker Compose
    if ! command -v docker compose &> /dev/null; then
        print_color "$RED" "Docker Compose is not installed. Please install Docker Compose first."
        exit 1
    fi
    
    # Check environment file
    if [ ! -f ".env" ]; then
        print_color "$YELLOW" ".env file not found. Creating from .env.example..."
        cp .env.example .env
        print_color "$YELLOW" "Please update .env file with your configuration."
        exit 1
    fi
    
    print_color "$GREEN" "Prerequisites check passed!"
}

# Function to build images
build_images() {
    environment=$1
    print_color "$BLUE" "Building Docker images for $environment..."
    
    # Build backend
    print_color "$YELLOW" "Building backend image..."
    docker build -t ${PROJECT_NAME}-backend:latest ./backend
    
    # Build frontend
    print_color "$YELLOW" "Building frontend image..."
    docker build -t ${PROJECT_NAME}-frontend:latest ./frontend
    
    print_color "$GREEN" "Images built successfully!"
}

# Function to push images to registry
push_images() {
    print_color "$BLUE" "Pushing images to registry..."
    
    # Tag and push backend
    docker tag ${PROJECT_NAME}-backend:latest ${DOCKER_REGISTRY}/${DOCKER_NAMESPACE}-backend:latest
    docker push ${DOCKER_REGISTRY}/${DOCKER_NAMESPACE}-backend:latest
    
    # Tag and push frontend
    docker tag ${PROJECT_NAME}-frontend:latest ${DOCKER_REGISTRY}/${DOCKER_NAMESPACE}-frontend:latest
    docker push ${DOCKER_REGISTRY}/${DOCKER_NAMESPACE}-frontend:latest
    
    print_color "$GREEN" "Images pushed to registry!"
}

# Function to deploy to development
deploy_development() {
    print_color "$BLUE" "Deploying to development environment..."
    
    # Stop existing containers
    docker compose down
    
    # Pull latest images
    docker compose pull
    
    # Start services
    docker compose up -d
    
    # Wait for services to be healthy
    print_color "$YELLOW" "Waiting for services to be healthy..."
    sleep 30
    
    # Check health
    docker compose ps
    
    print_color "$GREEN" "Development deployment complete!"
    print_color "$BLUE" "Access the application at: http://localhost"
}

# Function to deploy to staging
deploy_staging() {
    print_color "$BLUE" "Deploying to staging environment..."
    
    # Use staging compose file
    docker compose -f docker-compose.yml -f docker-compose.staging.yml down
    docker compose -f docker-compose.yml -f docker-compose.staging.yml pull
    docker compose -f docker-compose.yml -f docker-compose.staging.yml up -d
    
    # Run database migrations
    print_color "$YELLOW" "Running database migrations..."
    docker compose exec -T backend python -m alembic upgrade head
    
    print_color "$GREEN" "Staging deployment complete!"
}

# Function to deploy to production
deploy_production() {
    print_color "$BLUE" "Deploying to production environment..."
    
    # Confirmation prompt
    print_color "$RED" "WARNING: You are about to deploy to PRODUCTION!"
    read -p "Are you sure? Type 'yes' to continue: " confirmation
    
    if [ "$confirmation" != "yes" ]; then
        print_color "$YELLOW" "Production deployment cancelled."
        exit 0
    fi
    
    # Create backup
    print_color "$YELLOW" "Creating backup..."
    ./scripts/backup.sh
    
    # Use production compose file
    docker compose -f docker-compose.yml -f docker-compose.prod.yml down
    docker compose -f docker-compose.yml -f docker-compose.prod.yml pull
    docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d
    
    # Run database migrations
    print_color "$YELLOW" "Running database migrations..."
    docker compose -f docker-compose.yml -f docker-compose.prod.yml exec -T backend python -m alembic upgrade head
    
    # Health check
    print_color "$YELLOW" "Performing health check..."
    sleep 60
    curl -f https://${PROD_DOMAIN}/health || {
        print_color "$RED" "Health check failed! Rolling back..."
        ./scripts/rollback.sh
        exit 1
    }
    
    print_color "$GREEN" "Production deployment complete!"
}

# Function to show logs
show_logs() {
    service=$1
    if [ -z "$service" ]; then
        docker compose logs -f
    else
        docker compose logs -f $service
    fi
}

# Function to run tests
run_tests() {
    print_color "$BLUE" "Running tests..."
    
    # Backend tests
    print_color "$YELLOW" "Running backend tests..."
    docker compose exec backend pytest tests/ -v
    
    # Frontend tests
    print_color "$YELLOW" "Running frontend tests..."
    docker compose exec frontend npm test
    
    print_color "$GREEN" "All tests passed!"
}

# Function to clean up
cleanup() {
    print_color "$BLUE" "Cleaning up..."
    
    # Stop all containers
    docker compose down
    
    # Remove unused images
    docker image prune -f
    
    # Remove unused volumes (careful!)
    read -p "Remove unused volumes? (y/n): " remove_volumes
    if [ "$remove_volumes" = "y" ]; then
        docker volume prune -f
    fi
    
    print_color "$GREEN" "Cleanup complete!"
}

# Function to show status
show_status() {
    print_color "$BLUE" "Service Status:"
    docker compose ps
    
    print_color "$BLUE" "\nResource Usage:"
    docker stats --no-stream
}

# Function to scale service
scale_service() {
    service=$1
    replicas=$2
    
    if [ -z "$service" ] || [ -z "$replicas" ]; then
        print_color "$RED" "Usage: ./deploy.sh scale <service> <replicas>"
        exit 1
    fi
    
    print_color "$BLUE" "Scaling $service to $replicas replicas..."
    docker compose up -d --scale $service=$replicas
    
    print_color "$GREEN" "Scaling complete!"
}

# Main script
main() {
    command=${1:-help}
    
    case $command in
        dev|development)
            check_prerequisites
            build_images "development"
            deploy_development
            ;;
        staging)
            check_prerequisites
            build_images "staging"
            push_images
            deploy_staging
            ;;
        prod|production)
            check_prerequisites
            build_images "production"
            push_images
            deploy_production
            ;;
        build)
            check_prerequisites
            build_images ${2:-development}
            ;;
        push)
            push_images
            ;;
        test)
            run_tests
            ;;
        logs)
            show_logs $2
            ;;
        status)
            show_status
            ;;
        scale)
            scale_service $2 $3
            ;;
        cleanup)
            cleanup
            ;;
        help)
            print_color "$BLUE" "Multimodal AI Agent Deployment Script"
            echo ""
            echo "Usage: ./deploy.sh [command] [options]"
            echo ""
            echo "Commands:"
            echo "  dev, development    Deploy to development environment"
            echo "  staging            Deploy to staging environment"
            echo "  prod, production   Deploy to production environment"
            echo "  build [env]        Build Docker images"
            echo "  push               Push images to registry"
            echo "  test               Run tests"
            echo "  logs [service]     Show logs (all services or specific)"
            echo "  status             Show service status"
            echo "  scale <svc> <num>  Scale a service"
            echo "  cleanup            Clean up Docker resources"
            echo "  help               Show this help message"
            ;;
        *)
            print_color "$RED" "Unknown command: $command"
            echo "Run './deploy.sh help' for usage information."
            exit 1
            ;;
    esac
}

# Run main function
main "$@"
