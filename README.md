# AI Personal Assistant

A full-stack AI-powered personal assistant application with task management, knowledge base, and email assistance capabilities.

## Tech Stack

### Backend
- **Framework**: FastAPI (Python)
- **Database**: PostgreSQL with pgvector
- **ORM**: SQLAlchemy 2.0 (async)
- **Authentication**: JWT tokens
- **AI Providers**: Claude, OpenAI, Ollama (multi-provider support)

### Frontend
- **Framework**: React 18 + TypeScript
- **Build Tool**: Vite
- **Styling**: Tailwind CSS
- **State Management**: React Query + Context API
- **Routing**: React Router v6

### Infrastructure
- **Containerization**: Docker + Docker Compose
- **Cache/Queue**: Redis
- **Migrations**: Alembic

## Project Structure

```
AI-Personal-asst/
├── backend/              # FastAPI backend
│   ├── app/
│   │   ├── api/v1/      # API endpoints
│   │   ├── models/      # SQLAlchemy models
│   │   ├── schemas/     # Pydantic schemas
│   │   ├── services/    # Business logic
│   │   └── core/        # Core utilities (security, etc.)
│   ├── alembic/         # Database migrations
│   └── tests/           # Backend tests
├── frontend/            # React frontend
│   └── src/
│       ├── api/         # API client
│       ├── components/  # React components
│       ├── pages/       # Page components
│       └── context/     # React Context
└── docker-compose.yml   # Docker orchestration
```

## Quick Start

### Prerequisites
- Docker & Docker Compose
- Python 3.11+ (for local development)
- Node.js 20+ (for local development)

### Option 1: Docker (Recommended)

1. **Clone and navigate to the project**:
   ```bash
   cd AI-Personal-asst
   ```

2. **Start all services**:
   ```bash
   docker-compose up -d
   ```

3. **Create initial database migration**:
   ```bash
   docker-compose exec backend alembic revision --autogenerate -m "Initial migration"
   docker-compose exec backend alembic upgrade head
   ```

4. **Access the application**:
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

### Option 2: Local Development

#### Backend Setup

1. **Create and activate virtual environment**:
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Setup environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

4. **Start PostgreSQL and Redis** (using Docker):
   ```bash
   docker-compose up postgres redis -d
   ```

5. **Run database migrations**:
   ```bash
   alembic upgrade head
   ```

6. **Start the backend server**:
   ```bash
   uvicorn app.main:app --reload
   ```

#### Frontend Setup

1. **Install dependencies**:
   ```bash
   cd frontend
   npm install
   ```

2. **Setup environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env if needed
   ```

3. **Start the development server**:
   ```bash
   npm run dev
   ```

## Testing the Application

### 1. Register a New User

1. Navigate to http://localhost:5173
2. Click "Sign up"
3. Fill in:
   - Email: test@example.com
   - Username: testuser
   - Password: password123
4. Click "Sign Up"

### 2. Login

1. Go to http://localhost:5173/login
2. Enter your credentials
3. You'll be redirected to the dashboard

### 3. Test API Endpoints

Using curl or Postman:

```bash
# Register
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "username": "testuser",
    "password": "password123"
  }'

# Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=test@example.com&password=password123"

# Get current user (replace TOKEN with access_token from login)
curl -X GET http://localhost:8000/api/v1/auth/me \
  -H "Authorization: Bearer TOKEN"
```

## Environment Variables

### Backend (.env)

Key variables to configure:

```env
# Database
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/ai_assistant

# JWT Secrets
SECRET_KEY=your-secret-key-here
JWT_SECRET_KEY=your-jwt-secret-here

# AI Provider
AI_PROVIDER=claude  # or openai, ollama
AI_API_KEY=your-api-key-here
```

### Frontend (.env)

```env
VITE_API_URL=http://localhost:8000/api/v1
VITE_WS_URL=ws://localhost:8000/ws
```

## Database Migrations

### Create a new migration:
```bash
alembic revision --autogenerate -m "Description of changes"
```

### Apply migrations:
```bash
alembic upgrade head
```

### Rollback migration:
```bash
alembic downgrade -1
```

## Project Status

### Phase 1: Foundation & Authentication ✅ **COMPLETED**
- [x] Project structure
- [x] Docker setup
- [x] Database configuration
- [x] User authentication (JWT)
- [x] Login/Signup UI
- [x] Protected routes

### Phase 2: Task Management (Next)
- [ ] Task CRUD operations
- [ ] Task scheduling
- [ ] Reminders
- [ ] Calendar view

### Phase 3: AI Integration
- [ ] Multi-provider AI support
- [ ] Chat interface
- [ ] Conversation history

### Phase 4: Knowledge Base
- [ ] Semantic search
- [ ] Document import
- [ ] Vector embeddings

### Phase 5: Email Assistant
- [ ] Gmail/Outlook integration
- [ ] AI summarization
- [ ] Email drafting

## Development Commands

### Backend
```bash
# Run tests
pytest

# Check code style
black app/
flake8 app/

# Start server
uvicorn app.main:app --reload
```

### Frontend
```bash
# Run development server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview

# Lint code
npm run lint
```

## API Documentation

When running in development mode, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Troubleshooting

### Database Connection Issues
```bash
# Check if PostgreSQL is running
docker-compose ps postgres

# View logs
docker-compose logs postgres

# Restart database
docker-compose restart postgres
```

### Frontend Build Issues
```bash
# Clear node_modules and reinstall
rm -rf node_modules package-lock.json
npm install
```

### Backend Import Errors
```bash
# Ensure virtual environment is activated
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

## Contributing

This is a personal project, but suggestions and feedback are welcome!

## License

[Your chosen license]

## Contact

[Your contact information]
