#!/bin/bash

# Passwordless Supervisor Setup Installer
# This script installs the sudoers configuration for passwordless deployment

set -e

echo "========================================="
echo "🔓 Passwordless Supervisor Setup"
echo "========================================="
echo ""

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Check if running as root or with sudo
if [ "$EUID" -ne 0 ]; then 
    echo "❌ This script must be run with sudo"
    echo "Usage: sudo ./install-passwordless.sh"
    exit 1
fi

# Check if sudoers file exists
if [ ! -f "$SCRIPT_DIR/sudoers-transco-webhook" ]; then
    echo "❌ sudoers-transco-webhook file not found in $SCRIPT_DIR"
    exit 1
fi

echo "📋 Installing sudoers configuration..."
echo ""

# Copy sudoers file
cp "$SCRIPT_DIR/sudoers-transco-webhook" /etc/sudoers.d/transco-webhook
echo "✅ Copied to /etc/sudoers.d/transco-webhook"

# Set correct permissions
chmod 0440 /etc/sudoers.d/transco-webhook
echo "✅ Set permissions to 0440"

# Verify syntax
echo ""
echo "🔍 Verifying sudoers syntax..."
if visudo -c -f /etc/sudoers.d/transco-webhook; then
    echo "✅ Sudoers syntax is valid!"
else
    echo "❌ Sudoers syntax error! Removing file..."
    rm /etc/sudoers.d/transco-webhook
    exit 1
fi

echo ""
echo "========================================="
echo "✅ Installation Complete!"
echo "========================================="
echo ""
echo "📝 Next steps:"
echo "1. Test passwordless sudo:"
echo "   sudo supervisorctl status dev_transco_apps_api"
echo ""
echo "2. Test deployment:"
echo "   ./rerun.sh dev"
echo ""
echo "3. Test webhook:"
echo "   Push to GitHub and watch it deploy!"
echo ""
echo "========================================="

