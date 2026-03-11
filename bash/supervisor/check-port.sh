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
    echo -e "${BLUE}Usage: $0 [COMMAND] [ENVIRONMENT]${NC}"
    echo -e "${YELLOW}Commands:${NC}"
    echo -e "  check  - Check what's using the port"
    echo -e "  kill   - Kill processes using the port"
    echo -e "  status - Show supervisor service status"
    echo -e "  help   - Show this help message"
    echo -e "${YELLOW}Environments:${NC}"
    echo -e "  dev, prod, staging, local (default: dev)"
    echo -e "${YELLOW}Examples:${NC}"
    echo -e "  $0 check dev     - Check dev environment port"
    echo -e "  $0 kill prod     - Kill processes on prod port"
    echo -e "  $0 status staging - Show staging service status"
}

# Get command and environment from arguments
COMMAND="${1:-check}"
ENVIRONMENT="${2:-dev}"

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
    *)
        if [[ "$COMMAND" != "help" && "$COMMAND" != "-h" && "$COMMAND" != "--help" ]]; then
            echo -e "${RED}❌ Unknown environment: $ENVIRONMENT${NC}"
            show_usage
            exit 1
        fi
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

# Function to check port usage
check_port() {
    echo -e "${BLUE}🔍 Checking port ${APP_PORT} usage (${ENVIRONMENT} environment)...${NC}"
    
    local pids=$(lsof -ti:${APP_PORT} 2>/dev/null || true)
    
    if [ -n "$pids" ]; then
        echo -e "${YELLOW}⚠️ Port ${APP_PORT} is in use:${NC}"
        lsof -i:${APP_PORT} 2>/dev/null || true
        echo -e "${BLUE}Process details:${NC}"
        for pid in $pids; do
            ps -p $pid -o pid,ppid,user,command 2>/dev/null || true
        done
    else
        echo -e "${GREEN}✅ Port ${APP_PORT} is available${NC}"
    fi
}

# Function to kill processes using the port
kill_port_processes() {
    echo -e "${YELLOW}🔪 Killing processes using port ${APP_PORT} (${ENVIRONMENT} environment)...${NC}"
    
    local pids=$(lsof -ti:${APP_PORT} 2>/dev/null || true)
    
    if [ -n "$pids" ]; then
        echo -e "${YELLOW}Found processes to kill:${NC}"
        for pid in $pids; do
            echo -e "${BLUE}  PID: $pid${NC}"
            ps -p $pid -o pid,user,command 2>/dev/null || true
        done
        
        # Graceful termination first
        for pid in $pids; do
            echo -e "${YELLOW}Sending TERM signal to PID: $pid${NC}"
            kill -TERM $pid 2>/dev/null || true
        done
        
        # Wait for graceful shutdown
        sleep 3
        
        # Check if any processes are still running
        local remaining_pids=$(lsof -ti:${APP_PORT} 2>/dev/null || true)
        if [ -n "$remaining_pids" ]; then
            echo -e "${RED}💀 Force killing remaining processes...${NC}"
            for pid in $remaining_pids; do
                echo -e "${RED}Force killing PID: $pid${NC}"
                kill -KILL $pid 2>/dev/null || true
            done
        fi
        
        echo -e "${GREEN}✅ All processes using port ${APP_PORT} have been terminated${NC}"
    else
        echo -e "${GREEN}✅ No processes found using port ${APP_PORT}${NC}"
    fi
}

# Function to show supervisor status
show_supervisor_status() {
    echo -e "${BLUE}📋 Supervisor service status (${ENVIRONMENT} environment):${NC}"
    if sudo supervisorctl status "$APP_NAME" >/dev/null 2>&1; then
        sudo supervisorctl status "$APP_NAME"
    else
        echo -e "${RED}❌ Service '${APP_NAME}' not found in supervisor${NC}"
        echo -e "${YELLOW}Available services:${NC}"
        sudo supervisorctl status
    fi
}

# Main script logic
case "${1:-check}" in
    "check")
        check_port
        ;;
    "kill")
        kill_port_processes
        ;;
    "status")
        show_supervisor_status
        ;;
    "help"|"-h"|"--help")
        show_usage
        ;;
    *)
        echo -e "${RED}❌ Unknown command: $1${NC}"
        show_usage
        exit 1
        ;;
esac
