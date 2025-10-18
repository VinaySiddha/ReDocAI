# 📄 Documentation Agent - AI-Powered Document Regeneration

A sophisticated document processing system that uses AI to transform and regenerate documents with new content while preserving layout and structure. Built with computer vision, OCR, and modern AI models.

## 🚀 Features

- **📖 Document Processing**: PDF to image conversion, layout detection, OCR text extraction
- **🤖 AI Content Generation**: Text rewriting using local (Ollama) or cloud (Gemini) AI models
- **🎨 Image Generation**: AI-powered image creation for figures and diagrams
- **📋 Layout Preservation**: Maintains original document structure and formatting
- **🔄 Multi-Model Support**: Flexible AI backend with automatic fallbacks
- **🌐 Web Interface**: Streamlit frontend for easy document uploads
- **🔌 REST API**: FastAPI backend with comprehensive endpoints

## 🏗️ Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Frontend      │    │     Backend      │    │   AI Services   │
│   (Streamlit)   │◄──►│    (FastAPI)     │◄──►│   Ollama/Gemini │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌──────────────────┐
                       │  Document        │
                       │  Processing      │
                       │  Pipeline        │
                       └──────────────────┘
                                │
                    ┌───────────┼───────────┐
                    ▼           ▼           ▼
            ┌──────────┐ ┌──────────┐ ┌──────────┐
            │   OCR    │ │  Layout  │ │  Image   │
            │ (Tesseract)│ │Detection │ │Generation│
            └──────────┘ └──────────┘ └──────────┘
```

## 🛠️ Technology Stack

### Backend
- **FastAPI** - Modern, fast web framework
- **PyMuPDF** - PDF processing without poppler dependency
- **Tesseract OCR** - Text extraction from images
- **Detectron2** - Advanced layout detection and computer vision
- **PIL/OpenCV** - Image processing and manipulation

### AI Models
- **Ollama** - Local AI models (llama3, codellama, etc.)
- **Google Gemini** - Cloud AI fallback
- **Stable Diffusion** - Local image generation (optional)
- **OpenAI DALL-E** - Cloud image generation (optional)

### Frontend
- **Streamlit** - Interactive web interface
- **Python** - Full-stack Python development

## 📋 Prerequisites

### System Requirements
- **Python 3.8+**
- **4GB+ RAM** (8GB+ recommended for AI models)
- **Windows/Linux/MacOS**
- **Optional**: NVIDIA GPU for Stable Diffusion

### Required Software
1. **Tesseract OCR** - For text extraction
2. **Ollama** - For local AI models (recommended)

## 🚀 Quick Start

### 1. Clone Repository
```bash
git clone https://github.com/yourusername/documentation_agent.git
cd documentation_agent
```

### 2. Install Dependencies
```bash
# Backend dependencies
cd backend
pip install -r requirements.txt

# Return to root
cd ..
```

### 3. Install Tesseract OCR

**Windows:**
```bash
# Download from: https://github.com/UB-Mannheim/tesseract/wiki
# Run installer and ensure "Add to PATH" is checked
```

**Linux:**
```bash
sudo apt-get install tesseract-ocr
```

**MacOS:**
```bash
brew install tesseract
```

### 4. Setup Ollama (Recommended)

**Install Ollama:**
- Download from: https://ollama.ai/download
- Follow installation instructions for your OS

**Download AI Model:**
```bash
# Basic model (faster)
ollama pull llama3.2

# Better model (if you have resources)
ollama pull llama3.1:8b
```

### 5. Configure Environment

Create `.env` file in root directory:
```env
# Ollama Configuration (Primary)
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2

# Google Gemini (Fallback - get free key from Google AI Studio)
GEMINI_API_KEY=your_gemini_api_key_here

# Document Processing Settings
TARGET_TOPIC=Modern AI and Machine Learning Systems
STYLE_GUIDE=Use clear, professional language suitable for technical documentation

# Optional: OpenAI (if you prefer)
# OPENAI_API_KEY=your_openai_key_here
```

### 6. Run the Application

**Start Backend:**
```bash
cd backend
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

**Start Frontend (new terminal):**
```bash
cd frontend
streamlit run streamlit_app.py
```

**Access Application:**
- Frontend: http://localhost:8501
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## 📚 API Documentation

### Core Endpoints

#### Upload Document
```http
POST /upload/
Content-Type: multipart/form-data
```

#### Check Status
```http
GET /task/{task_id}
```

#### Download Result
```http
GET /download/{task_id}
```

#### System Status
```http
GET /status
```

