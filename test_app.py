import pytest
import os
import tempfile
import json
from app import app
from database import get_db_connection, init_database

@pytest.fixture
def client():
    """Test client fixture."""
    app.config['TESTING'] = True
    app.config['SECRET_KEY'] = 'test_secret_key'
    with app.test_client() as client:
        with app.app_context():
            init_database()
        yield client

def test_database_connection():
    """Test database connection."""
    conn = get_db_connection()
    assert conn is not None
    cursor = conn.cursor()
    cursor.execute("SELECT 1")
    result = cursor.fetchone()
    assert result is not None
    conn.close()

def test_index_redirect(client):
    """Test index page redirects to login."""
    response = client.get('/')
    assert response.status_code == 302  # Redirect
    assert '/login' in response.headers['Location']

def test_login_page(client):
    """Test login page loads."""
    response = client.get('/login')
    assert response.status_code == 200
    assert b'RADS - Login' in response.data

def test_unauthorized_dashboard(client):
    """Test dashboard requires login."""
    response = client.get('/dashboard')
    assert response.status_code == 302  # Redirect to login

def test_detect_script_help():
    """Test detect.py shows help when no arguments."""
    import subprocess
    result = subprocess.run(['python', 'model/detect.py'],
                          capture_output=True, text=True)
    assert result.returncode == 1
    data = json.loads(result.stdout.strip())
    assert 'error' in data
    assert 'No video path provided' in data['error']

if __name__ == '__main__':
    pytest.main([__file__])