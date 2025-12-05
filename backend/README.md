# Drishtikosh Backend

An AI-powered learning platform backend designed for accessibility across three modes: Blind, ADHD, and Deaf.

## Architecture Overview

- **Framework**: FastAPI (Python 3.11+)
- **Database**: MongoDB
- **Memory Engine**: Memori (with MongoDB backend)
- **LLM**: Gemini 1.5 Pro (Vertex AI)
- **TTS**: Google Cloud Text-to-Speech
- **STT**: Whisper-small (stub for now)

## Quick Start

### Prerequisites

- Python 3.11+
- MongoDB running locally or accessible remotely
- Google Cloud Project with Vertex AI and TTS APIs enabled
- Service account JSON key with appropriate permissions

### Installation

1. **Clone and setup**:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

2. **Clone and install Memori**:
```bash
git clone https://github.com/MemoriLabs/Memori.git
cd Memori
pip install -e .
cd ..
```

3. **Configure environment**:
```bash
cp .env.example .env
# Edit .env with your credentials
```

4. **Run the server**:
```bash
./run_dev.sh
```

The API will be available at `http://localhost:8000`

## API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Modes

### ADHD Mode
- Short, chunked explanations
- Analogies tied to user interests
- Quick recap summaries
- Engaging quiz formats

### Deaf Mode
- Visual-first language
- Clear, structured text
- No audio references
- Comprehensive written summaries

### Blind Mode (Stub)
- Audio-first interaction
- STT/TTS integration (pending implementation)
- Simple, descriptive language

## Database Schema

### Collections

- **users**: User profiles with mode, language, interests
- **sessions**: Learning session tracking
- **resources**: Explanations, videos, quizzes, images
- **quiz_attempts**: Quiz results and scores

## Core Endpoints

### Authentication
- `POST /auth/register` - User registration
- `POST /auth/login` - User login

### Sessions
- `POST /session/start` - Start learning session
- `POST /session/end` - End session

### Brain (Learning)
- `POST /brain/explanation` - Get mode-specific explanations
- `POST /brain/video-explanation` - Explain video content
- `POST /brain/image` - Generate image prompts
- `POST /brain/quiz` - Generate quizzes

### Blind Mode
- `POST /session/{id}/blind-assistant` - Voice interaction (stub)

## Development

### Project Structure

```
backend/
├── app/
│   ├── main.py              # FastAPI app
│   ├── core/                # Configuration & logging
│   ├── db/                  # Database & Memori
│   ├── models/              # Data models
│   ├── schemas/             # Pydantic schemas
│   ├── services/            # Business logic
│   ├── routes/              # API endpoints
│   └── utils/               # Helpers & prompts
├── Memori/                  # Git submodule
└── requirements.txt
```

## License

Proprietary - Drishtikosh Project
