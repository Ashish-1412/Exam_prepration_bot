# ExamPrep AI - Exam Preparation Platform

An AI-powered exam preparation platform built with FastAPI that helps students prepare for competitive exams like UPSC, SSC, Police, Railway, Banking, GATE, CAT, JEE, and NEET.

## Features

- **📚 PDF Upload & Processing**: Upload study materials in PDF format with automatic text extraction and chapter detection
- **🤖 AI-Powered Summarization**: Generate concise summaries of chapters and books using OpenAI GPT models
- **❓ MCQ Generation**: Automatically generate multiple-choice questions with varying difficulty levels
- **💬 Q&A System**: Ask questions about your study materials using RAG (Retrieval Augmented Generation)
- **📊 Syllabus Mapping**: Map book content to exam syllabus topics for coverage analysis
- **🔐 User Authentication**: Secure JWT-based authentication for all users
- **📊 Performance Tracking**: Track MCQ attempt history and analyze performance
- **👥 Unified Access**: Anyone can sign-in and use all features without role restrictions

## Tech Stack

- **Backend**: FastAPI (Python 3.11+)
- **Database**: PostgreSQL with pgvector extension
- **AI/ML**: OpenAI GPT-3.5/4, LangChain, OpenAI Embeddings
- **PDF Processing**: PyPDF
- **Authentication**: JWT (python-jose)
- **ORM**: SQLAlchemy
- **Containerization**: Docker & Docker Compose

## Project Structure

```
exam_prep_ai/
├── app/
│   ├── main.py                 # FastAPI application entry point
│   ├── core/                   # Core configuration and security
│   ├── database/               # Database configuration and initialization
│   ├── models/                 # SQLAlchemy database models
│   ├── schemas/                # Pydantic schemas for validation
│   ├── routers/                # API route handlers
│   ├── services/               # Business logic and AI services
│   ├── utils/                  # Utility functions
│   └── constants/              # Application constants
├── data/                       # Data storage (uploads, summaries, MCQs)
├── tests/                      # Test files
├── docker-compose.yml          # Docker Compose configuration
├── Dockerfile                  # Docker image definition
├── requirements.txt            # Python dependencies
└── .env                        # Environment variables
```

## Prerequisites

- Python 3.11 or higher
- PostgreSQL 14+ with pgvector extension
- OpenAI API key
- Docker & Docker Compose (optional, for containerized deployment)

## Installation

### Option 1: Local Development

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Exam_prepration_AI_tool
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up PostgreSQL with pgvector**
   ```bash
   # Install PostgreSQL and pgvector extension
   # Create database
   createdb examprep
   ```

5. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env and add your OpenAI API key and other settings
   ```

6. **Run the application**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

### Option 2: Docker Deployment

1. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env and add your OpenAI API key
   ```

2. **Start services**
   ```bash
   docker-compose up -d
   ```

3. **Access the application**
   - API: http://localhost:8000
   - Swagger UI: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

## Configuration

Edit the `.env` file to configure the application:

```env
# OpenAI API Key (REQUIRED)
OPENAI_API_KEY=your-openai-api-key-here

# Database
DATABASE_URL=postgresql://admin:admin@localhost:5432/books_db

# Security
SECRET_KEY=your-secret-key-here

# AI Settings
OPENAI_MODEL=gpt-3.5-turbo
CHUNK_SIZE=1000
MCQ_COUNT_DEFAULT=10
```

## API Documentation

Once the application is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Key Endpoints

#### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/login` - Login and get JWT token
- `GET /auth/me` - Get current user info

#### Exams
- `GET /exams/` - List all exams
- `POST /exams/` - Create exam (admin only)
- `GET /exams/{exam_id}/syllabus` - Get exam syllabus

#### Books
- `POST /books/upload` - Upload PDF book
- `GET /books/` - List all books
- `GET /books/{book_id}/chapters` - Get book chapters

#### Summaries
- `POST /summaries/generate` - Generate AI summary
- `GET /summaries/book/{book_id}` - Get book summaries

#### MCQs
- `POST /mcqs/generate` - Generate MCQs
- `POST /mcqs/quiz` - Create quiz
- `POST /mcqs/attempt` - Submit MCQ answer
- `GET /mcqs/history` - Get user attempt history
- `GET /mcqs/stats` - Get user performance stats
- `GET /mcqs/book/{book_id}` - Get book MCQs

#### Q&A
- `POST /qa/ask` - Ask question about content
- `POST /qa/follow-up` - Generate follow-up questions

#### Admin
- `GET /admin/users` - List all users
- `GET /admin/stats` - Get system statistics

## Usage Examples

### 1. Register and Login

```bash
# Register
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "password123", "full_name": "John Doe"}'

# Login
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "password123"}'
```

### 2. Upload a Book

```bash
curl -X POST "http://localhost:8000/books/upload" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@book.pdf" \
  -F "title=History of India" \
  -F "author=Author Name" \
  -F "exam_id=1"
```

### 3. Generate Summary

```bash
curl -X POST "http://localhost:8000/summaries/generate" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"chapter_id": 1, "max_tokens": 500}'
```

### 4. Generate MCQs

```bash
curl -X POST "http://localhost:8000/mcqs/generate" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"chapter_id": 1, "count": 10, "difficulty": "medium"}'
```

### 5. Ask Questions

```bash
curl -X POST "http://localhost:8000/qa/ask" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the capital of India?", "book_id": 1}'
```

## Default Credentials

After initialization, a default admin account is created:
- **Email**: admin@examprep.com
- **Password**: admin123

**⚠️ Important**: Change this password immediately in production!

## Database Schema

The application uses the following main models:
- **User**: User accounts with role-based access
- **Exam**: Competitive exam types (UPSC, SSC, etc.)
- **Syllabus**: Exam syllabus topics and subtopics
- **Book**: Uploaded PDF books
- **Chapter**: Book chapters with extracted content
- **Summary**: AI-generated summaries
- **MCQ**: Multiple-choice questions
- **Embedding**: Vector embeddings for semantic search

## Development

### Running Tests

```bash
pytest tests/
```

### Database Migrations

```bash
# Create migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head
```

## Troubleshooting

### Common Issues

1. **Database Connection Error**
   - Ensure PostgreSQL is running
   - Check DATABASE_URL in .env file
   - Verify pgvector extension is installed

2. **OpenAI API Error**
   - Verify OPENAI_API_KEY is set correctly
   - Check API key has sufficient credits
   - Ensure internet connectivity

3. **PDF Upload Fails**
   - Check file size limits (default 50MB)
   - Ensure data/uploads directory exists and is writable
   - Verify PDF is not corrupted

## Contributing

Contributions are welcome! Please follow these steps:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For issues and questions:
- Create an issue on GitHub
- Contact: support@examprep.ai

## Roadmap

- [ ] Add support for more file formats (DOCX, EPUB)
- [ ] Implement spaced repetition algorithm
- [ ] Add progress tracking and analytics
- [ ] Create mobile app
- [ ] Add collaborative study features
- [ ] Implement practice test mode with timer
- [ ] Add performance analytics and weak area identification

---

Built with ❤️ for students preparing for competitive exams
