# 🤖 Multimodal AI Agent

A production-ready, enterprise-grade multimodal AI agent platform with real-time chat, document processing, and advanced memory capabilities. Built with React, FastAPI, and Claude 3.5 Sonnet.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.11+-blue.svg)
![Node](https://img.shields.io/badge/node-18+-green.svg)
![Docker](https://img.shields.io/badge/docker-required-blue.svg)

## ✨ Features

- **🧠 Advanced AI Chat**: Real-time conversations powered by Claude 3.5 Sonnet with 200K context window
- **📄 Document Processing**: Upload and analyze documents (PDF, DOCX, TXT, MD)
- **💾 Persistent Memory**: Long-term memory with vector storage and graph relationships
- **🔌 WebSocket Real-time**: Bi-directional communication for instant responses
- **🔐 Secure Authentication**: JWT-based auth with email/password login
- **🎨 Modern UI**: Dark theme React TypeScript interface with Tailwind CSS
- **🐳 Docker Containerized**: 6-service architecture for easy deployment
- **📊 Multi-Database**: PostgreSQL, Neo4j, ChromaDB, and Redis integration

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Frontend (React)                     │
│                  TypeScript + Vite + Tailwind          │
└────────────────────────┬────────────────────────────────┘
                         │ WebSocket + REST
┌────────────────────────▼────────────────────────────────┐
│                   Backend (FastAPI)                     │
│              Python 3.11 + Socket.io + JWT             │
└──────┬──────────┬──────────┬──────────┬────────────────┘
       │          │          │          │
┌──────▼───┐ ┌───▼───┐ ┌────▼───┐ ┌────▼────┐
│PostgreSQL│ │ Neo4j │ │ChromaDB│ │  Redis  │
└──────────┘ └───────┘ └────────┘ └─────────┘
```

## 📋 Prerequisites

- Docker & Docker Compose
- Node.js 18+ (for local development)
- Python 3.11+ (for local development)
- Anthropic API Key (required)
- OpenAI API Key (optional)
- 8GB+ RAM recommended
- 10GB+ free disk space

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/vAirpower/multimodal-ai-agent.git
cd multimodal-ai-agent
```

### 2. Configure Environment Variables

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env with your actual values
# REQUIRED: Add your Anthropic API key
# ANTHROPIC_API_KEY=sk-ant-your-actual-key-here
```

### 3. Start with Docker Compose

```bash
# Start all services in detached mode
docker-compose up -d

# Check service health
docker-compose ps

# View logs if needed
docker-compose logs -f
```

### 4. Access the Application

- **Frontend**: http://localhost
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

### 5. Login Credentials

Default test account:
- **Email**: test@example.com
- **Password**: testpass123

Or create a new account via the registration page.

## 📖 Detailed Setup Instructions

### Environment Configuration

Create a `.env` file in the root directory with the following required variables:

```env
# Required API Keys
ANTHROPIC_API_KEY=sk-ant-your-key-here  # Get from https://console.anthropic.com
OPENAI_API_KEY=sk-your-key-here         # Optional, for GPT models

# Database Passwords (change these!)
POSTGRES_PASSWORD=your-secure-password
NEO4J_PASSWORD=your-neo4j-password
REDIS_PASSWORD=your-redis-password
JWT_SECRET_KEY=your-very-secure-jwt-secret

# Model Configuration
DEFAULT_MODEL=claude-3-5-sonnet-20241022
DEFAULT_TEMPERATURE=0.7
DEFAULT_MAX_TOKENS=2048
```

### Docker Services

The application runs 6 containerized services:

1. **Frontend** (Nginx + React) - Port 80
2. **Backend** (FastAPI) - Port 8000
3. **PostgreSQL** - Port 5432
4. **Neo4j** - Port 7474 (UI), 7687 (Bolt)
5. **ChromaDB** - Port 8001
6. **Redis** - Port 6379

### Manual Installation (Development)

If you prefer to run services locally without Docker:

#### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements-base.txt
uvicorn api.app:app --reload --port 8000
```

#### Frontend Setup

```bash
cd frontend
npm install
npm run dev  # Development server on http://localhost:5173
```

## 🎯 Usage Guide

### 1. Registration & Login

- Navigate to http://localhost
- Click "create a new account" or use test credentials
- Fill in email and password
- System uses email-based authentication

### 2. AI Chat Interface

- Click "Chat" in the sidebar
- Type your message in the input field
- AI responses appear in real-time via WebSocket
- Chat history is automatically saved

### 3. Document Upload

- Navigate to "Documents" section
- Click "Upload" button
- Select PDF, DOCX, TXT, or MD files (max 10MB)
- Documents are processed and indexed for AI analysis
- Query documents through the chat interface

### 4. Memory System

- View stored memories in "Memory" section
- System automatically extracts entities and relationships
- Graph visualization available in Neo4j browser
- Vector embeddings stored in ChromaDB

### 5. Tools & Features

- **Dashboard**: Analytics and usage statistics
- **Tools**: Various AI-powered utilities
- **Activity**: View system logs and history
- **Settings**: Configure preferences and API keys
- **Profile**: Manage account settings

## 🛠️ Development

### Project Structure

```
multimodal-ai-agent/
├── backend/                 # FastAPI backend
│   ├── api/                # API routes and middleware
│   ├── agents/             # AI agent logic
│   ├── llm/                # LLM providers (Anthropic, OpenAI)
│   ├── database/           # Database managers
│   ├── ingestion/          # Document processing
│   ├── memory/             # Memory management
│   └── tools/              # Agent tools
├── frontend/               # React frontend
│   ├── src/
│   │   ├── components/     # UI components
│   │   ├── pages/         # Application pages
│   │   ├── services/      # API services
│   │   └── store/         # State management
│   └── public/            # Static assets
├── scripts/               # Utility scripts
├── docker-compose.yml     # Docker services
└── .env                   # Environment variables
```

### API Endpoints

Key endpoints available at http://localhost:8000:

- `POST /api/v1/auth/register` - User registration
- `POST /api/v1/auth/login` - User login
- `POST /api/v1/chat/` - Send chat message
- `POST /api/v1/documents/upload` - Upload document
- `GET /api/v1/documents/list` - List documents
- `WS /socket.io/` - WebSocket connection

### Testing

Run the test suite:

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

## 🐛 Troubleshooting

### Common Issues

1. **WebSocket Connection Failed**
   - Ensure backend is running on port 8000
   - Check CORS settings in backend
   - Verify no firewall blocking WebSocket

2. **Authentication Errors**
   - System uses email, not username for login
   - Check JWT_SECRET_KEY is set
   - Verify database connection

3. **Document Upload Issues**
   - Max file size is 10MB
   - Supported formats: PDF, DOCX, TXT, MD
   - Check ChromaDB service is running

4. **AI Response Errors**
   - Verify ANTHROPIC_API_KEY is valid
   - Check API rate limits
   - Ensure DEFAULT_MODEL is set correctly

### Logs & Debugging

```bash
# View all logs
docker-compose logs

# View specific service logs
docker-compose logs backend
docker-compose logs frontend

# Follow logs in real-time
docker-compose logs -f backend
```

### Reset & Clean

```bash
# Stop all services
docker-compose down

# Remove volumes (WARNING: deletes all data)
docker-compose down -v

# Rebuild containers
docker-compose build --no-cache
docker-compose up -d
```

## 🔒 Security Considerations

- **Never commit `.env` files** with real credentials
- Use strong passwords for all database services
- Rotate JWT_SECRET_KEY regularly
- Keep API keys secure and use environment variables
- Enable HTTPS in production
- Implement rate limiting for API endpoints
- Regular security updates for dependencies

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📧 Contact & Support

For issues, questions, or suggestions, please open an issue on GitHub.

## 🙏 Acknowledgments

- Built with Claude 3.5 Sonnet by Anthropic
- React and FastAPI communities
- Docker for containerization
- All open-source contributors

---

**Made with ❤️ by vAirpower**
