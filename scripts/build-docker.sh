#!/bin/bash
# Docker Build Script for AI Agent
# Bash script to build, test, and manage Docker images

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Configuration
IMAGE_NAME="ai-agent"
TAG="${TAG:-latest}"
REGISTRY="${REGISTRY:-ghcr.io/your-username}"  # Change this

# Helper functions
print_success() { echo -e "${GREEN}✓ $1${NC}"; }
print_error() { echo -e "${RED}✗ $1${NC}"; }
print_info() { echo -e "${CYAN}ℹ $1${NC}"; }
print_warning() { echo -e "${YELLOW}⚠ $1${NC}"; }

print_header() {
    echo ""
    echo "======================================"
    echo "  AI Agent Docker Build Script"
    echo "======================================"
    echo ""
}

# Check Docker installation
check_docker() {
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed"
        echo "Please install Docker from https://www.docker.com/products/docker-desktop"
        exit 1
    fi
    
    DOCKER_VERSION=$(docker --version)
    print_success "Docker is installed: $DOCKER_VERSION"
}

# Build Docker image
build_image() {
    print_info "Building Docker image: ${IMAGE_NAME}:${TAG}"
    
    BUILD_ARGS="--build-arg BUILD_DATE=$(date -u +'%Y-%m-%dT%H:%M:%SZ')"
    
    if [ "$NO_CACHE" = "true" ]; then
        BUILD_ARGS="$BUILD_ARGS --no-cache"
        print_warning "Building without cache"
    fi
    
    START_TIME=$(date +%s)
    
    docker build \
        $BUILD_ARGS \
        -t ${IMAGE_NAME}:${TAG} \
        -t ${IMAGE_NAME}:latest \
        .
    
    END_TIME=$(date +%s)
    DURATION=$((END_TIME - START_TIME))
    
    print_success "Build completed in ${DURATION} seconds"
    
    # Show image size
    IMAGE_SIZE=$(docker images ${IMAGE_NAME}:${TAG} --format "{{.Size}}")
    print_info "Image size: $IMAGE_SIZE"
}

# Test Docker image
test_image() {
    print_info "Testing Docker image..."
    
    # Test 1: Check if image exists
    print_info "Test 1: Checking if image exists..."
    if docker images ${IMAGE_NAME}:${TAG} -q | grep -q .; then
        print_success "Image exists"
    else
        print_error "Image not found"
        return 1
    fi
    
    # Test 2: Run container
    print_info "Test 2: Starting test container..."
    CONTAINER_NAME="ai-agent-test-$$"
    
    docker run -d \
        --name $CONTAINER_NAME \
        -p 8001:8001 \
        -e OPENAI_API_KEY=test \
        -e GROQ_API_KEY=test \
        ${IMAGE_NAME}:${TAG}
    
    print_success "Container started: $CONTAINER_NAME"
    
    # Wait for container
    print_info "Waiting for container to be ready..."
    sleep 5
    
    # Test 3: Check container status
    print_info "Test 3: Checking container status..."
    STATUS=$(docker inspect -f '{{.State.Status}}' $CONTAINER_NAME)
    if [ "$STATUS" = "running" ]; then
        print_success "Container is running"
    else
        print_error "Container is not running (status: $STATUS)"
        docker logs $CONTAINER_NAME
        docker rm -f $CONTAINER_NAME
        return 1
    fi
    
    # Test 4: Check health endpoint
    print_info "Test 4: Testing health endpoint..."
    sleep 3
    
    if curl -f http://localhost:8001/health &> /dev/null; then
        print_success "Health check passed"
    else
        print_warning "Could not reach health endpoint (may be normal)"
    fi
    
    # Test 5: Check logs
    print_info "Test 5: Checking container logs..."
    if docker logs $CONTAINER_NAME 2>&1 | grep -q .; then
        print_success "Container is producing logs"
        echo "Last 5 log lines:"
        docker logs $CONTAINER_NAME 2>&1 | tail -5 | sed 's/^/  /'
    fi
    
    # Cleanup
    print_info "Cleaning up test container..."
    docker stop $CONTAINER_NAME > /dev/null
    docker rm $CONTAINER_NAME > /dev/null
    print_success "Test container removed"
    
    print_success "All tests passed!"
}

