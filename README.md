# 🚀 FRS Occupancy AI

> **Intelligent Fiber Retention System Analysis with AI-Powered Cable Occupancy Detection**

A modern web application that uses OpenAI Vision AI to analyze FRS (Fiber Retention System) images and estimate cable occupancy percentages. Built with FastAPI backend and React frontend for seamless user experience.

![FRS Occupancy AI](https://img.shields.io/badge/Status-Production%20Ready-brightgreen)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-blue)
![React](https://img.shields.io/badge/Frontend-React%20%2B%20TypeScript-61dafb)
![OpenAI](https://img.shields.io/badge/AI-OpenAI%20Vision-purple)

## ✨ Features

- **🤖 AI-Powered Analysis**: Uses OpenAI Vision models to analyze FRS images
- **📊 Smart Occupancy Estimation**: Automatically calculates cable occupancy percentages
- **🖼️ Multi-Image Support**: Upload multiple images, AI selects the clearest one
- **🎯 User Confirmation**: Review and adjust AI suggestions before saving
- **💾 Persistent Storage**: SQLite database with complete analysis history
- **🎨 Modern UI**: Beautiful drag & drop interface with real-time feedback
- **🔧 Developer Friendly**: Hot reload, comprehensive error handling, CORS ready

## 🏗️ Architecture

```
FRS Occupancy AI/
├── backend/                 # FastAPI server
│   ├── app/
│   │   ├── main.py         # API endpoints & CORS
│   │   ├── ai.py           # OpenAI Vision integration
│   │   ├── models.py       # SQLAlchemy database models
│   │   ├── schemas.py      # Pydantic request/response schemas
│   │   ├── config.py       # Environment configuration
│   │   ├── db.py           # Database connection & session
│   │   └── utils.py        # Image processing utilities
│   ├── uploads/            # Image storage directory
│   ├── frs.db             # SQLite database
│   └── requirements.txt   # Python dependencies
└── frontend/               # React + TypeScript
    ├── src/
    │   ├── App.tsx        # Main application component
    │   ├── App.css        # Styled components
    │   └── api.ts         # Backend API client
    └── package.json       # Node.js dependencies
```

## 🚀 Quick Start

### Prerequisites

- **Python 3.11+**
- **Node.js 18+**
- **OpenAI API Key** (with vision capabilities)

### 1. Clone & Setup

```bash
git clone <repository-url>
cd "FRS Occupancy AI"
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create environment file
cat > .env << EOF
OPENAI_API_KEY=sk-proj-your-actual-key-here
OPENAI_MODEL=gpt-4o-mini
DATABASE_URL=sqlite:///./frs.db
UPLOAD_DIR=uploads
EOF

# Start backend server
uvicorn app.main:app --reload --port 8000
```

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Create environment file
echo "VITE_API_URL=http://localhost:8000" > .env

# Start development server
npm run dev
```

### 4. Access Application

- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## 📖 Usage Guide

### 1. Upload Images
- **Drag & drop** multiple FRS images onto the upload zone
- Or click **"Browse Files"** to select images manually
- Supported formats: JPG, PNG, GIF, WebP

### 2. AI Analysis
- The system automatically selects the clearest image
- OpenAI Vision analyzes the FRS and estimates cable occupancy
- Results show description and suggested percentage

### 3. Review & Confirm
- Review the AI-generated description
- Adjust the occupancy percentage if needed
- Click **"Accept / Save"** to confirm and store results

### 4. View History
- All analyses are stored in the database
- Access via API endpoint: `GET /results`

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/upload` | Upload and analyze FRS images |
| `POST` | `/confirm/{id}` | Confirm/modify occupancy percentage |
| `GET` | `/results` | List all analysis results |
| `GET` | `/health` | Health check endpoint |

### Example API Usage

```bash
# Upload images
curl -X POST http://localhost:8000/upload \
  -F "files=@frs_image1.jpg" \
  -F "files=@frs_image2.jpg"

# Confirm result
curl -X POST http://localhost:8000/confirm/1 \
  -F "confirmed_occupancy=85"

# Get results
curl http://localhost:8000/results
```

## 🛠️ Configuration

### Environment Variables

#### Backend (.env)
```env
OPENAI_API_KEY=sk-proj-your-key-here    # Required: OpenAI API key
OPENAI_MODEL=gpt-4o-mini               # Optional: Vision-capable model
DATABASE_URL=sqlite:///./frs.db        # Optional: Database URL
UPLOAD_DIR=uploads                     # Optional: Image storage directory
```

#### Frontend (.env)
```env
VITE_API_URL=http://localhost:8000     # Backend API URL
```

### Database Schema

```sql
CREATE TABLE frs_results (
    id INTEGER PRIMARY KEY,
    image_path TEXT NOT NULL,
    description TEXT,
    suggested_occupancy REAL,
    confirmed_occupancy REAL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

## 🔧 Development

### Backend Development

```bash
cd backend
source .venv/bin/activate

# Run with auto-reload
uvicorn app.main:app --reload --port 8000

# Run tests (if available)
pytest

# Check code style
black app/
flake8 app/
```

### Frontend Development

```bash
cd frontend

# Start dev server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

### Database Management

```bash
# View all results
sqlite3 backend/frs.db "SELECT * FROM frs_results ORDER BY created_at DESC;"

# Clear all data
sqlite3 backend/frs.db "DELETE FROM frs_results;"

# Reset database
rm backend/frs.db
```

## 🎯 AI Integration

The application uses OpenAI's Vision models to analyze FRS images:

- **Model Selection**: Automatically uses vision-capable models (gpt-4o-mini by default)
- **Image Processing**: Converts images to base64 for API transmission
- **Prompt Engineering**: Structured prompts for consistent analysis
- **Error Handling**: Graceful fallbacks when AI services are unavailable

### AI Analysis Process

1. **Image Selection**: Heuristic algorithm selects clearest image from multiple uploads
2. **Vision Analysis**: OpenAI analyzes cable distribution and free space
3. **Percentage Estimation**: AI estimates occupancy percentage (0-100%)
4. **User Review**: Human validation and adjustment of AI suggestions

## 🚀 Deployment

### Production Setup

1. **Backend Deployment**
   ```bash
   # Install production dependencies
   pip install gunicorn
   
   # Run with Gunicorn
   gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker
   ```

2. **Frontend Deployment**
   ```bash
   npm run build
   # Deploy dist/ folder to your web server
   ```

3. **Environment Configuration**
   - Set production environment variables
   - Configure reverse proxy (nginx)
   - Set up SSL certificates
   - Configure database (PostgreSQL recommended for production)

### Docker Deployment

```dockerfile
# Backend Dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request




