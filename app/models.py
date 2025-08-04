import time
from datetime import datetime
from threading import Lock

class URLStore:
    def __init__(self):
        # Dictionary to store URL mappings: short_code -> URL data
        self.urls = {}
        # Lock for thread safety during concurrent operations
        self.lock = Lock()
    
    def add_url(self, short_code, original_url):
        """Add a new URL mapping"""
        with self.lock:
            timestamp = time.time()
            self.urls[short_code] = {
                'url': original_url,
                'clicks': 0,
                'created_at': timestamp
            }
            return short_code
    
    def get_url(self, short_code):
        """Get the original URL for a short code"""
        with self.lock:
            url_data = self.urls.get(short_code)
            if url_data:
                return url_data['url']
            return None
    
    def increment_clicks(self, short_code):
        """Increment the click count for a short code"""
        with self.lock:
            if short_code in self.urls:
                self.urls[short_code]['clicks'] += 1
                return True
            return False
    
    def get_stats(self, short_code):
        """Get statistics for a short code"""
        with self.lock:
            url_data = self.urls.get(short_code)
            if url_data:
                # Convert timestamp to ISO format
                created_at = datetime.fromtimestamp(url_data['created_at']).isoformat()
                return {
                    'url': url_data['url'],
                    'clicks': url_data['clicks'],
                    'created_at': created_at
                }
            return None

# Create a singleton instance
url_store = URLStore()