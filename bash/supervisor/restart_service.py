#!/usr/bin/env python3
"""
Reusable Supervisor Service Restart Script
No sudo required - uses Supervisor's XML-RPC API

Usage:
    python restart_service.py <service_name>
    python restart_service.py transco_api_dev
    python restart_service.py transco_api_prod
"""

import sys
import xmlrpc.client
from typing import Optional

# Supervisor Configuration
SUPERVISOR_URL = "http://127.0.0.1:9001/RPC2"
SUPERVISOR_USER = "admin"
SUPERVISOR_PASS = "your_secure_password_here"  # Change this!


def restart_service(service_name: str) -> bool:
    """
    Restart a supervisor service using XML-RPC API
    
    Args:
        service_name: Name of the supervisor service to restart
        
    Returns:
        bool: True if successful, False otherwise
    """
    try:
        # Connect to supervisor
        server = xmlrpc.client.ServerProxy(
            f"http://{SUPERVISOR_USER}:{SUPERVISOR_PASS}@127.0.0.1:9001/RPC2"
        )
        
        print(f"🔄 Restarting service: {service_name}")
        
        # Get current status
        try:
            info = server.supervisor.getProcessInfo(service_name)
            print(f"📊 Current status: {info['statename']}")
        except xmlrpc.client.Fault as e:
            print(f"❌ Service not found: {service_name}")
            return False
        
        # Stop the service
        print(f"⏸️  Stopping {service_name}...")
        try:
            server.supervisor.stopProcess(service_name)
            print(f"✅ Stopped successfully")
        except xmlrpc.client.Fault as e:
            if "NOT_RUNNING" in str(e):
                print(f"ℹ️  Service was already stopped")
            else:
                print(f"⚠️  Stop warning: {e}")
        
        # Start the service
        print(f"▶️  Starting {service_name}...")
        server.supervisor.startProcess(service_name)
        print(f"✅ Started successfully")
        
        # Verify status
        info = server.supervisor.getProcessInfo(service_name)
        print(f"📊 New status: {info['statename']}")
        
        if info['statename'] == 'RUNNING':
            print(f"✅ Service {service_name} is now running!")
            return True
        else:
            print(f"⚠️  Service {service_name} status: {info['statename']}")
            return False
            
    except xmlrpc.client.ProtocolError as e:
        print(f"❌ Connection error: {e}")
        print(f"💡 Make sure Supervisor HTTP server is enabled in supervisord.conf")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def get_service_status(service_name: str) -> Optional[dict]:
    """Get status of a supervisor service"""
    try:
        server = xmlrpc.client.ServerProxy(
            f"http://{SUPERVISOR_USER}:{SUPERVISOR_PASS}@127.0.0.1:9001/RPC2"
        )
        info = server.supervisor.getProcessInfo(service_name)
        return info
    except Exception as e:
        print(f"❌ Error getting status: {e}")
        return None


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("❌ Usage: python restart_service.py <service_name>")
        print("📝 Example: python restart_service.py transco_api_dev")
        sys.exit(1)
    
    service_name = sys.argv[1]
    success = restart_service(service_name)
    
    sys.exit(0 if success else 1)

