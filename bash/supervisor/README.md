# Supervisor Management Scripts

Dynamic scripts for managing Post Nanga Apps API across different environments.

## 🚀 Scripts Overview

### 1. `restart.sh` - Simple Service Restart
Restarts the supervisor service with port conflict handling.

### 2. `rerun.sh` - Full Redeployment
Pulls latest code and restarts the service.

### 3. `check-port.sh` - Port Management Utility
Checks, kills, or shows status for environment-specific ports.

## 🌍 Environment Support

| Environment | Service Name | Port | Git Branch | Project Path |
|-------------|--------------|------|------------|--------------|
| **dev** | `dev_transco_apps_api` | 4518 | `dev` | `/var/www/APPS/DEV/dev_transco_apps_api` |
| **prod** | `prod_transco_apps_api` | 8000 | `main` | `/var/www/APPS/PROD/prod_transco_apps_api` |
| **staging** | `staging_transco_apps_api` | 4519 | `staging` | `/var/www/APPS/STAGING/staging_transco_apps_api` |
| **local** | `local_transco_apps_api` | 4516 | `dev` | `/var/www/APPS/LOCAL/local_transco_apps_api` |

## 📋 Usage Examples

### Restart Service
```bash
# Development (default)
./restart.sh
./restart.sh dev

# Production
./restart.sh prod

# Staging
./restart.sh staging

# Local
./restart.sh local
```

### Full Redeployment
```bash
# Development (default)
./rerun.sh
./rerun.sh dev

# Production
./rerun.sh prod

# Staging
./rerun.sh staging
```

### Port Management
```bash
# Check port usage
./check-port.sh check dev
./check-port.sh check prod

# Kill processes using port
./check-port.sh kill dev
./check-port.sh kill prod

# Show supervisor status
./check-port.sh status dev
./check-port.sh status prod
```

## 🛡️ Port Conflict Handling

All scripts automatically handle:
- ✅ Detection of processes using the target port
- ✅ Graceful termination (SIGTERM)
- ✅ Force kill if needed (SIGKILL)
- ✅ Verification of port availability
- ✅ Post-restart port binding confirmation

## 📁 File Structure

```
bash/supervisor/
├── restart.sh      # Simple restart with port handling
├── rerun.sh        # Full redeployment with git pull
├── check-port.sh   # Port management utility
└── README.md       # This documentation
```

## 🔧 Configuration Files

Each environment requires its own supervisor configuration:
- `/etc/supervisor/conf.d/dev_transco_apps_api.conf`
- `/etc/supervisor/conf.d/prod_transco_apps_api.conf`
- `/etc/supervisor/conf.d/staging_transco_apps_api.conf`

## 📝 Log Files

Logs are environment-specific:
- **STDOUT**: `/var/log/{env}_transco_apps_api.out.log`
- **STDERR**: `/var/log/{env}_transco_apps_api.err.log`

## 🚨 Error Handling

Scripts include comprehensive error handling for:
- Missing project directories
- Git operation failures
- Supervisor service not found
- Port conflicts
- Permission issues

## 💡 Tips

1. **Always check logs** if a service fails to start
2. **Use `check-port.sh`** to diagnose port conflicts
3. **Run `rerun.sh`** for deployments with code changes
4. **Use `restart.sh`** for simple service restarts
