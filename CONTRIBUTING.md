# 🤝 Contributing to Documentation Agent

Thank you for your interest in contributing to Documentation Agent! This guide will help you get started and make meaningful contributions to the project.

## 🎯 Areas Where We Need Help

### 🔥 High Priority Contributions

#### 1. **AI Model Integration** 
*Skill Level: Intermediate-Advanced*
- **What we need**: Support for additional local AI models
- **Technologies**: Python, Ollama, Hugging Face Transformers
- **Tasks**:
  - Add Mistral, CodeLlama, and other model support
  - Implement model-specific prompt templates
  - Create model performance benchmarks
  - Add streaming response capabilities

#### 2. **Computer Vision & OCR**
*Skill Level: Advanced*
- **What we need**: Better document understanding
- **Technologies**: OpenCV, Detectron2, PyTesseract, PIL
- **Tasks**:
  - Improve table detection and extraction
  - Add handwriting recognition
  - Enhance figure/diagram recognition
  - Multi-language OCR support

#### 3. **Document Processing Pipeline**
*Skill Level: Intermediate*
- **What we need**: Support for more file formats
- **Technologies**: PyMuPDF, python-docx, openpyxl
- **Tasks**:
  - Add DOCX, PPTX, XLSX support
  - Implement better text formatting preservation
  - Create document structure analysis
  - Add batch processing capabilities

#### 4. **Frontend Development**
*Skill Level: Beginner-Intermediate*
- **What we need**: Better user experience
- **Technologies**: Streamlit, HTML/CSS, JavaScript
- **Tasks**:
  - Drag-and-drop file upload interface
  - Real-time processing progress bars
  - Document preview functionality
  - Mobile-responsive design

#### 5. **API & Backend**
*Skill Level: Intermediate*
- **What we need**: Robust backend features
- **Technologies**: FastAPI, SQLAlchemy, Redis
- **Tasks**:
  - Add user authentication system
  - Implement job queuing with persistence
  - Create admin dashboard
  - Add rate limiting and monitoring

## 🚀 Getting Started

### 1. Development Environment Setup

```bash
# Fork and clone the repository
git clone https://github.com/yourusername/documentation_agent.git
cd documentation_agent

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
cd backend
pip install -r requirements.txt
pip install -r requirements-dev.txt  # Development dependencies

# Install pre-commit hooks
pre-commit install
```

### 2. Development Dependencies

Create `backend/requirements-dev.txt`:
```txt
pytest>=7.0.0
pytest-asyncio>=0.21.0
black>=23.0.0
isort>=5.12.0
flake8>=6.0.0
mypy>=1.0.0
pre-commit>=3.0.0
httpx>=0.24.0  # For testing FastAPI
```

### 3. Code Quality Setup

Create `.pre-commit-config.yaml` in root:
```yaml
repos:
  - repo: https://github.com/psf/black
    rev: 23.7.0
    hooks:
      - id: black
        language_version: python3
  
  - repo: https://github.com/pycqa/isort
    rev: 5.12.0
    hooks:
      - id: isort
        args: ["--profile", "black"]
  
  - repo: https://github.com/pycqa/flake8
    rev: 6.0.0
    hooks:
      - id: flake8
        args: [--max-line-length=88, --extend-ignore=E203]
```

## 📋 Development Workflow

### 1. Creating a New Feature

```bash
# Create feature branch
git checkout -b feature/your-feature-name

# Make your changes
# ... code, test, commit ...

# Format code
black .
isort .
flake8 .

# Run tests
pytest

# Commit with descriptive message
git commit -m "feat: add support for DOCX files

- Implement docx parser in document_parser.py
- Add tests for docx processing
- Update API to handle docx uploads
- Add error handling for corrupted files"

# Push and create PR
git push origin feature/your-feature-name
```

### 2. Commit Message Convention

