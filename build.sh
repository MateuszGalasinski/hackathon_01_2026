#!/bin/bash

# Mystery Gym Bingo - Build and Host Script
# This script builds and runs the Docker containers for the application

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    print_error "Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    print_error "Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Use docker compose (v2) if available, otherwise docker-compose (v1)
if docker compose version &> /dev/null; then
    DOCKER_COMPOSE="docker compose"
else
    DOCKER_COMPOSE="docker-compose"
fi

# Check if .env file exists
if [ ! -f "backend/.env" ]; then
    print_warn "backend/.env file not found. Creating from template..."
    cat > backend/.env << EOF
GOOGLE_API_KEY=your_google_api_key_here
MONGODB_URL=mongodb://admin:password@localhost:27017/?authSource=admin
MONGODB_DATABASE_NAME=hidden_gym_bingo
GEMINI_MODEL=gemini-2.5-flash
GEMINI_TEMPERATURE=0.3
GEMINI_MAX_OUTPUT_TOKENS=2048
GEMINI_TOP_P=0.95
GEMINI_TOP_K=40
LLM_TIMEOUT_SECONDS=120
LLM_MAX_RETRIES=3
BINGO_CARD_SIZE=2
TASK_VERIFICATION_SERVICE=mocked
EOF
    print_warn "Please edit backend/.env and add your GOOGLE_API_KEY before running the app."
fi

# Parse command line arguments
COMMAND=${1:-build}
TAG=""

# Parse tag if provided
if [ "$COMMAND" = "build" ]; then
    # Check for --tag or -t flag
    if [ "$2" = "--tag" ] || [ "$2" = "-t" ]; then
        if [ -z "$3" ]; then
            print_error "Tag value required after $2"
            exit 1
        fi
        TAG="$3"
    # Check if second argument is a tag (not a flag)
    elif [ -n "$2" ] && [ "$2" != "--tag" ] && [ "$2" != "-t" ]; then
        TAG="$2"
    fi
fi

