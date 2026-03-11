#!/bin/bash
# pullme.sh - Script to pull latest code and restart the application
# Usage: ./pullme.sh [environment]

# Exit on error
set -e

# Get the directory of the script
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Navigate to the main project directory (two levels up from bash/pull)
PROJECT_DIR="$( cd "$SCRIPT_DIR/../.." && pwd )"
echo "Navigating to project directory: $PROJECT_DIR"
cd "$PROJECT_DIR" || { echo "Failed to navigate to project directory"; exit 1; }

# Activate the virtual environment
echo "Looking for virtual environment in: $PROJECT_DIR/.venv"
if [ -f .venv/bin/activate ]; then
  echo "Activating virtual environment..."
  source .venv/bin/activate
  echo "Virtual environment activated successfully."
else
  echo "Virtual environment not found at: $PROJECT_DIR/.venv"
  echo "Please create one with: cd $PROJECT_DIR && python3 -m venv .venv"
  exit 1
fi

# Create logs directory if it doesn't exist (in the script directory)
LOGS_DIR="$SCRIPT_DIR/logs"
echo "Creating logs directory if it doesn't exist: $LOGS_DIR"
mkdir -p "$LOGS_DIR"

# Function to display usage information
show_help() {
    echo "Usage: ./pullme.sh [environment]"
    echo ""
    echo "Pulls the latest code from GitHub and restarts the application."
    echo ""
    echo "Environments:"
    echo "  dev       - Development environment (default)"
    echo "  prod      - Production environment"
    echo "  local     - Local environment"
    echo "  stage     - Staging environment"
    echo "  test      - Testing environment"
    echo ""
    echo "Examples:"
    echo "  ./pullme.sh dev     # Pull and restart in development environment"
    echo "  ./pullme.sh prod    # Pull and restart in production environment"
}

# Get the environment from the command line argument
ENV=${1:-dev}

# Validate the environment
case "$ENV" in
    "dev"|"development")
        SERVICE_NAME="minfinance_api_dev"
        ENV_FILE=".env.development"
        ;;
    "prod"|"production")
        SERVICE_NAME="minfinance_api_prod"
        ENV_FILE=".env.production"
        ;;
    "local")
        SERVICE_NAME="minfinance_api_local"
        ENV_FILE=".env.local"
        ;;
    "stage"|"staging")
        SERVICE_NAME="minfinance_api_stage"
        ENV_FILE=".env.stage"
        ;;
    "test"|"testing")
        SERVICE_NAME="minfinance_api_test"
        ENV_FILE=".env.testing"
        ;;
    "help"|"-h"|"--help")
        show_help
        exit 0
        ;;
    *)
        echo "Error: Unknown environment '$ENV'"
        show_help
        exit 1
        ;;
esac

# Load environment variables from the appropriate .env file (in project root)
ENV_FILE_PATH="$PROJECT_DIR/$ENV_FILE"
if [ -f "$ENV_FILE_PATH" ]; then
    echo "Loading environment variables from $ENV_FILE_PATH..."
    set -a  # Automatically export all variables
    source "$ENV_FILE_PATH"
    set +a  # Stop automatically exporting
else
    echo "Warning: $ENV_FILE_PATH not found. Continuing without environment variables."
fi

# Function to check if GitHub key is available
check_github_key() {
    if [ -z "$GITHUB_KEY" ]; then
        echo "Warning: GITHUB_KEY environment variable is not set."
        echo "You may encounter authentication issues when pulling from GitHub."
        echo "Set it in your $ENV_FILE file or with: export GITHUB_KEY=github_pat_XXXXXX"
        echo ""
        echo "Continuing without authentication..."
        return 1
    fi
    return 0
}

# Function to authenticate git pull with GitHub token
authenticated_git_pull() {
    if check_github_key; then
        echo "Using GitHub token for authentication"
        
        # Get the remote URL
        REMOTE_URL=$(git remote get-url origin)
        
        # Extract REPO_PATH based on URL type
        if [[ $REMOTE_URL == https://* ]]; then
            # HTTPS URL format: https://github.com/owner/repo.git
            REPO_PATH=${REMOTE_URL#https://github.com/}
            REPO_PATH=${REPO_PATH%.git}
            AUTH_URL="https://token:$GITHUB_KEY@github.com/${REPO_PATH}.git"
        elif [[ $REMOTE_URL == git@* ]]; then
            # SSH URL format: git@github.com:owner/repo.git
            REPO_PATH=${REMOTE_URL#git@github.com:}
            REPO_PATH=${REPO_PATH%.git}
            AUTH_URL="https://token:$GITHUB_KEY@github.com/${REPO_PATH}.git"
        else
            echo "Error: Unknown remote URL format"
            exit 1
        fi
        
        echo "Using repository path: $REPO_PATH"
        
        # Temporarily set the authenticated URL and pull
        git -c remote.origin.url="$AUTH_URL" pull
    else
        # Fallback to regular pull
        git pull
    fi
}

# Set up log files
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
PULL_OUT_LOG="$LOGS_DIR/pullme_${ENV}_${TIMESTAMP}_out.log"
PULL_ERR_LOG="$LOGS_DIR/pullme_${ENV}_${TIMESTAMP}_err.log"

echo "Logs will be saved to:"
echo "  Output: $PULL_OUT_LOG"
echo "  Errors: $PULL_ERR_LOG"

# Step 1: Reset any local changes
echo "Step 1: Resetting local changes..."
git reset --hard > "$PULL_OUT_LOG" 2> "$PULL_ERR_LOG"
if [ $? -eq 0 ]; then
    echo "✅ Local changes reset successfully"
else
    echo "❌ Failed to reset local changes. Check $PULL_ERR_LOG for details."
    exit 1
fi

# Step 2: Pull latest code from GitHub using authenticated method
echo "Step 2: Pulling latest code from GitHub..."
authenticated_git_pull >> "$PULL_OUT_LOG" 2>> "$PULL_ERR_LOG"

if [ $? -eq 0 ]; then
    echo "✅ Latest code pulled successfully"
else
    echo "❌ Failed to pull latest code. Check $PULL_ERR_LOG for details."
    exit 1
fi

# Step 3: Restart the application
echo "Step 3: Restarting the application for $ENV environment..."
sudo supervisorctl restart $SERVICE_NAME >> "$PULL_OUT_LOG" 2>> "$PULL_ERR_LOG"

if [ $? -eq 0 ]; then
    echo "✅ Application restarted successfully"
else
    echo "❌ Failed to restart application. Check $PULL_ERR_LOG for details."
    exit 1
fi

echo ""
echo "✅ All steps completed successfully!"
echo "📋 Summary:"
echo "   - Environment: $ENV"
echo "   - Service: $SERVICE_NAME"
echo "   - Logs saved to: $LOGS_DIR"
echo "   - Output log: $PULL_OUT_LOG"
echo "   - Error log: $PULL_ERR_LOG"