We use [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>[optional scope]: <description>

[optional body]

[optional footer(s)]
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation only changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

**Examples:**
```
feat(ai): add Mistral model support
fix(ocr): handle empty text blocks gracefully
docs(readme): update installation instructions
test(api): add integration tests for upload endpoint
```

## 🧪 Testing Guidelines

### 1. Writing Tests

Create tests in `backend/tests/`:
```python
# tests/test_document_processing.py
import pytest
from pathlib import Path
from backend.pipeline import process_document

@pytest.fixture
def sample_pdf():
    return Path(__file__).parent / "fixtures" / "sample.pdf"

def test_process_document_basic(sample_pdf):
    result = process_document(str(sample_pdf), "test_job_123")
    
    assert "out_dir" in result
    assert "pdf" in result
    assert Path(result["pdf"]).exists()

@pytest.mark.asyncio
async def test_upload_endpoint(client):
    with open("tests/fixtures/sample.pdf", "rb") as f:
        response = await client.post(
            "/upload/",
            files={"file": ("test.pdf", f, "application/pdf")}
        )
    
    assert response.status_code == 200
    assert "task_id" in response.json()
```

### 2. Running Tests

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_pipeline.py

# Run with coverage
pytest --cov=backend --cov-report=html

# Run tests with specific markers
pytest -m "not slow"  # Skip slow tests
```

## 🏗️ Architecture Guidelines

### 1. Project Structure

```
documentation_agent/
├── backend/
│   ├── app.py              # FastAPI main application
│   ├── pipeline.py         # Document processing pipeline
│   ├── rewrite.py          # AI text rewriting
│   ├── image_gen.py        # AI image generation
│   ├── ocr_utils.py        # OCR functionality
│   ├── layout_extract.py   # Layout detection
│   ├── renderer.py         # PDF rendering
│   ├── models/             # Data models
│   ├── services/           # Business logic services
│   ├── utils/              # Utility functions
│   └── tests/              # Test suite
├── frontend/
│   ├── streamlit_app.py    # Main Streamlit app
│   ├── components/         # Reusable components
│   └── pages/              # Multi-page app structure
├── detectron2/             # Computer vision models
├── docs/                   # Documentation
└── scripts/                # Utility scripts
```

### 2. Adding New AI Models

1. **Create model interface** in `backend/services/ai_service.py`:
```python
class AIModelInterface:
    def rewrite_text(self, text: str, context: dict) -> str:
        raise NotImplementedError
    
    def generate_image(self, prompt: str) -> str:
        raise NotImplementedError

class MistralModel(AIModelInterface):
    def __init__(self, api_key: str):
        self.client = MistralClient(api_key)
    
    def rewrite_text(self, text: str, context: dict) -> str:
        # Implementation here
        pass
```

2. **Register model** in `backend/rewrite.py`:
```python
def get_available_models():
    models = []
    if os.getenv("OLLAMA_URL"):
        models.append(OllamaModel())
    if os.getenv("MISTRAL_API_KEY"):
        models.append(MistralModel(os.getenv("MISTRAL_API_KEY")))
    return models
```

3. **Add configuration** in `.env`:
```env
MISTRAL_API_KEY=your_key_here
MISTRAL_MODEL=mistral-7b-instruct
```

### 3. Code Style Guidelines

#### Python Code Style
```python
# Good: Clear, descriptive names
def extract_text_blocks_from_image(image_path: str, confidence_threshold: float = 0.5) -> List[TextBlock]:
    """
    Extract text blocks from an image using OCR.
    
    Args:
        image_path: Path to the image file
        confidence_threshold: Minimum confidence score for text detection
        
    Returns:
        List of detected text blocks with position and content
        
    Raises:
        OCRError: If image processing fails
    """
    pass

# Good: Type hints and documentation
class DocumentProcessor:
    def __init__(self, config: ProcessingConfig):
        self.config = config
        self.ocr_engine = self._initialize_ocr()
    
    def process(self, document_path: Path) -> ProcessingResult:
        pass
```

#### Error Handling
```python
# Good: Specific exceptions and graceful fallbacks
try:
    result = process_with_ollama(text)
except OllamaTimeoutError:
    logger.warning("Ollama timed out, falling back to Gemini")
    result = process_with_gemini(text)
except Exception as e:
    logger.error(f"AI processing failed: {e}")
    result = simple_fallback(text)
```

## 🎨 UI/UX Contributions

### Frontend Development with Streamlit

```python
# Good: Organized, component-based structure
def render_upload_section():
    st.header("📄 Document Upload")
    
    uploaded_file = st.file_uploader(
        "Choose a document",
        type=['pdf', 'docx', 'pptx'],
        help="Maximum file size: 50MB"
    )
    
    if uploaded_file:
        return process_upload(uploaded_file)

def render_processing_status(task_id: str):
    with st.spinner("Processing document..."):
        status = check_task_status(task_id)
        
        if status["status"] == "processing":
            st.progress(status.get("progress", 0))
        elif status["status"] == "completed":
            st.success("✅ Processing complete!")
            st.download_button(
                "Download Result",
                data=get_result_file(task_id),
                file_name=f"regenerated_{task_id}.pdf"
            )
```

## 🔧 Advanced Contributions

### 1. Performance Optimization

```python
# Caching expensive operations
from functools import lru_cache

@lru_cache(maxsize=128)
def detect_layout(image_hash: str) -> List[LayoutBlock]:
    # Cache layout detection results
    pass

# Async processing
async def process_multiple_documents(documents: List[Path]) -> List[ProcessingResult]:
    tasks = [process_document_async(doc) for doc in documents]
    return await asyncio.gather(*tasks)
```

### 2. Monitoring and Logging

```python
# Structured logging
import structlog

logger = structlog.get_logger(__name__)

def process_document(doc_path: str, job_id: str):
    logger.info("Starting document processing", 
                job_id=job_id, 
                file_size=Path(doc_path).stat().st_size)
    
    try:
        result = do_processing(doc_path)
        logger.info("Processing completed successfully", 
                   job_id=job_id, 
                   pages_processed=result["page_count"])
        return result
    except Exception as e:
        logger.error("Processing failed", 
                    job_id=job_id, 
                    error=str(e))
        raise
```

## 📖 Documentation Contributions

### 1. Code Documentation

```python
def extract_layout_from_image(image_path: str) -> List[Dict[str, Any]]:
    """
    Extract layout elements from document image using computer vision.
    
    Uses Detectron2 model to identify text blocks, figures, tables, and other
    document elements with bounding box coordinates.
    
    Args:
        image_path: Absolute path to the image file (PNG, JPG, etc.)
        
    Returns:
        List of layout elements, each containing:
        - type: Element type ('text', 'figure', 'table', etc.)
        - bbox: Bounding box as [x, y, width, height]
        - confidence: Detection confidence score (0-1)
        
    Example:
        >>> elements = extract_layout_from_image("/path/to/page.png")
        >>> print(elements[0])
        {
            'type': 'text',
            'bbox': [100, 50, 400, 200],
            'confidence': 0.95
        }
        
    Raises:
        FileNotFoundError: If image file doesn't exist
        DetectionError: If layout detection fails
    """
```

### 2. API Documentation

Update FastAPI docs with detailed examples:
```python
@app.post("/upload/", response_model=UploadResponse)
async def upload_document(
    file: UploadFile = File(..., description="Document to process (PDF, DOCX, etc.)"),
    target_topic: Optional[str] = Form(None, description="Topic to transform document to"),
    style_guide: Optional[str] = Form(None, description="Writing style guidelines")
) -> UploadResponse:
    """
    Upload and process a document with AI transformation.
    
    This endpoint accepts document files and transforms their content to match
    a specified topic while preserving the original layout and structure.
    
    **Processing Steps:**
    1. Extract text and layout from document
    2. Rewrite content using AI models (Ollama → Gemini fallback)
    3. Generate new images for figures/diagrams
    4. Render new document with transformed content
    
    **Supported Formats:**
    - PDF (.pdf)
    - Microsoft Word (.docx) 
    - PowerPoint (.pptx)
    - Images (.png, .jpg, .jpeg)
    """
```

## 🚀 Release Process

### 1. Version Management

We use [Semantic Versioning](https://semver.org/):
- `MAJOR.MINOR.PATCH` (e.g., 1.2.3)
- Major: Breaking changes
- Minor: New features (backward compatible)
- Patch: Bug fixes

### 2. Release Checklist

Before releasing:
- [ ] All tests pass
- [ ] Documentation updated
- [ ] CHANGELOG.md updated
- [ ] Version bumped in relevant files
- [ ] Security scan completed
- [ ] Performance benchmarks run

## 🏆 Recognition

### Contributor Levels

**🌟 Beginner Contributors**
- Documentation improvements
- UI/UX enhancements
- Bug reports and fixes
- Test coverage improvements

**⭐ Intermediate Contributors** 
- New feature implementations
- Performance optimizations
- API design and development
- Integration with new services

**🏅 Advanced Contributors**
- Architecture decisions
- Core algorithm improvements
- Security and scalability features
- Mentoring other contributors

### Hall of Fame

Contributors who make significant impacts will be:
- Listed in README.md
- Invited to join core team
- Given recognition in release notes
- Offered collaboration opportunities

## 📞 Getting Help

### Communication Channels

- **General Questions**: GitHub Discussions
- **Bug Reports**: GitHub Issues
- **Feature Requests**: GitHub Issues with `enhancement` label
- **Development Chat**: Discord/Slack (link in README)
- **Email**: maintainers@documentation-agent.dev

### Mentorship Program

New contributors can request mentorship for:
- Code review and feedback
- Architecture guidance
- Career development advice
- Open source best practices

## 🤝 Code of Conduct

We are committed to providing a welcoming and inclusive environment. Please:

- Be respectful and constructive in all interactions
- Focus on what is best for the community
- Show empathy towards other community members
- Accept constructive criticism gracefully
- Help newcomers feel welcome

---

**Thank you for contributing to Documentation Agent! 🚀**

*Together, we're building the future of AI-powered document transformation.*