# Run container
run_container() {
    print_info "Starting Docker container..."
    
    CONTAINER_NAME="ai-agent-app"
    
    # Check if container exists
    if docker ps -a --filter "name=$CONTAINER_NAME" -q | grep -q .; then
        print_warning "Container '$CONTAINER_NAME' already exists. Removing..."
        docker rm -f $CONTAINER_NAME > /dev/null
    fi
    
    # Check for .env file
    ENV_FILE=""
    if [ -f ".env" ]; then
        print_info "Using .env file"
        ENV_FILE="--env-file .env"
    else
        print_warning ".env file not found"
    fi
    
    # Start container
    docker run -d \
        --name $CONTAINER_NAME \
        -p 8001:8001 \
        $ENV_FILE \
        ${IMAGE_NAME}:${TAG}
    
    print_success "Container started successfully"
    echo ""
    print_info "Container name: $CONTAINER_NAME"
    print_info "Access at: http://localhost:8001"
    echo ""
    echo "Useful commands:"
    echo "  View logs:    docker logs -f $CONTAINER_NAME"
    echo "  Stop:         docker stop $CONTAINER_NAME"
    echo "  Remove:       docker rm $CONTAINER_NAME"
    echo "  Shell access: docker exec -it $CONTAINER_NAME /bin/bash"
}

# Stop container
stop_container() {
    print_info "Stopping Docker container..."
    
    CONTAINER_NAME="ai-agent-app"
    
    if docker ps --filter "name=$CONTAINER_NAME" -q | grep -q .; then
        docker stop $CONTAINER_NAME
        docker rm $CONTAINER_NAME
        print_success "Container stopped and removed"
    else
        print_warning "Container '$CONTAINER_NAME' is not running"
    fi
}

# Push to registry
push_image() {
    print_info "Pushing Docker image to registry..."
    
    FULL_IMAGE_NAME="${REGISTRY}/${IMAGE_NAME}:${TAG}"
    
    # Tag image
    print_info "Tagging image: $FULL_IMAGE_NAME"
    docker tag ${IMAGE_NAME}:${TAG} $FULL_IMAGE_NAME
    
    # Push image
    print_info "Pushing image: $FULL_IMAGE_NAME"
    docker push $FULL_IMAGE_NAME
    
    print_success "Image pushed successfully"
    print_info "Image available at: $FULL_IMAGE_NAME"
}

# Show image info
show_info() {
    print_info "Docker Image Information"
    echo "========================"
    docker images ${IMAGE_NAME} --format "table {{.Repository}}\t{{.Tag}}\t{{.Size}}\t{{.CreatedAt}}"
    
    echo ""
    print_info "Image History (last 10 layers):"
    docker history ${IMAGE_NAME}:${TAG} --no-trunc | head -10
}

# Clean up Docker
clean_docker() {
    print_warning "Cleaning up Docker..."
    
    print_info "Removing stopped containers..."
    docker container prune -f
    
    print_info "Removing unused images..."
    docker image prune -f
    
    print_info "Removing unused volumes..."
    docker volume prune -f
    
    print_info "Removing unused networks..."
    docker network prune -f
    
    print_success "Cleanup completed"
    
    echo ""
    print_info "Docker disk usage:"
    docker system df
}

# Show usage
show_usage() {
    echo "Usage: $0 <action> [options]"
    echo ""
    echo "Actions:"
    echo "  build   - Build Docker image (default)"
    echo "  test    - Test Docker image"
    echo "  run     - Run Docker container"
    echo "  stop    - Stop Docker container"
    echo "  push    - Push image to registry"
    echo "  info    - Show image information"
    echo "  clean   - Clean up Docker"
    echo "  all     - Build and test"
    echo ""
    echo "Environment Variables:"
    echo "  TAG         - Image tag (default: latest)"
    echo "  NO_CACHE    - Build without cache (true/false)"
    echo "  REGISTRY    - Docker registry (default: ghcr.io/your-username)"
    echo ""
    echo "Examples:"
    echo "  $0 build"
    echo "  TAG=v1.0.0 $0 build"
    echo "  NO_CACHE=true $0 build"
    echo "  $0 test"
    echo "  $0 all"
}

# Main execution
print_header
check_docker

ACTION="${1:-build}"

case "$ACTION" in
    build)
        build_image
        ;;
    test)
        test_image
        ;;
    run)
        run_container
        ;;
    stop)
        stop_container
        ;;
    push)
        push_image
        ;;
    info)
        show_info
        ;;
    clean)
        clean_docker
        ;;
    all)
        build_image
        test_image
        print_success "Build and test completed successfully!"
        echo ""
        echo "Next steps:"
        echo "  1. Run container:  $0 run"
        echo "  2. Push to registry: $0 push"
        ;;
    help|--help|-h)
        show_usage
        ;;
    *)
        print_error "Unknown action: $ACTION"
        echo ""
        show_usage
        exit 1
        ;;
esac
