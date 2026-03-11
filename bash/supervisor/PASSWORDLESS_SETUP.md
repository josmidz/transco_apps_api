# 🔓 Passwordless Supervisor Restart - Setup Guide

## ✅ Copy-Paste Solution (No VPS File Editing Needed!)

This guide shows you how to enable **passwordless supervisor restarts** using Supervisor's built-in XML-RPC API.

---

## 🎯 Benefits

- ✅ **No sudo password required**
- ✅ **Reusable across servers** - Just copy config
- ✅ **Secure** - API only accessible from localhost
- ✅ **Automatic fallback** - Falls back to sudo if needed
- ✅ **Works with webhooks** - Perfect for CI/CD

---

## 📋 One-Time Setup (5 Minutes)

### Step 1: Enable Supervisor HTTP API

Edit `/etc/supervisor/supervisord.conf`:

```bash
sudo nano /etc/supervisor/supervisord.conf
```

Add these lines (or update if they exist):

```ini
[inet_http_server]
port=127.0.0.1:9001
username=admin
password=transco_secure_2024

[rpcinterface:supervisor]
supervisor.rpcinterface_factory = supervisor.rpcinterface:make_main_rpcinterface
```

**Important:** Change `transco_secure_2024` to your own secure password!

### Step 2: Restart Supervisor

```bash
sudo systemctl restart supervisor
```

### Step 3: Verify API is Working

```bash
# Should show supervisor processes
curl -u admin:transco_secure_2024 http://127.0.0.1:9001/RPC2
```

### Step 4: Update Python Helper Password

Edit `restart_service.py` line 17:

```python
SUPERVISOR_PASS = "transco_secure_2024"  # Match password from Step 1
```

### Step 5: Test It!

```bash
# Test restart without sudo
python3 restart_service.py dev_transco_apps_api

# Should see:
# 🔄 Restarting service: dev_transco_apps_api
# ✅ Service dev_transco_apps_api is now running!
```

---

## 🚀 Usage

### Deploy with Latest Code (No Password!)

```bash
./rerun.sh dev     # Deploy dev
./rerun.sh prod    # Deploy prod
```

### Restart Service Only

```bash
python3 restart_service.py dev_transco_apps_api
python3 restart_service.py prod_transco_apps_api
```

---

## 🔐 Security

1. **Localhost only** - API only accessible from 127.0.0.1
2. **Password protected** - Requires authentication
3. **No password in logs** - Password not exposed in process list
4. **Audit trail** - All actions logged by supervisor

---

## 🐛 Troubleshooting

### "Connection error"

**Problem:** Supervisor HTTP API not enabled

**Solution:**
```bash
# Check if supervisor is listening
sudo netstat -tlnp | grep 9001

# If nothing, check supervisord.conf has [inet_http_server] section
# Then restart: sudo systemctl restart supervisor
```

### "Authentication failed"

**Problem:** Password mismatch

**Solution:**
- Check password in `/etc/supervisor/supervisord.conf`
- Check password in `restart_service.py` line 17
- They must match exactly!

### Still asks for sudo password

**Problem:** Python method failed, using fallback

**Solution:**
1. Test Python script directly: `python3 restart_service.py dev_transco_apps_api`
2. Check error message
3. Fix the issue (usually password or API not enabled)

---

## 📦 Copy to New Server

To deploy to a new server:

1. Copy `restart_service.py` to new server
2. Follow Steps 1-4 above
3. Done! No other changes needed

---

## 🎉 That's It!

Your deployment scripts now work **without sudo password**!

The webhook will automatically use this method when deploying from GitHub.