case $COMMAND in
    build)
        if [ -n "$TAG" ]; then
            print_info "Building Docker images with tag: $TAG..."
            IMAGE_NAME="mystery-gym-bingo-backend"
            # Build the image
            $DOCKER_COMPOSE build backend
            
            # Get the image ID from docker-compose (most reliable method)
            IMAGE_ID=$($DOCKER_COMPOSE images -q backend 2>/dev/null)
            
            if [ -n "$IMAGE_ID" ]; then
                docker tag "$IMAGE_ID" "${IMAGE_NAME}:${TAG}"
                print_info "Image tagged as: ${IMAGE_NAME}:${TAG}"
            else
                # Fallback: try to find by project name pattern
                PROJECT_NAME=$(basename "$(pwd)" | tr '[:upper:]' '[:lower:]' | sed 's/[^a-z0-9]//g')
                COMPOSE_IMAGE="${PROJECT_NAME}-backend"
                
                # Find the most recently created image for this service
                RECENT_IMAGE=$(docker images --format "{{.ID}} {{.CreatedAt}}" --filter "reference=${COMPOSE_IMAGE}*" | sort -k2 -r | head -1 | awk '{print $1}')
                
                if [ -n "$RECENT_IMAGE" ]; then
                    docker tag "$RECENT_IMAGE" "${IMAGE_NAME}:${TAG}"
                    print_info "Image tagged as: ${IMAGE_NAME}:${TAG}"
                else
                    print_warn "Could not automatically tag image. You can tag manually:"
                    print_warn "  docker images  # Find your image"
                    print_warn "  docker tag <image-id> ${IMAGE_NAME}:${TAG}"
                fi
            fi
        else
            print_info "Building Docker images..."
            $DOCKER_COMPOSE build
        fi
        print_info "Build complete!"
        ;;
    
    up|start)
        print_info "Starting containers..."
        $DOCKER_COMPOSE up -d
        print_info "Containers started!"
        print_info "Application will be available at http://localhost:8000"
        print_info "Mongo Express (admin UI) at http://localhost:8081"
        ;;
    
    down|stop)
        print_info "Stopping containers..."
        $DOCKER_COMPOSE down
        print_info "Containers stopped!"
        ;;
    
    restart)
        print_info "Restarting containers..."
        $DOCKER_COMPOSE restart
        print_info "Containers restarted!"
        ;;
    
    logs)
        print_info "Showing logs (Ctrl+C to exit)..."
        $DOCKER_COMPOSE logs -f
        ;;
    
    rebuild)
        REBUILD_TAG=""
        # Check for tag in rebuild command
        if [ "$2" = "--tag" ] || [ "$2" = "-t" ]; then
            if [ -z "$3" ]; then
                print_error "Tag value required after $2"
                exit 1
            fi
            REBUILD_TAG="$3"
        elif [ -n "$2" ] && [ "$2" != "--tag" ] && [ "$2" != "-t" ]; then
            REBUILD_TAG="$2"
        fi
        
        print_info "Rebuilding containers..."
        $DOCKER_COMPOSE down
        $DOCKER_COMPOSE build --no-cache backend
        
        if [ -n "$REBUILD_TAG" ]; then
            IMAGE_NAME="mystery-gym-bingo-backend"
            IMAGE_ID=$($DOCKER_COMPOSE images -q backend 2>/dev/null)
            
            if [ -n "$IMAGE_ID" ]; then
                docker tag "$IMAGE_ID" "${IMAGE_NAME}:${REBUILD_TAG}"
                print_info "Image tagged as: ${IMAGE_NAME}:${REBUILD_TAG}"
            else
                PROJECT_NAME=$(basename "$(pwd)" | tr '[:upper:]' '[:lower:]' | sed 's/[^a-z0-9]//g')
                COMPOSE_IMAGE="${PROJECT_NAME}-backend"
                RECENT_IMAGE=$(docker images --format "{{.ID}} {{.CreatedAt}}" --filter "reference=${COMPOSE_IMAGE}*" | sort -k2 -r | head -1 | awk '{print $1}')
                
                if [ -n "$RECENT_IMAGE" ]; then
                    docker tag "$RECENT_IMAGE" "${IMAGE_NAME}:${REBUILD_TAG}"
                    print_info "Image tagged as: ${IMAGE_NAME}:${REBUILD_TAG}"
                fi
            fi
        fi
        
        $DOCKER_COMPOSE up -d
        print_info "Rebuild complete!"
        print_info "Application will be available at http://localhost:8000"
        ;;
    
    clean)
        print_warn "This will remove all containers, volumes, and images. Are you sure? (y/N)"
        read -r response
        if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
            print_info "Cleaning up..."
            $DOCKER_COMPOSE down -v --rmi all
            print_info "Cleanup complete!"
        else
            print_info "Cleanup cancelled."
        fi
        ;;
    
    status)
        print_info "Container status:"
        $DOCKER_COMPOSE ps
        ;;
    
    shell)
        print_info "Opening shell in backend container..."
        $DOCKER_COMPOSE exec backend /bin/bash
        ;;
    
    *)
        echo "Usage: $0 {build|up|down|restart|logs|rebuild|clean|status|shell} [--tag|-t TAG]"
        echo ""
        echo "Commands:"
        echo "  build [TAG] | build [--tag|-t TAG]"
        echo "              - Build Docker images (optionally tag with TAG)"
        echo "  up       - Start containers"
        echo "  down     - Stop containers"
        echo "  restart  - Restart containers"
        echo "  logs     - Show container logs"
        echo "  rebuild [TAG] | rebuild [--tag|-t TAG]"
        echo "              - Rebuild containers from scratch (optionally tag with TAG)"
        echo "  clean    - Remove all containers, volumes, and images"
        echo "  status   - Show container status"
        echo "  shell    - Open shell in backend container"
        echo ""
        echo "Examples:"
        echo "  $0 build                    # Build without tag"
        echo "  $0 build v1.0.0             # Build and tag as v1.0.0"
        echo "  $0 build --tag latest       # Build and tag as latest"
        echo "  $0 rebuild -t v2.0.0        # Rebuild and tag as v2.0.0"
        exit 1
        ;;
esac
