import requests

# Test registration
url = 'http://localhost:5000/register'
data = {
    'first_name': 'Test',
    'last_name': 'User',
    'username': 'testuser',
    'email': 'test@example.com',
    'phone': '1234567890',
    'location': 'Test Location',
    'password': 'password123',
    'confirm_password': 'password123'
}

try:
    response = requests.post(url, data=data)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
    print(f"Request headers: {response.request.headers}")
    print(f"Request body: {response.request.body}")
except Exception as e:
    print(f"Error: {e}")