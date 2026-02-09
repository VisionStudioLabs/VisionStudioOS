# FEAT-HEALTH-004-prescription-management API Documentation

## Overview
API documentation for FEAT-HEALTH-004-prescription-management

## Base URL
```
http://localhost:8000
```

## Authentication
All endpoints require Bearer token authentication except `/health` and `/token`.

```bash
Authorization: Bearer <your_token_here>
```

## Endpoints

### Health Check
**GET** `/health`

Check API health status.

**Response:**
```json
{
  "status": "healthy"
}
```

### Get Data
**GET** `/api/data`

Retrieve data from the API.

**Response:**
```json
{
  "message": "Data endpoint",
  "feature": "FEAT-HEALTH-004-prescription-management"
}
```

### Authentication
**POST** `/token`

Get access token.

**Request Body:**
```json
{
  "username": "user@example.com",
  "password": "password123"
}
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### Get Current User
**GET** `/users/me`

Get current authenticated user information.

**Headers:**
```
Authorization: Bearer <token>
```

**Response:**
```json
{
  "username": "user@example.com",
  "email": "user@example.com",
  "full_name": "John Doe",
  "disabled": false
}
```

## Error Responses

### 400 Bad Request
```json
{
  "detail": "Invalid request parameters"
}
```

### 401 Unauthorized
```json
{
  "detail": "Could not validate credentials"
}
```

### 404 Not Found
```json
{
  "detail": "Resource not found"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error"
}
```

## Rate Limiting
- 100 requests per minute per IP
- 1000 requests per hour per user

## Examples

### cURL
```bash
# Health check
curl http://localhost:8000/health

# Get token
curl -X POST http://localhost:8000/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=user@example.com&password=password123"

# Get data with auth
curl http://localhost:8000/api/data \
  -H "Authorization: Bearer <token>"
```

### Python
```python
import requests

# Get token
response = requests.post('http://localhost:8000/token', data={
    'username': 'user@example.com',
    'password': 'password123'
})
token = response.json()['access_token']

# Get data
headers = {'Authorization': f'Bearer {token}'}
response = requests.get('http://localhost:8000/api/data', headers=headers)
print(response.json())
```

### JavaScript
```javascript
// Get token
const response = await fetch('http://localhost:8000/token', {
  method: 'POST',
  headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
  body: 'username=user@example.com&password=password123'
});
const { access_token } = await response.json();

// Get data
const dataResponse = await fetch('http://localhost:8000/api/data', {
  headers: { 'Authorization': `Bearer ${access_token}` }
});
const data = await dataResponse.json();
```
