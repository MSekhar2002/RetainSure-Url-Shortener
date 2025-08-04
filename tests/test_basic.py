import pytest
import json
import re
from app.main import app
from app.models import url_store

@pytest.fixture
def client():
    app.config['TESTING'] = True
    # Clear the URL store before each test
    url_store.urls = {}
    with app.test_client() as client:
        yield client

def test_health_check(client):
    """Test the health check endpoint"""
    response = client.get('/')
    assert response.status_code == 200
    data = response.get_json()
    assert data['status'] == 'healthy'
    assert data['service'] == 'URL Shortener API'

def test_shorten_url(client):
    """Test shortening a valid URL"""
    # Test with a valid URL
    response = client.post(
        '/api/shorten',
        data=json.dumps({'url': 'https://www.example.com/very/long/url'}),
        content_type='application/json'
    )
    
    assert response.status_code == 201
    data = response.get_json()
    assert 'short_code' in data
    assert 'short_url' in data
    assert len(data['short_code']) == 6
    assert re.match(r'^http://[^/]+/[A-Za-z0-9]{6}$', data['short_url'])

def test_shorten_invalid_url(client):
    """Test shortening an invalid URL"""
    # Test with an invalid URL
    response = client.post(
        '/api/shorten',
        data=json.dumps({'url': 'not-a-valid-url'}),
        content_type='application/json'
    )
    
    assert response.status_code == 400
    data = response.get_json()
    assert 'error' in data
    assert data['error'] == 'Invalid URL format'

def test_missing_url_parameter(client):
    """Test shortening with missing URL parameter"""
    # Test with missing URL parameter
    response = client.post(
        '/api/shorten',
        data=json.dumps({}),
        content_type='application/json'
    )
    
    assert response.status_code == 400
    data = response.get_json()
    assert 'error' in data
    assert data['error'] == 'Missing URL parameter'

def test_redirect_to_url(client):
    """Test redirecting to the original URL"""
    # First, create a short URL
    response = client.post(
        '/api/shorten',
        data=json.dumps({'url': 'https://www.example.com/very/long/url'}),
        content_type='application/json'
    )
    
    data = response.get_json()
    short_code = data['short_code']
    
    # Test redirecting to the original URL
    response = client.get(f'/{short_code}')
    assert response.status_code == 302  # Redirect status code
    assert response.headers['Location'] == 'https://www.example.com/very/long/url'

def test_redirect_nonexistent_code(client):
    """Test redirecting with a nonexistent short code"""
    # Test with a nonexistent short code
    response = client.get('/nonexistent')
    assert response.status_code == 404

def test_get_url_stats(client):
    """Test getting statistics for a short URL"""
    # First, create a short URL
    response = client.post(
        '/api/shorten',
        data=json.dumps({'url': 'https://www.example.com/very/long/url'}),
        content_type='application/json'
    )
    
    data = response.get_json()
    short_code = data['short_code']
    
    # Access the URL a few times to increment the click count
    for _ in range(3):
        client.get(f'/{short_code}')
    
    # Test getting statistics
    response = client.get(f'/api/stats/{short_code}')
    assert response.status_code == 200
    data = response.get_json()
    assert data['url'] == 'https://www.example.com/very/long/url'
    assert data['clicks'] == 3
    assert 'created_at' in data

def test_get_stats_nonexistent_code(client):
    """Test getting statistics for a nonexistent short code"""
    # Test with a nonexistent short code
    response = client.get('/api/stats/nonexistent')
    assert response.status_code == 404
    data = response.get_json()
    assert 'error' in data