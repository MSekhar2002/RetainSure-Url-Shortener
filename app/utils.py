import random
import string
import re
from urllib.parse import urlparse

def generate_short_code(length=6):
    """Generate a random alphanumeric short code of specified length"""
    # Use both uppercase, lowercase letters and digits
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(length))

def is_valid_url(url):
    """Validate if the provided string is a valid URL"""
    # Basic URL validation
    if not url or not isinstance(url, str):
        return False
    
    # Check if URL has a valid scheme and netloc
    try:
        result = urlparse(url)
        # URL must have scheme (http, https) and netloc (domain)
        return all([result.scheme in ['http', 'https'], result.netloc])
    except:
        return False

def build_short_url(request_host, short_code):
    """Build the full short URL from host and short code"""
    # Ensure the host has a scheme
    if not request_host.startswith(('http://', 'https://')):
        request_host = f"http://{request_host}"
    
    # Remove trailing slash if present
    if request_host.endswith('/'):
        request_host = request_host[:-1]
    
    return f"{request_host}/{short_code}"