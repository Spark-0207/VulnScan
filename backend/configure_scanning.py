"""
Quick Configuration Script for External Scanning
Run this to easily set up authorized domains
"""

import os
import sys

def configure_external_scanning():
    print("=" * 70)
    print("🔧 WAPITI EXTERNAL SCANNING CONFIGURATION")
    print("=" * 70)
    print()
    print("⚠️  LEGAL WARNING: Only scan websites you own or have written")
    print("    authorization to test. Unauthorized scanning is illegal!")
    print()
    
    # Ask if user wants to enable external scanning
    print("Do you want to enable external scanning? (yes/no)")
    enable = input("> ").strip().lower()
    
    if enable != 'yes':
        print("\n✅ External scanning remains disabled (localhost only)")
        return
    
    # Collect domains
    print("\n📝 Enter domains you want to authorize (one per line)")
    print("   Press Enter on empty line when done")
    print("   Examples: mywebsite.com, staging.mysite.com")
    print()
    
    domains = []
    while True:
        domain = input("Domain > ").strip()
        if not domain:
            break
        if domain not in ["localhost", "127.0.0.1"]:
            domains.append(domain)
    
    if not domains:
        print("\n⚠️  No domains entered. Configuration cancelled.")
        return
    
    # Generate configuration
    print("\n" + "=" * 70)
    print("📄 GENERATED CONFIGURATION")
    print("=" * 70)
    print()
    print("Copy this to backend/scan_config.py:")
    print()
    print("-" * 70)
    
    config = f'''"""
Scan Authorization Configuration
Generated on: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
"""

ENABLE_EXTERNAL_SCANNING = True

AUTHORIZED_DOMAINS = [
    "localhost",
    "127.0.0.1",
'''
    
    for domain in domains:
        config += f'    "{domain}",\n'
    
    config += ''']

SCAN_AUTHORIZATIONS = {
'''
    
    for domain in domains:
        config += f'''    "{domain}": {{
        "owner": "YOUR_NAME_HERE",
        "authorization_date": "{datetime.now().strftime("%Y-%m-%d")}",
        "purpose": "Security vulnerability assessment",
        "notes": "DOCUMENT YOUR AUTHORIZATION HERE",
    }},
'''
    
    config += '''}

def is_scan_authorized(domain: str) -> tuple[bool, str]:
    if domain in ["localhost", "127.0.0.1"]:
        return True, "Localhost scanning is always allowed"
    if not ENABLE_EXTERNAL_SCANNING:
        return False, "External scanning is disabled"
    if domain in AUTHORIZED_DOMAINS:
        return True, f"Domain '{domain}' is authorized"
    for auth_domain in AUTHORIZED_DOMAINS:
        if domain.endswith(f".{{auth_domain}}"):
            return True, f"Subdomain of authorized domain: {{auth_domain}}"
    return False, f"Domain '{{domain}}' is not authorized"

def get_authorization_info(domain: str) -> dict:
    return SCAN_AUTHORIZATIONS.get(domain, {})
'''
    
    print(config)
    print("-" * 70)
    print()
    
    # Ask if user wants to save
    print("Save this configuration to scan_config.py? (yes/no)")
    save = input("> ").strip().lower()
    
    if save == 'yes':
        with open('scan_config.py', 'w') as f:
            f.write(config)
        print("\n✅ Configuration saved to scan_config.py")
        print("⚠️  Remember to:")
        print("   1. Edit the SCAN_AUTHORIZATIONS to document your authorization")
        print("   2. Restart Flask server: python app.py")
        print("   3. Only scan sites you own or have permission to test")
    else:
        print("\n📋 Configuration not saved. Copy manually if needed.")
    
    print()
    print("=" * 70)
    print("🚀 Setup complete! Restart Flask to apply changes.")
    print("=" * 70)

if __name__ == "__main__":
    from datetime import datetime
    try:
        configure_external_scanning()
    except KeyboardInterrupt:
        print("\n\n❌ Configuration cancelled by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        sys.exit(1)
