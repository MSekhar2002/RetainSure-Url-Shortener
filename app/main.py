from flask import Flask, jsonify, request, redirect, abort, url_for
from .models import url_store
from .utils import generate_short_code, is_valid_url, build_short_url

app = Flask(__name__)

@app.route('/')
def health_check():
    return jsonify({
        "status": "healthy",
        "service": "URL Shortener API"
    })

@app.route('/api/health')
def api_health():
    return jsonify({
        "status": "ok",
        "message": "URL Shortener API is running"
    })

@app.route('/api/shorten', methods=['POST'])
def shorten_url():
    """Endpoint to shorten a URL"""
    # Get JSON data from request
    data = request.get_json()
    
    # Validate input
    if not data or 'url' not in data:
        return jsonify({
            "error": "Missing URL parameter"
        }), 400
    
    original_url = data['url']
    
    # Validate URL
    if not is_valid_url(original_url):
        return jsonify({
            "error": "Invalid URL format"
        }), 400
    
    # Generate a unique short code
    short_code = generate_short_code()
    
    # Ensure the short code is unique
    while url_store.get_url(short_code) is not None:
        short_code = generate_short_code()
    
    # Store the URL mapping
    url_store.add_url(short_code, original_url)
    
    # Build the short URL
    host = request.host_url.rstrip('/')
    short_url = f"{host}/{short_code}"
    
    return jsonify({
        "short_code": short_code,
        "short_url": short_url
    }), 201

@app.route('/<short_code>')
def redirect_to_url(short_code):
    """Endpoint to redirect to the original URL"""
    # Get the original URL
    original_url = url_store.get_url(short_code)
    
    # If the short code doesn't exist, return 404
    if original_url is None:
        abort(404)
    
    # Increment the click count
    url_store.increment_clicks(short_code)
    
    # Redirect to the original URL
    return redirect(original_url)

@app.route('/api/stats/<short_code>')
def get_url_stats(short_code):
    """Endpoint to get statistics for a short URL"""
    # Get the URL statistics
    stats = url_store.get_stats(short_code)
    
    # If the short code doesn't exist, return 404
    if stats is None:
        return jsonify({
            "error": "Short code not found"
        }), 404
    
    return jsonify(stats)

@app.errorhandler(404)
def not_found(e):
    return jsonify({
        "error": "Resource not found"
    }), 404

@app.errorhandler(500)
def server_error(e):
    return jsonify({
        "error": "Internal server error"
    }), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)