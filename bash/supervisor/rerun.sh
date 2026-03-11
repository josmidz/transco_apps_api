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
    echo -e "  $0 dev     - Rerun development environment"
    echo -e "  $0 prod    - Rerun production environment"
    echo -e "  $0 staging - Rerun staging environment"
    echo -e "${YELLOW}Default: dev${NC}"
}

# Get environment from command line argument (default: dev)
ENVIRONMENT="${1:-dev}"

# Validate environment
case "$ENVIRONMENT" in
    "dev"|"development")
        ENVIRONMENT="dev"
        GIT_BRANCH="dev"
        ;;
    "prod"|"production")
        ENVIRONMENT="prod"
        GIT_BRANCH="main"
        ;;
    "staging"|"stage")
        ENVIRONMENT="staging"
        GIT_BRANCH="staging"
        ;;
    "local")
        ENVIRONMENT="local"
        GIT_BRANCH="dev"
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
PROJECT_DIR="/var/www/APPS/${ENVIRONMENT^^}/${ENVIRONMENT}_transco_apps_api"
SUPERVISOR_CONF="/etc/supervisor/conf.d/${ENVIRONMENT}_transco_apps_api.conf"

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

echo -e "${BLUE}🚀 Rerunning ${APP_NAME} (${ENVIRONMENT} environment) with fresh code...${NC}"
echo -e "${YELLOW}📋 Configuration:${NC}"
echo -e "  Environment: ${ENVIRONMENT}"
echo -e "  Service: ${APP_NAME}"
echo -e "  Port: ${APP_PORT}"
echo -e "  Project Dir: ${PROJECT_DIR}"
echo -e "  Git Branch: ${GIT_BRANCH}"
echo -e "  Supervisor Config: ${SUPERVISOR_CONF}"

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

# Step 1: Navigate to project directory
echo -e "${YELLOW}📁 Navigating to project directory...${NC}"
if [ ! -d "$PROJECT_DIR" ]; then
    echo -e "${RED}❌ Project directory not found: $PROJECT_DIR${NC}"
    exit 1
fi

cd "$PROJECT_DIR" || {
    echo -e "${RED}❌ Failed to navigate to project directory${NC}"
    exit 1
}

echo -e "${GREEN}✅ Current directory: $(pwd)${NC}"

# Step 2: Clean and reset git repository
echo -e "${YELLOW}🧹 Cleaning git repository...${NC}"
git clean -fd

echo -e "${YELLOW}🔄 Resetting to HEAD...${NC}"
git reset --hard

echo -e "${YELLOW}📥 Pulling latest changes from origin/${GIT_BRANCH}...${NC}"
git pull origin "$GIT_BRANCH"

echo -e "${GREEN}✅ Git operations completed${NC}"

# Step 3: Check and clean up port conflicts
check_and_kill_port "$APP_PORT"

# Step 4: Restart service using passwordless sudo
echo -e "${YELLOW}🔄 Restarting supervisor service (passwordless sudo)...${NC}"

# Check if service exists and get status
if sudo supervisorctl status "$APP_NAME" >/dev/null 2>&1; then
    SERVICE_STATUS=$(sudo supervisorctl status "$APP_NAME" | awk '{print $2}')
    echo -e "${BLUE}📊 Current service status: $SERVICE_STATUS${NC}"

    if [[ "$SERVICE_STATUS" == "RUNNING" ]]; then
        echo -e "${BLUE}🔄 Service is running, restarting...${NC}"
        sudo supervisorctl restart "$APP_NAME"
    else
        echo -e "${BLUE}▶️ Service is not running, starting...${NC}"
        sudo supervisorctl start "$APP_NAME"
    fi
else
    echo -e "${YELLOW}⚠️ Supervisor service not found, attempting to start...${NC}"

    if [ -f "$SUPERVISOR_CONF" ]; then
        echo -e "${BLUE}📄 Config file found, reloading supervisor...${NC}"
        sudo supervisorctl reread
        sudo supervisorctl update
        sudo supervisorctl start "$APP_NAME"
    else
        echo -e "${RED}❌ Supervisor config file not found: $SUPERVISOR_CONF${NC}"
        echo -e "${YELLOW}💡 Please ensure the supervisor configuration is properly installed${NC}"
        exit 1
    fi
fi

echo -e "${GREEN}✅ Service restart command completed${NC}"

# Step 5: Wait and check final status
echo -e "${YELLOW}⏳ Waiting for service to stabilize...${NC}"
sleep 5

echo -e "${GREEN}✅ Rerun completed!${NC}"
echo -e "${YELLOW}📋 Final status:${NC}"

# Try Python method first, fallback to sudo
if ! python3 "$SCRIPT_DIR/restart_service.py" "$APP_NAME" status 2>/dev/null; then
    sudo supervisorctl status "$APP_NAME"
fi

# Step 6: Verify the service is actually listening on the port
echo -e "${YELLOW}🔍 Verifying service is listening on port ${APP_PORT}...${NC}"
sleep 2
if lsof -i:${APP_PORT} >/dev/null 2>&1; then
    echo -e "${GREEN}✅ Service is successfully listening on port ${APP_PORT}${NC}"
    lsof -i:${APP_PORT}
else
    echo -e "${RED}❌ Warning: Service may not be listening on port ${APP_PORT}${NC}"
    echo -e "${YELLOW}📝 Check the error logs for details${NC}"
fi

# Step 7: Show recent logs
echo -e "${YELLOW}📝 Recent logs (last 10 lines):${NC}"
echo -e "${BLUE}--- STDOUT ---${NC}"
sudo tail -n 10 /var/log/${ENVIRONMENT}_transco_apps_api.out.log 2>/dev/null || echo "No stdout logs found"

echo -e "${BLUE}--- STDERR ---${NC}"
sudo tail -n 10 /var/log/${ENVIRONMENT}_transco_apps_api.err.log 2>/dev/null || echo "No stderr logs found"

echo -e "${GREEN}🎉 ${APP_NAME} rerun completed successfully!${NC}"
