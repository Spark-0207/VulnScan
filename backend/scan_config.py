"""
Scan Authorization Configuration
Only add domains you have WRITTEN PERMISSION to scan

LEGAL WARNING: Scanning websites without authorization is illegal.
Only enable external scanning for:
1. Your own websites
2. Client sites with written authorization
3. Bug bounty programs (following their rules)
"""

# Set to True ONLY when you have legal authorization to scan external sites
ENABLE_EXTERNAL_SCANNING = True  # ✅ ENABLED - Only scan sites you own or have permission for!

# Authorized domains (add domains you OWN or have PERMISSION to scan)
AUTHORIZED_DOMAINS = [
    # Localhost (always allowed)
    "localhost",
    "127.0.0.1",
    
    # Testing/Practice domains (legal vulnerability testing sites)
    "testphp.vulnweb.com",  # Acunetix test site
    "testhtml5.vulnweb.com",  # Acunetix HTML5 test site
    "testasp.vulnweb.com",  # Acunetix ASP test site
    
    # Add YOUR own domains here:
    # "mywebsite.com",
    # "www.mywebsite.com",
    # "api.mywebsite.com",
    # "staging.mywebsite.com",
]

# Track authorization details (optional but recommended for compliance)
SCAN_AUTHORIZATIONS = {
    "testphp.vulnweb.com": {
        "owner": "Acunetix (Public test site)",
        "authorization_date": "2025-11-19",
        "purpose": "Legal vulnerability testing practice",
        "notes": "Publicly available test site for security scanning practice",
        "url": "http://www.acunetix.com/vulnerability-scanner/demo-website/",
    },
    "testhtml5.vulnweb.com": {
        "owner": "Acunetix (Public test site)",
        "authorization_date": "2025-11-19",
        "purpose": "Legal vulnerability testing practice",
        "notes": "Publicly available HTML5 test site for security scanning",
    },
    "testasp.vulnweb.com": {
        "owner": "Acunetix (Public test site)",
        "authorization_date": "2025-11-19",
        "purpose": "Legal vulnerability testing practice",
        "notes": "Publicly available ASP test site for security scanning",
    },
    # Add your own sites:
    # "mywebsite.com": {
    #     "owner": "Your Name / Company",
    #     "authorization_date": "2025-11-19",
    #     "purpose": "Security vulnerability assessment",
    #     "notes": "Personal website - full ownership",
    # },
}

def is_scan_authorized(domain: str) -> tuple[bool, str]:
    """
    Check if scanning is authorized for this domain
    Returns (is_authorized, reason_message)
    """
    # Always allow localhost
    if domain in ["localhost", "127.0.0.1"]:
        return True, "Localhost scanning is always allowed"
    
    # Check if external scanning is enabled
    if not ENABLE_EXTERNAL_SCANNING:
        return False, "External scanning is disabled. Set ENABLE_EXTERNAL_SCANNING=True in scan_config.py"
    
    # Check if domain is in authorized list
    if domain in AUTHORIZED_DOMAINS:
        auth_info = SCAN_AUTHORIZATIONS.get(domain, {})
        if auth_info:
            owner = auth_info.get('owner', 'Unknown')
            return True, f"Authorized: {owner}"
        return True, "Domain is in authorized list"
    
    # Check for subdomain matches (e.g., api.example.com matches example.com)
    for auth_domain in AUTHORIZED_DOMAINS:
        if domain.endswith(f".{auth_domain}"):
            return True, f"Subdomain of authorized domain: {auth_domain}"
    
    return False, f"Domain '{domain}' is not authorized. Add it to AUTHORIZED_DOMAINS in scan_config.py"

def get_authorization_info(domain: str) -> dict:
    """Get authorization details for a domain"""
    return SCAN_AUTHORIZATIONS.get(domain, {})
