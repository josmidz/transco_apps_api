# 🚀 GitHub Webhook Deployment - Passwordless Setup

Complete guide to set up passwordless deployment via GitHub webhooks.

---

## 🎯 Architecture

```
GitHub Push → Webhook (transco_admin) → rerun.sh → sudo supervisorctl (no password!) → Supervisor
```

**Key Points:**
- Webhook runs as `transco_admin` (supervisor service owner)
- Only needs passwordless sudo for supervisorctl commands
- Simple and secure!

---

## ⚡ Quick Setup (1 Minute!)

### One-Command Installation

```bash
# 1. Navigate to project
cd /var/www/APPS/DEV/dev_transco_apps_api/bash/supervisor

# 2. Make installer executable
chmod +x install-passwordless.sh

# 3. Run installer (ONE COMMAND!)
sudo ./install-passwordless.sh

# 4. Test it!
sudo supervisorctl status dev_transco_apps_api
# Should run WITHOUT password! ✅
```

---

## 📋 Manual Installation (If Preferred)

If you prefer to install manually instead of using the installer:

```bash
# Navigate to project
cd /var/www/APPS/DEV/dev_transco_apps_api/bash/supervisor

# Install sudoers file
sudo cp sudoers-transco-webhook /etc/sudoers.d/transco-webhook

# Set correct permissions (IMPORTANT!)
sudo chmod 0440 /etc/sudoers.d/transco-webhook

# Verify syntax (MUST show "parsed OK")
sudo visudo -c -f /etc/sudoers.d/transco-webhook
```

---

## ✅ Testing

### Test 1: Passwordless Supervisor Commands

```bash
# Should run without asking for password
sudo supervisorctl status dev_transco_apps_api
sudo supervisorctl restart dev_transco_apps_api
```

### Test 2: Full Deployment Script

```bash
# Test full deployment
./rerun.sh dev
```

### Test 3: Webhook Endpoint

```bash
# Trigger webhook manually (update port if needed)
curl -X POST http://localhost:5518/webhook/deploy \
  -H "Content-Type: application/json" \
  -H "X-Hub-Signature-256: sha256=test" \
  -H "X-GitHub-Event: push" \
  -d '{
    "ref": "refs/heads/dev",
    "after": "abc123"
  }'
```

---

## 📋 What Gets Installed

### File: `/etc/sudoers.d/transco-webhook`

Allows `transco_admin` to run supervisor commands without password:

```
transco_admin → sudo supervisorctl restart → dev_transco_apps_api ✅ (no password!)
```

**Allowed commands:**
- ✅ `supervisorctl restart dev_transco_apps_api`
- ✅ `supervisorctl restart prod_transco_apps_api`
- ✅ `supervisorctl start/stop/status` for transco services
- ✅ `supervisorctl reread/update` for config changes

---

## 🔐 Security

✅ **Secure because:**
1. Only specific supervisorctl commands allowed
2. Only for transco services (dev_transco_apps_api, prod_transco_apps_api)
3. Cannot run arbitrary sudo commands
4. All actions are logged in `/var/log/auth.log`
5. File permissions are 0440 (read-only)

---

## 🐛 Troubleshooting

### "sudo: a password is required"

**Problem:** Sudoers not configured correctly

**Solution:**
```bash
# Check sudoers files exist
ls -la /etc/sudoers.d/

# Check permissions (must be 0440)
ls -l /etc/sudoers.d/transco-webhook

# Verify syntax
sudo visudo -c
```

### "sudo: unable to resolve host"

**Problem:** Hostname not in /etc/hosts

**Solution:**
```bash
# Add to /etc/hosts
echo "127.0.0.1 $(hostname)" | sudo tee -a /etc/hosts
```

### Webhook returns 500 error

**Problem:** Script not found or permission denied

**Solution:**
```bash
# Check script exists
ls -la /var/www/APPS/DEV/dev_transco_apps_api/bash/supervisor/rerun.sh

# Make executable
chmod +x /var/www/APPS/DEV/dev_transco_apps_api/bash/supervisor/rerun.sh

# Check ownership
ls -la /var/www/APPS/DEV/dev_transco_apps_api/bash/supervisor/
```

---

## 📝 Deployment Flow

1. **GitHub Push** → Triggers webhook
2. **Webhook receives** → Validates signature (runs as transco_admin)
3. **Webhook runs** → `rerun.sh dev`
4. **rerun.sh pulls** → Latest code from git
5. **rerun.sh restarts** → `sudo supervisorctl restart dev_transco_apps_api` (no password!)
6. **Supervisor restarts** → Service with new code
7. **Seed script runs** → `nohup run.seed-all.sh dev` (background, optional)

All without any password prompts! 🎉

### Seed Script Details

After successful deployment, the webhook automatically runs the seed script in the background:

```bash
cd /var/www/APPS/DEV/dev_transco_apps_api/bash/seeds
nohup ./run.seed-all.sh dev > seedall_20251120_1430.log 2>&1 &
```

**Features:**
- ✅ Runs in background (doesn't block deployment)
- ✅ Dynamic log file with timestamp: `seedall_YYYYMMDD_HHMM.log`
- ✅ Environment-aware (dev/prod)
- ✅ Deployment succeeds even if seed script is missing
- ✅ Separate PID tracking for monitoring

---

## ✅ Verification Checklist

- [ ] Sudoers file installed in `/etc/sudoers.d/transco-webhook`
- [ ] Sudoers file has 0440 permissions
- [ ] `sudo visudo -c` shows "parsed OK"
- [ ] `sudo supervisorctl status` runs without password
- [ ] `./rerun.sh dev` runs without password
- [ ] Webhook endpoint returns 200
- [ ] Deployment logs show success

---

## 🔄 For Production Server

Copy the same setup to production:

```bash
# On production server
cd /var/www/APPS/PROD/prod_transco_apps_api/bash/supervisor

# Option 1: Use installer (recommended)
chmod +x install-passwordless.sh
sudo ./install-passwordless.sh

# Option 2: Manual installation
sudo cp sudoers-transco-webhook /etc/sudoers.d/transco-webhook
sudo chmod 0440 /etc/sudoers.d/transco-webhook
sudo visudo -c -f /etc/sudoers.d/transco-webhook

# Test
sudo supervisorctl status prod_transco_apps_api  # Should work without password!
./rerun.sh prod
```

Done! 🚀

---

## 📝 Summary

| Step | Command | Time |
|------|---------|------|
| 1. Navigate | `cd /var/www/APPS/DEV/dev_transco_apps_api/bash/supervisor` | 5s |
| 2. Make executable | `chmod +x install-passwordless.sh` | 2s |
| 3. Install | `sudo ./install-passwordless.sh` | 10s |
| 4. Test | `sudo supervisorctl status dev_transco_apps_api` | 2s |
| **Total** | | **~20 seconds** ⚡ |

Your deployment is now **fully automated and passwordless**! 🎉

