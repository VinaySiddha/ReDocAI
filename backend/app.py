# backend/app.py
from fastapi import FastAPI, UploadFile, File, BackgroundTasks
from fastapi.responses import FileResponse
from pipeline import process_document
from ocr_utils import check_tesseract
import shutil
from pathlib import Path
import uuid
import asyncio
from typing import Dict
import os

app = FastAPI()

# Simple in-memory task storage (replace with database in production)
task_results: Dict[str, Dict] = {}

# Check Tesseract availability at startup
@app.on_event("startup")
async def startup_event():
    if check_tesseract():
        print("✅ Tesseract OCR is available - full OCR functionality enabled")
    else:
        print("⚠️  Tesseract OCR not found - using placeholder text instead")
        print("   To install Tesseract, see: install_tesseract.md")
        print("   Application will still work with placeholder content")

def process_document_task(file_path: str, task_id: str):
    """Process document and store result in memory"""
    try:
        print(f"Processing file: {file_path}")
        result = process_document(file_path, task_id)  # Pass task_id as job_id
        print("Processing done ✅")
        task_results[task_id] = {"status": "completed", "result": result}
    except Exception as e:
        print(f"Processing failed: {e}")
        task_results[task_id] = {"status": "failed", "error": str(e)}

@app.post("/upload/")
async def upload(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    save_path = Path("uploads") / file.filename
    save_path.parent.mkdir(exist_ok=True)
    with open(save_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    # Generate unique task ID and use FastAPI BackgroundTasks
    task_id = str(uuid.uuid4())
    task_results[task_id] = {"status": "processing"}
    background_tasks.add_task(process_document_task, str(save_path), task_id)
    return {"task_id": task_id}

@app.get("/task/{task_id}")
async def get_task_status(task_id: str):
    """Get task status and result"""
    return task_results.get(task_id, {"status": "not_found"})

@app.get("/status")
async def get_system_status():
    """Get system and AI service status"""
    import os
    import requests
    
    # Check Ollama availability
    ollama_url = os.getenv("OLLAMA_URL", "http://localhost:11434")
    ollama_model = os.getenv("OLLAMA_MODEL", "llama3:8b")
    ollama_available = False
    ollama_models = []
    
    try:
        response = requests.get(f"{ollama_url}/api/tags", timeout=5)
        if response.status_code == 200:
            ollama_available = True
            models_data = response.json()
            ollama_models = [model["name"] for model in models_data.get("models", [])]
    except Exception as e:
        print(f"Ollama check failed: {e}")
    
    # Check Gemini availability
    gemini_available = bool(os.getenv("GEMINI_API_KEY"))
    
    # Check OpenAI availability
    openai_available = bool(os.getenv("OPENAI_API_KEY"))
    
    # Check other dependencies
    try:
        import pytesseract
        pytesseract.get_tesseract_version()
        tesseract_available = True
    except:
        tesseract_available = False
    
    try:
        from diffusers import StableDiffusionPipeline
        sd_available = True
    except:
        sd_available = False
    
    return {
        "status": "running",
        "ai_services": {
            "ollama": {
                "available": ollama_available, 
                "url": ollama_url,
                "model": ollama_model,
                "available_models": ollama_models,
                "features": ["text_rewrite", "caption_enhancement"],
                "priority": 1
            },
            "gemini": {
                "available": gemini_available, 
                "features": ["text_rewrite", "fallback"],
                "priority": 2
            },
            "openai": {"available": openai_available, "features": ["text_rewrite", "image_generation"]},
            "stable_diffusion": {"available": sd_available, "features": ["image_generation"]},
        },
        "dependencies": {
            "tesseract_ocr": tesseract_available,
            "pytorch": sd_available
        },
        "configuration": {
            "target_topic": os.getenv("TARGET_TOPIC", "Not set"),
            "style_guide": os.getenv("STYLE_GUIDE", "Not set")
        }
    }

@app.get("/download/{task_id}")
async def download_document(task_id: str):
    """Download the processed document"""
    task_info = task_results.get(task_id)
    
    if not task_info:
        return {"error": "Task not found"}
    
    if task_info["status"] != "completed":
        return {"error": f"Task not completed. Status: {task_info['status']}"}
    
    # Get the PDF path from the result
    result = task_info.get("result", {})
    pdf_path = result.get("pdf")
    
    if not pdf_path or not os.path.exists(pdf_path):
        return {"error": "Generated document not found"}
    
    # Return the file for download
    filename = f"{task_id}_regenerated.pdf"
    return FileResponse(
        path=pdf_path,
        filename=filename,
        media_type='application/pdf'
    )

@app.get("/tasks/")
async def list_tasks():
    """List all tasks for debugging"""
    return {"tasks": task_results}
