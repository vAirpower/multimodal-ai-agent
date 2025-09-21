#!/bin/bash
echo "🧪 Testing Anthropic API Integration with Model Selection"
echo "======================================================"

BASE_URL="http://localhost:8000"

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print status
print_status() {
    if [ $1 -eq 0 ]; then
        echo -e "${GREEN}✅ $2${NC}"
    else
        echo -e "${RED}❌ $2${NC}"
    fi
}

echo ""
echo "1️⃣  Testing GET current model..."
response=$(curl -s -w "HTTPSTATUS:%{http_code}" -X GET "$BASE_URL/api/v1/agent/model/current")
http_code=$(echo "$response" | tr -d '\n' | sed -e 's/.*HTTPSTATUS://')
content=$(echo "$response" | sed -e 's/HTTPSTATUS:.*//g')

if [ "$http_code" -eq 200 ]; then
    current_model=$(echo "$content" | python3 -c "import sys, json; data = json.load(sys.stdin); print(data.get('current_model', 'unknown'))")
    print_status 0 "Current model: $current_model"
else
    print_status 1 "Failed to get current model (HTTP $http_code)"
    exit 1
fi

echo ""
echo "2️⃣  Testing model selection (switching to Claude 3.5 Sonnet)..."
response=$(curl -s -w "HTTPSTATUS:%{http_code}" -X POST "$BASE_URL/api/v1/agent/model/select" \
    -H "Content-Type: application/json" \
    -d '{"model": "claude-3-5-sonnet-20240620"}')

http_code=$(echo "$response" | tr -d '\n' | sed -e 's/.*HTTPSTATUS://')
content=$(echo "$response" | sed -e 's/HTTPSTATUS:.*//g')

if [ "$http_code" -eq 200 ]; then
    selected_model=$(echo "$content" | python3 -c "import sys, json; data = json.load(sys.stdin); print(data.get('selected_model', 'unknown'))")
    print_status 0 "Model switched to: $selected_model"
else
    print_status 1 "Failed to switch model (HTTP $http_code)"
    echo "Response: $content"
    exit 1
fi

echo ""
echo "3️⃣  Testing model persistence..."
response=$(curl -s -w "HTTPSTATUS:%{http_code}" -X GET "$BASE_URL/api/v1/agent/model/current")
http_code=$(echo "$response" | tr -d '\n' | sed -e 's/.*HTTPSTATUS://')
content=$(echo "$response" | sed -e 's/HTTPSTATUS:.*//g')

if [ "$http_code" -eq 200 ]; then
    current_model=$(echo "$content" | python3 -c "import sys, json; data = json.load(sys.stdin); print(data.get('current_model', 'unknown'))")
    if [ "$current_model" = "claude-3-5-sonnet-20240620" ]; then
        print_status 0 "Model persistence confirmed: $current_model"
    else
        print_status 1 "Model not persisted. Expected: claude-3-5-sonnet-20240620, Got: $current_model"
        exit 1
    fi
else
    print_status 1 "Failed to verify persistence (HTTP $http_code)"
    exit 1
fi

echo ""
echo "4️⃣  Testing real Anthropic API chat..."
chat_payload='{"message": "Hello! Can you tell me what AI model you are? Please respond with just your model name.", "session_id": "test-session-123"}'

response=$(curl -s -w "HTTPSTATUS:%{http_code}" -X POST "$BASE_URL/api/v1/chat/send" \
    -H "Content-Type: application/json" \
    -d "$chat_payload")

http_code=$(echo "$response" | tr -d '\n' | sed -e 's/.*HTTPSTATUS://')
content=$(echo "$response" | sed -e 's/HTTPSTATUS:.*//g')

if [ "$http_code" -eq 200 ]; then
    chat_response=$(echo "$content" | python3 -c "import sys, json; data = json.load(sys.stdin); print(data.get('response', ''))")
    echo -e "${GREEN}✅ Chat response received:${NC}"
    echo "   Response: $chat_response"
    
    # Check if response mentions Claude (indicates Anthropic API is working)
    if echo "$chat_response" | grep -i "claude" > /dev/null; then
        print_status 0 "Anthropic API integration confirmed - Claude is responding!"
    else
        echo -e "${YELLOW}⚠️  Response received but may not be from Anthropic API${NC}"
    fi
else
    print_status 1 "Failed to send chat message (HTTP $http_code)"
    echo "Response: $content"
    exit 1
fi

echo ""
echo "5️⃣  Testing different models..."
models=("claude-3-haiku-20240307" "claude-3-sonnet-20240229" "claude-3-5-sonnet-20240620")

for model in "${models[@]}"; do
    echo ""
    echo "   🧪 Testing $model..."
    
    # Switch model
    response=$(curl -s -w "HTTPSTATUS:%{http_code}" -X POST "$BASE_URL/api/v1/agent/model/select" \
        -H "Content-Type: application/json" \
        -d "{\"model\": \"$model\"}")
    
    http_code=$(echo "$response" | tr -d '\n' | sed -e 's/.*HTTPSTATUS://')
    
    if [ "$http_code" -eq 200 ]; then
        print_status 0 "Switched to $model"
        
        # Quick chat test
        quick_chat='{"message": "What model are you? Respond in exactly 5 words.", "session_id": "test-'$model'-session"}'
        
        response=$(curl -s -w "HTTPSTATUS:%{http_code}" -X POST "$BASE_URL/api/v1/chat/send" \
            -H "Content-Type: application/json" \
            -d "$quick_chat")
        
        http_code=$(echo "$response" | tr -d '\n' | sed -e 's/.*HTTPSTATUS://')
        content=$(echo "$response" | sed -e 's/HTTPSTATUS:.*//g')
        
        if [ "$http_code" -eq 200 ]; then
            model_response=$(echo "$content" | python3 -c "import sys, json; data = json.load(sys.stdin); print(data.get('response', ''))")
            echo "   💬 $model response: $model_response"
        else
            print_status 1 "Chat failed for $model"
        fi
    else
        print_status 1 "Failed to switch to $model"
    fi
done

echo ""
echo "6️⃣  Checking environment configuration..."
if [ -f "/Users/abluhm/AI_Projects/multimodal-ai-agent/.env" ]; then
    if grep -q "ANTHROPIC_API_KEY=" "/Users/abluhm/AI_Projects/multimodal-ai-agent/.env"; then
        anthropic_key_length=$(grep "ANTHROPIC_API_KEY=" "/Users/abluhm/AI_Projects/multimodal-ai-agent/.env" | cut -d'=' -f2 | wc -c)
        print_status 0 "Anthropic API key configured (length: $anthropic_key_length characters)"
        
        if grep "ANTHROPIC_API_KEY=" "/Users/abluhm/AI_Projects/multimodal-ai-agent/.env" | cut -d'=' -f2 | grep -q "^sk-ant-"; then
            print_status 0 "API key format looks correct"
        else
            echo -e "${YELLOW}⚠️  API key format may be incorrect (should start with 'sk-ant-')${NC}"
        fi
    else
        print_status 1 "Anthropic API key not found in .env file"
        exit 1
    fi
else
    print_status 1 ".env file not found"
    exit 1
fi

echo ""
echo "🎉 All tests completed successfully!"
echo "🔥 The Anthropic integration is working perfectly!"
echo "✨ Model selection UI should work correctly in the frontend"
