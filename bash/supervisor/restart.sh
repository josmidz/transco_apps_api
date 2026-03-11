#!/bin/bash
set -eo pipefail

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to show usage
show_usage() {
    echo -e "${BLUE}Usage: $0 [ENVIRONMENT]${NC}"
    echo -e "${YELLOW}Examples:${NC}"
    echo -e "  $0 dev     - Restart development environment"
    echo -e "  $0 prod    - Restart production environment"
    echo -e "  $0 staging - Restart staging environment"
    echo -e "${YELLOW}Default: dev${NC}"
}

# Get environment from command line argument (default: dev)
ENVIRONMENT="${1:-dev}"

# Validate environment
case "$ENVIRONMENT" in
    "dev"|"development")
        ENVIRONMENT="dev"
        ;;
    "prod"|"production")
        ENVIRONMENT="prod"
        ;;
    "staging"|"stage")
        ENVIRONMENT="staging"
        ;;
    "local")
        ENVIRONMENT="local"
        ;;
    "help"|"-h"|"--help")
        show_usage
        exit 0
        ;;
    *)
        echo -e "${RED}❌ Unknown environment: $ENVIRONMENT${NC}"
        show_usage
        exit 1
        ;;
esac

# Dynamic configuration based on environment
APP_NAME="${ENVIRONMENT}_transco_apps_api"

# Set port based on environment
case "$ENVIRONMENT" in
    "dev")
        APP_PORT="5518"
        ;;
    "prod")
        APP_PORT="9000"
        ;;
    "staging")
        APP_PORT="5519"
        ;;
    "local")
        APP_PORT="5516"
        ;;
esac

echo -e "${BLUE}🔄 Restarting ${APP_NAME} (${ENVIRONMENT} environment)...${NC}"
echo -e "${YELLOW}📋 Configuration:${NC}"
echo -e "  Environment: ${ENVIRONMENT}"
echo -e "  Service: ${APP_NAME}"
echo -e "  Port: ${APP_PORT}"

# Function to check and kill processes using the port
check_and_kill_port() {
    local port=$1
    echo -e "${YELLOW}🔍 Checking if port ${port} is in use...${NC}"

    # Find processes using the port
    local pids=$(lsof -ti:${port} 2>/dev/null || true)

    if [ -n "$pids" ]; then
        echo -e "${YELLOW}⚠️ Found processes using port ${port}:${NC}"
        lsof -i:${port} 2>/dev/null || true

        echo -e "${YELLOW}🔪 Killing processes using port ${port}...${NC}"
        for pid in $pids; do
            echo -e "${BLUE}  Killing PID: $pid${NC}"
            kill -TERM $pid 2>/dev/null || true
        done

        # Wait a moment for graceful shutdown
        sleep 2

        # Force kill if still running
        local remaining_pids=$(lsof -ti:${port} 2>/dev/null || true)
        if [ -n "$remaining_pids" ]; then
            echo -e "${RED}💀 Force killing remaining processes...${NC}"
            for pid in $remaining_pids; do
                kill -KILL $pid 2>/dev/null || true
            done
        fi

        echo -e "${GREEN}✅ Port ${port} is now free${NC}"
    else
        echo -e "${GREEN}✅ Port ${port} is available${NC}"
    fi
}

# Step 1: Check and clean up port conflicts
check_and_kill_port "$APP_PORT"

# Step 2: Check if supervisor service exists and get its status
if sudo supervisorctl status "$APP_NAME" >/dev/null 2>&1; then
    echo -e "${YELLOW}📋 Current status:${NC}"
    sudo supervisorctl status "$APP_NAME"

    echo -e "${BLUE}🔄 Restarting supervisor service...${NC}"
    sudo supervisorctl restart "$APP_NAME"

    # Wait a moment for the service to start
    sleep 5

    echo -e "${GREEN}✅ Restart completed!${NC}"
    echo -e "${YELLOW}📋 New status:${NC}"
    sudo supervisorctl status "$APP_NAME"

    # Step 3: Verify the service is actually listening on the port
    echo -e "${YELLOW}🔍 Verifying service is listening on port ${APP_PORT}...${NC}"
    sleep 2
    if lsof -i:${APP_PORT} >/dev/null 2>&1; then
        echo -e "${GREEN}✅ Service is successfully listening on port ${APP_PORT}${NC}"
        lsof -i:${APP_PORT}
    else
        echo -e "${RED}❌ Warning: Service may not be listening on port ${APP_PORT}${NC}"
        echo -e "${YELLOW}📝 Check the error logs:${NC}"
        sudo tail -n 20 /var/log/${ENVIRONMENT}_transco_apps_api.err.log 2>/dev/null || echo "No error logs found"
    fi
else
    echo -e "${RED}❌ Supervisor service '${APP_NAME}' not found!${NC}"
    echo -e "${YELLOW}💡 Available services:${NC}"
    sudo supervisorctl status
    exit 1
fi

echo -e "${GREEN}🎉 ${APP_NAME} restart completed successfully!${NC}"