### Example Usage
```python
import requests

# Upload document
files = {'file': open('document.pdf', 'rb')}
response = requests.post('http://localhost:8000/upload/', files=files)
task_id = response.json()['task_id']

# Check status
status = requests.get(f'http://localhost:8000/task/{task_id}')
print(status.json())

# Download result (when completed)
result = requests.get(f'http://localhost:8000/download/{task_id}')
```

## 🤝 Contributing

We welcome contributions! This project needs help in several areas:

### 🎯 High Priority Areas

#### 1. **AI Model Integration**
- Add support for more local models (Mistral, CodeLlama, etc.)
- Implement model-specific prompt optimization
- Add streaming responses for better UX

#### 2. **Computer Vision Improvements**
- Enhance layout detection accuracy
- Add table detection and extraction
- Improve figure/image recognition

#### 3. **Document Processing**
- Support for more file formats (DOCX, PPTX, etc.)
- Better text formatting preservation
- Multi-language OCR support

#### 4. **Performance Optimization**
- Implement caching for repeated operations
- Add batch processing capabilities
- Memory usage optimization

#### 5. **User Interface**
- Better progress tracking and visualization
- Drag-and-drop file upload
- Real-time processing status

### 🛠️ Development Areas

#### Backend Development
```bash
# Setup development environment
cd backend
pip install -r requirements.txt
pip install -r requirements-dev.txt  # If exists

# Run tests
pytest tests/

# Code formatting
black .
isort .
```

#### Frontend Development
```bash
# Setup frontend development
cd frontend
pip install streamlit
streamlit run streamlit_app.py --reload
```

#### Adding New AI Models
1. Create new function in `backend/rewrite.py`
2. Add configuration in `.env`
3. Update status endpoint in `app.py`
4. Add tests and documentation

### 📝 Code Style Guidelines

- **Python**: Follow PEP 8, use Black formatter
- **Documentation**: Comprehensive docstrings for all functions
- **Testing**: Unit tests for new features
- **Git**: Descriptive commit messages, feature branches

## 🧪 Testing

```bash
# Run backend tests
cd backend
python -m pytest tests/

# Test API endpoints
python -m pytest tests/test_api.py

# Test document processing
python -m pytest tests/test_pipeline.py
```

## 🔧 Configuration

### Environment Variables
```env
# Core Settings
TARGET_TOPIC=Your desired topic for document transformation
STYLE_GUIDE=Writing style guidelines
DEBUG=true

# AI Service URLs
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2

# API Keys
GEMINI_API_KEY=your_key
OPENAI_API_KEY=your_key

# Processing Settings
MAX_FILE_SIZE=50MB
PROCESSING_TIMEOUT=300
OCR_LANGUAGE=eng
```

### Docker Support (Coming Soon)
```bash
# Build and run with Docker
docker-compose up --build

# Development with hot reload
docker-compose -f docker-compose.dev.yml up
```

## 🐛 Troubleshooting

### Common Issues

**Tesseract not found:**
```bash
# Verify installation
tesseract --version

# Set path manually (if needed)
export TESSERACT_PATH=/usr/local/bin/tesseract
```

**Ollama connection failed:**
```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Restart Ollama
ollama serve
```

**Memory issues:**
- Use smaller AI models (3B instead of 7B+)
- Reduce image processing resolution
- Process documents in batches

## 📊 Performance Tips

### For Local Development
- Use `llama3.2` (smaller, faster)
- Reduce OCR DPI settings
- Enable image caching

### For Production
- Use GPU acceleration for Stable Diffusion
- Implement Redis caching
- Load balance multiple Ollama instances

## 🌟 Roadmap

### Short Term (1-3 months)
- [ ] Docker containerization
- [ ] Batch processing support
- [ ] More file format support
- [ ] Better error handling

### Medium Term (3-6 months)
- [ ] Web-based model management
- [ ] Advanced layout analysis
- [ ] Multi-language support
- [ ] Plugin system for custom processors

### Long Term (6+ months)
- [ ] Cloud deployment guides
- [ ] Enterprise features
- [ ] Mobile app support
- [ ] Advanced AI training pipelines

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Detectron2** team at Facebook AI Research
- **Ollama** team for local AI infrastructure
- **FastAPI** and **Streamlit** communities
- All contributors and testers

## 📞 Support

### Getting Help
- 📋 **Issues**: [GitHub Issues](https://github.com/yourusername/documentation_agent/issues)
- 💬 **Discussions**: [GitHub Discussions](https://github.com/yourusername/documentation_agent/discussions)
- 📧 **Email**: your-email@example.com

### Contributing Guidelines
1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

---

**Made with ❤️ by the Documentation Agent Team**

*Transform any document into any topic with the power of AI!*