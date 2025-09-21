#!/bin/bash

# Test the chat API directly
echo "Testing Chat API..."

# First register/login to get a token
echo "1. Registering user..."
REGISTER_RESPONSE=$(curl -s -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "testpass123"
  }')

# Extract token (it might fail if user exists, so we'll login)
echo "2. Logging in..."
LOGIN_RESPONSE=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "testpass123"
  }')

TOKEN=$(echo $LOGIN_RESPONSE | grep -o '"access_token":"[^"]*' | sed 's/"access_token":"//')

if [ -z "$TOKEN" ]; then
  echo "Failed to get token"
  echo "Response: $LOGIN_RESPONSE"
  exit 1
fi

echo "Got token: ${TOKEN:0:20}..."

# Now test the chat endpoint
echo "3. Testing chat message..."
CHAT_RESPONSE=$(curl -s -X POST http://localhost:8000/api/v1/chat/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "messages": [
      {
        "role": "user",
        "content": "Hello, can you respond?",
        "type": "text"
      }
    ],
    "session_id": "test_session_123"
  }')

echo "Chat Response:"
echo "$CHAT_RESPONSE" | python3 -m json.tool || echo "$CHAT_RESPONSE"
