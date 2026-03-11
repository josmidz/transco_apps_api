# bash/seeds/run.seed-all.sh
#!/bin/bash
# Exit on error
set -e

# Function to display usage information
show_help() {
    echo "Usage: ./run.seed-all.sh [environment]"
    echo ""
    echo "Runs all seed scripts for the specified environment."
    echo ""
    echo "Environments:"
    echo "  dev       - Development environment (default)"
    echo "  prod      - Production environment"
    echo "  local     - Local environment"
    echo "  stage     - Staging environment"
    echo "  test      - Testing environment"
    echo ""
    echo "Examples:"
    echo "  ./run.seed-all.sh dev     # Run all seeds for development environment"
    echo "  ./run.seed-all.sh prod    # Run all seeds for production environment"
    echo "  ./run.seed-all.sh local   # Run all seeds for local environment"
    echo "  ./run.seed-all.sh stage   # Run all seeds for staging environment"
    echo "  ./run.seed-all.sh test    # Run all seeds for testing environment"
}

# Get the environment from the command line argument
ENV=${1:-dev}

# Validate the environment
case "$ENV" in
    "dev"|"development"|"prod"|"production"|"local"|"stage"|"staging"|"test"|"testing")
        # Valid environment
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

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Run the database seed script
echo "Step 1: Running database seed script for $ENV environment..."
$SCRIPT_DIR/run.seed.sh $ENV

# Check the exit status
if [ $? -ne 0 ]; then
    echo "Database seed failed for $ENV environment. Aborting."
    exit 1
fi

# Run the application seed script
echo "Step 2: Running application seed script for $ENV environment..."
$SCRIPT_DIR/run.apps-seed.sh $ENV

# Check the exit status
if [ $? -ne 0 ]; then
    echo "Application seed failed for $ENV environment."
    exit 1
fi

# Run the core seed script
echo "Step 3: Running core seed script for $ENV environment..."
$SCRIPT_DIR/run.core-seed.sh $ENV

# Check the exit status
if [ $? -ne 0 ]; then
    echo "Core seed failed for $ENV environment."
    exit 1
fi

# Check the exit status
if [ $? -ne 0 ]; then
    echo "Core seed failed for $ENV environment."
    exit 1
fi

# Run the specific seed script
echo "Step 4: Running specific seed script for $ENV environment..."
$SCRIPT_DIR/run.specific-seed.sh $ENV

# Check the exit status
if [ $? -ne 0 ]; then
    echo "Specific seed failed for $ENV environment."
    exit 1
fi


echo "All seed operations completed successfully for $ENV environment."
