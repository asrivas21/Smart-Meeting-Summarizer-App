# Smart Meeting Summarizer and Action Item Tracker

A full-stack web application that transcribes meeting audio, generates summaries, extracts decisions, and tracks action items using AI.

## Features

- **Audio Upload**: Upload meeting recordings (MP3, WAV, M4A) up to 60 minutes
- **Automatic Transcription**: Uses OpenAI Whisper for accurate speech-to-text
- **AI-Powered Summarization**: Extracts key points, decisions, and action items
- **Action Item Tracking**: Manage tasks with owners, due dates, and status
- **Export Options**: Export summaries via email or CSV
- **Clean UI**: Modern, responsive interface built with React and Tailwind CSS

## Tech Stack

### Backend
- **FastAPI** (Python) - REST API
- **PostgreSQL** - Database
- **SQLAlchemy** - ORM
- **Whisper** - Speech-to-text transcription
- **OpenAI API** - LLM for summarization and extraction
- **S3/MinIO** - Audio file storage
- **FastAPI Background Tasks** - Async processing

### Frontend
- **React** + **TypeScript** - UI framework
- **Vite** - Build tool
- **Tailwind CSS** - Styling
- **React Router** - Routing
- **Axios** - HTTP client

## Prerequisites

- Docker and Docker Compose
- Python 3.11+ (for local development)
- Node.js 18+ (for local development)
- OpenAI API key (for LLM features)

## Quick Start

1. **Clone and navigate to the project:**
   ```bash
   cd AudioProject
   ```

2. **Create environment file:**
   ```bash
   cp .env.example .env
   ```

3. **Edit `.env` and add your OpenAI API key:**
   ```env
   LLM_API_KEY=your_openai_api_key_here
   ```

4. **Start services with Docker Compose:**
   ```bash
   docker-compose up -d
   ```

   This will start:
   - PostgreSQL database
   - Redis (for future Celery integration)
   - MinIO (S3-compatible storage)
   - Backend API (http://localhost:8000)
   - Frontend (http://localhost:5173)

5. **Initialize the database:**
   ```bash
   docker-compose exec backend python -c "from app.database import init_db; init_db()"
   ```

6. **Access the application:**
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs
   - MinIO Console: http://localhost:9001 (minioadmin/minioadmin)

## Local Development (Without Docker)

### Backend

1. **Create virtual environment:**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up PostgreSQL:**
   - Install PostgreSQL locally or use Docker:
     ```bash
     docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=postgres postgres:15
     ```

4. **Configure environment:**
   - Copy `.env.example` to `.env` in the project root
   - Update database URL and other settings

5. **Initialize database:**
   ```bash
   python -c "from app.database import init_db; init_db()"
   ```

6. **Run the server:**
   ```bash
   uvicorn app.main:app --reload
   ```

### Frontend

1. **Install dependencies:**
   ```bash
   cd frontend
   npm install
   ```

2. **Run dev server:**
   ```bash
   npm run dev
   ```

## Project Structure

```
AudioProject/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app entry point
│   │   ├── config.py            # Configuration management
│   │   ├── database.py          # Database connection
│   │   ├── models.py            # SQLAlchemy models
│   │   ├── schemas.py           # Pydantic schemas
│   │   ├── routes/
│   │   │   ├── meetings.py      # Meeting endpoints
│   │   │   └── tasks.py         # Task endpoints
│   │   └── services/
│   │       ├── storage.py        # S3/local storage service
│   │       ├── ai_client.py      # AI abstraction layer
│   │       └── processing.py    # Background processing
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.tsx              # Main app component
│   │   ├── pages/
│   │   │   ├── Dashboard.tsx    # Meetings list
│   │   │   ├── NewMeeting.tsx   # Upload form
│   │   │   └── MeetingDetail.tsx # Meeting details
│   │   ├── components/
│   │   │   └── Layout.tsx       # Layout wrapper
│   │   ├── api/                 # API client functions
│   │   └── types/               # TypeScript types
│   ├── Dockerfile
│   └── package.json
├── docker-compose.yml
├── .env.example
└── README.md
```

## API Endpoints

### Meetings
- `POST /api/meetings` - Create meeting and upload audio
- `GET /api/meetings` - List meetings
- `GET /api/meetings/{id}` - Get meeting details
- `GET /api/meetings/{id}/tasks` - Get meeting tasks
- `GET /api/meetings/{id}/transcript` - Get transcript
- `GET /api/meetings/{id}/export/email` - Export as email
- `GET /api/meetings/{id}/export/csv` - Export tasks as CSV

### Tasks
- `PATCH /api/tasks/{id}` - Update task

See full API documentation at http://localhost:8000/docs

## Configuration

Key environment variables:

- `DATABASE_URL` - PostgreSQL connection string
- `LLM_API_KEY` - OpenAI API key
- `LLM_MODEL` - Model to use (default: gpt-4-turbo-preview)
- `WHISPER_MODEL` - Whisper model size (tiny, base, small, medium, large)
- `S3_ENDPOINT_URL` - S3 endpoint (use http://localhost:9000 for MinIO)
- `USE_S3` - Set to false to use local file storage

## Usage

1. **Upload a Meeting:**
   - Click "New Meeting" on the dashboard
   - Enter meeting title and optional participants
   - Upload an audio file (MP3, WAV, or M4A)
   - Wait for processing to complete

2. **View Results:**
   - Once processing is complete, view the meeting detail page
   - See summary, decisions, and action items
   - Edit tasks inline (click on any field)
   - Toggle task status (open/done)

3. **Export:**
   - Copy summary to clipboard
   - Export via email (opens mailto link)
   - Download tasks as CSV

## Testing

### Backend Tests
```bash
cd backend
pytest
```

### Frontend Tests
```bash
cd frontend
npm test
```

## Troubleshooting

**Processing fails:**
- Check that OpenAI API key is set correctly
- Verify audio file format is supported
- Check backend logs: `docker-compose logs backend`

**Database connection errors:**
- Ensure PostgreSQL is running
- Verify DATABASE_URL in .env

**File upload issues:**
- Check MinIO is running (http://localhost:9001)
- Verify S3 credentials in .env

## Future Enhancements

- User authentication (currently uses demo user)
- Speaker diarization for multi-speaker meetings
- Real-time processing status updates via WebSockets
- Email integration for sending summaries
- Calendar integration for due dates
- Search and filtering for meetings
- Batch processing for multiple files

## License

MIT

## Contributing

Contributions welcome! Please open an issue or submit a pull request.

