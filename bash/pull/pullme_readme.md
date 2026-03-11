# Pullme Script Documentation

## Overview

The `pullme.sh` script is a utility designed to simplify the process of updating the MinFinance API application by pulling the latest code from GitHub and restarting the application service. This script is particularly useful for deployment and maintenance operations across different environments.

## Features

- **Standardized directory navigation**: Automatically navigates to project root from any location
- **Virtual environment management**: Checks for and activates the virtual environment
- **Comprehensive logging**: Creates timestamped logs for all operations
- **Environment-specific configuration**: Loads variables from appropriate `.env` files
- **GitHub authentication**: Handles token-based authentication for private repositories
- **Git operations**: Resets local changes and pulls latest code
- **Service management**: Restarts application using supervisorctl
- **Error handling**: Detailed error reporting with log file references

## Usage

```bash
./pullme.sh [environment]
```

Where `[environment]` is one of the following:

| Environment | Aliases | Description |
|-------------|---------|-------------|
| dev         | development | Development environment (default) |
| prod        | production | Production environment |
| local       | - | Local environment |
| stage       | staging | Staging environment |
| test        | testing | Testing environment |

## Examples

```bash
# Pull and restart in development environment (default)
./pullme.sh dev

# Pull and restart in production environment
./pullme.sh prod

# Pull and restart in local environment
./pullme.sh local

# Pull and restart in staging environment
./pullme.sh stage

# Pull and restart in testing environment
./pullme.sh test

# Display help information
./pullme.sh help
```

## Process

The script performs the following steps:

1. **Directory setup**: Navigates to project root and activates virtual environment
2. **Logging setup**: Creates timestamped log files for output and errors
3. **Environment loading**: Loads variables from the appropriate `.env` file
4. **Reset local changes**: Resets any uncommitted changes in the local repository
   ```bash
   git reset --hard
   ```
5. **Pull latest code**: Pulls the latest code from GitHub with authentication
   ```bash
   authenticated_git_pull  # Uses GitHub token if available
   ```
6. **Restart application**: Restarts the application service using supervisorctl
   ```bash
   sudo supervisorctl restart $SERVICE_NAME
   ```

All operations are logged to timestamped files in the `bash/pull/logs/` directory.

## Environment Configuration

The script loads environment variables from the appropriate `.env` file in the project root based on the selected environment:

- Development: `$PROJECT_DIR/.env.development`
- Production: `$PROJECT_DIR/.env.production`
- Local: `$PROJECT_DIR/.env.local`
- Staging: `$PROJECT_DIR/.env.stage`
- Testing: `$PROJECT_DIR/.env.testing`

## Logging

The script creates detailed logs for all operations:

- **Output logs**: `bash/pull/logs/pullme_{ENV}_{TIMESTAMP}_out.log`
- **Error logs**: `bash/pull/logs/pullme_{ENV}_{TIMESTAMP}_err.log`

Where:
- `{ENV}` is the environment (dev, prod, local, stage, test)
- `{TIMESTAMP}` is in format `YYYYMMDD_HHMMSS`

Example: `pullme_dev_20240617_143022_out.log`

## GitHub Authentication

**Note: Current Implementation Issue**

The script checks for a `GITHUB_KEY` environment variable but doesn't properly use it for authentication. Even when the key is present in the environment file, the script will still prompt for GitHub credentials when pulling.

### Suggested Fix

The current implementation in lines 97-104 should be modified to actually use the GitHub token:

```bash
if check_github_key; then
    # Use GitHub token for authentication
    echo "Using GitHub token for authentication"
    git -c credential.helper= -c core.askPass= pull https://oauth2:${GITHUB_KEY}@github.com/username/repository.git
else
    # Pull without authentication
    git pull
fi
```

Replace `username/repository.git` with your actual repository details.

To set up GitHub authentication:
1. Create a GitHub Personal Access Token with appropriate permissions
2. Add it to your environment file as `GITHUB_KEY=github_pat_XXXXXX`

## Requirements

- **Git**: For repository operations
- **Python virtual environment**: Located at `$PROJECT_DIR/.venv`
- **Supervisor**: For restarting the application service
- **Sudo privileges**: For restarting the service
- **Environment files**: Appropriate `.env` file for the target environment

## Troubleshooting

If you encounter issues with the script:

1. **Virtual environment not found**: Ensure `.venv` exists in the project root
   ```bash
   cd /path/to/project && python3 -m venv .venv
   ```

2. **Environment file missing**: Check that the appropriate `.env` file exists in project root

3. **Permission denied**: Make sure the script is executable
   ```bash
   chmod +x bash/pull/pullme.sh
   ```

4. **GitHub authentication**: Ensure `GITHUB_KEY` is set in your environment file with proper permissions

5. **Supervisor errors**: Verify that the service name matches what's configured in supervisor

6. **Git errors**: Check repository configuration and access rights

7. **Check logs**: Review the generated log files for detailed error information
   ```bash
   tail -f bash/pull/logs/pullme_*_err.log
   ```

## Notes

- The script uses `set -e` to exit immediately if any command fails
- It requires sudo privileges to restart the application service
- Always ensure you have no important uncommitted changes before running this script, as it will discard them
