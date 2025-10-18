# Installing Tesseract OCR on Windows

## Option 1: Using Pre-compiled Binary (Recommended)

1. Download Tesseract from: https://github.com/UB-Mannheim/tesseract/wiki
2. Download the latest Windows installer (e.g., `tesseract-ocr-w64-setup-5.3.3.20231005.exe`)
3. Run the installer and follow the installation steps
4. Make sure to check "Add to PATH" during installation

## Option 2: Using Chocolatey (if you have it)

```bash
choco install tesseract
```

## Option 3: Using Conda (if you have it)

```bash
conda install -c conda-forge tesseract
```

## Verify Installation

After installation, restart your terminal and run:

```bash
tesseract --version
```

You should see version information if installed correctly.

## Alternative: Use Without OCR

The application will work without Tesseract installed - it will use placeholder text instead of actual OCR. This is useful for:
- Testing the document processing pipeline
- Development without OCR dependencies
- Quick demonstrations

## Troubleshooting

If you get "tesseract not found" errors:

1. Check if tesseract is in your PATH:
   ```bash
   where tesseract
   ```

2. If installed but not in PATH, you can set the tesseract path in Python:
   ```python
   import pytesseract
   pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
   ```