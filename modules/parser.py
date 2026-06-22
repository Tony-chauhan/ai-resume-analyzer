"""Resume file parser — extracts clean text from PDF, DOCX, and TXT files.
For vector/outlined-font PDFs (no text objects), falls back to Vision OCR via OpenRouter."""

import os
import re
import traceback


def extract_text(file_path: str) -> str:
    ext = os.path.splitext(file_path)[1].lower()
    if ext == '.pdf':
        return _from_pdf(file_path)
    elif ext == '.docx':
        return _from_docx(file_path)
    elif ext == '.txt':
        for enc in ('utf-8', 'latin-1', 'cp1252'):
            try:
                with open(file_path, 'r', encoding=enc, errors='ignore') as f:
                    t = f.read()
                if t.strip():
                    return t
            except Exception:
                pass
    return ''


def _from_pdf(file_path: str) -> str:
    # ── 1. pdfplumber ─────────────────────────────────────────────────────────
    try:
        import pdfplumber
        parts = []
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                t = page.extract_text()
                if t:
                    parts.append(t)
        result = '\n'.join(parts).strip()
        if result:
            return result
    except Exception:
        pass

    # ── 2. PyPDF2 ─────────────────────────────────────────────────────────────
    try:
        import PyPDF2
        parts = []
        with open(file_path, 'rb') as f:
            for page in PyPDF2.PdfReader(f).pages:
                t = page.extract_text()
                if t:
                    parts.append(t)
        result = '\n'.join(parts).strip()
        if result:
            return result
    except Exception:
        pass

    # ── 3. PyMuPDF text mode ──────────────────────────────────────────────────
    try:
        import fitz
        parts = []
        with fitz.open(file_path) as doc:
            for page in doc:
                t = page.get_text()
                if t.strip():
                    parts.append(t)
        result = '\n'.join(parts).strip()
        if result:
            return result
    except Exception:
        pass

    # ── 4. Gemini Vision OCR (best for outlined/vector-font PDFs) ────────────
    print('[parser] Standard extractors found no text — trying Gemini Vision OCR...')
    result = _from_pdf_gemini_ocr(file_path)
    if result:
        print(f'[parser] Gemini Vision OCR extracted {len(result)} chars')
        return result

    # ── 5. OpenRouter Vision OCR (backup) ────────────────────────────────────
    print('[parser] Trying OpenRouter Vision OCR...')
    result = _from_pdf_vision_ocr(file_path)
    if result:
        print(f'[parser] OpenRouter Vision OCR extracted {len(result)} chars')
        return result

    print('[parser] All extraction methods failed — PDF may be scanned/protected')
    return ''


def _from_pdf_gemini_ocr(file_path: str) -> str:
    """Render PDF pages as images, send to Gemini Vision for OCR."""
    api_key = os.environ.get('GEMINI_API_KEY', '')
    if not api_key:
        return ''
    try:
        import fitz
        import base64
        from google import genai
        from google.genai import types

        model_name = os.environ.get('GEMINI_MODEL', 'gemini-2.5-flash')
        client = genai.Client(api_key=api_key)

        all_text = []
        with fitz.open(file_path) as doc:
            for page_num, page in enumerate(doc):
                mat = fitz.Matrix(2.0, 2.0)
                pix = page.get_pixmap(matrix=mat)
                img_bytes = pix.tobytes('png')

                try:
                    response = client.models.generate_content(
                        model=model_name,
                        contents=[
                            types.Part.from_bytes(data=img_bytes, mime_type='image/png'),
                            types.Part.from_text(text=
                                'Extract ALL text from this resume page exactly as it appears. '
                                'Include names, contact info, section headings, job titles, dates, '
                                'skills, and bullet points. Output only the raw text, no commentary.'
                            )
                        ]
                    )
                    page_text = response.text.strip()
                    if page_text:
                        all_text.append(page_text)
                        print(f'[parser] Gemini OCR page {page_num + 1}: {len(page_text)} chars')
                except Exception as page_err:
                    print(f'[parser] Gemini OCR page {page_num + 1} failed: {page_err}')

        return '\n\n'.join(all_text)
    except Exception:
        print('[parser] Gemini Vision OCR failed:')
        traceback.print_exc()
        return ''


def _from_pdf_vision_ocr(file_path: str) -> str:
    """Render each PDF page as an image, send to a vision model for OCR."""
    import base64
    import requests

    api_key = os.environ.get('OPENROUTER_API_KEY', '')
    if not api_key:
        print('[parser] No OPENROUTER_API_KEY set — cannot use Vision OCR')
        return ''

    model = os.environ.get('OPENROUTER_VISION_MODEL', 'meta-llama/llama-3.2-11b-vision-instruct:free')

    try:
        import fitz
    except ImportError:
        print('[parser] PyMuPDF not available for Vision OCR')
        return ''

    all_text = []

    try:
        with fitz.open(file_path) as doc:
            for page_num, page in enumerate(doc):
                # Render at 2× (144 DPI) for clear OCR without oversized payload
                mat = fitz.Matrix(2.0, 2.0)
                pix = page.get_pixmap(matrix=mat)
                img_bytes = pix.tobytes('png')
                b64 = base64.b64encode(img_bytes).decode('utf-8')

                payload = {
                    'model': model,
                    'messages': [
                        {
                            'role': 'user',
                            'content': [
                                {
                                    'type': 'image_url',
                                    'image_url': {'url': f'data:image/png;base64,{b64}'}
                                },
                                {
                                    'type': 'text',
                                    'text': (
                                        'This is a resume page. Extract ALL text exactly as it appears, '
                                        'preserving names, contact info, section headings, job titles, '
                                        'dates, skills, and bullet points. '
                                        'Output only the extracted text — no commentary, no markdown fences.'
                                    )
                                }
                            ]
                        }
                    ],
                    'max_tokens': 2048,
                }

                resp = requests.post(
                    'https://openrouter.ai/api/v1/chat/completions',
                    headers={
                        'Authorization': f'Bearer {api_key}',
                        'Content-Type': 'application/json',
                        'HTTP-Referer': 'http://localhost:5000',
                        'X-Title': 'AI Resume Analyzer - Vision OCR',
                    },
                    json=payload,
                    timeout=60,
                )
                resp.raise_for_status()
                page_text = resp.json()['choices'][0]['message']['content'].strip()
                if page_text:
                    all_text.append(page_text)
                    print(f'[parser] Vision OCR page {page_num + 1}: {len(page_text)} chars')

    except Exception:
        print('[parser] Vision OCR failed:')
        traceback.print_exc()
        return ''

    return '\n\n'.join(all_text)


def _from_docx(file_path: str) -> str:
    try:
        import docx
        doc = docx.Document(file_path)
        parts = [p.text for p in doc.paragraphs if p.text.strip()]
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        parts.append(cell.text.strip())
        return '\n'.join(parts)
    except Exception:
        print('[parser] DOCX extraction failed:')
        traceback.print_exc()
        return ''


# ── Contact Information ───────────────────────────────────────────────────────

def extract_contact_info(text: str) -> dict:
    email_re    = r'\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b'
    phone_re    = r'(\+?\d{1,3}[\s\-.]?)?\(?\d{3}\)?[\s\-.]?\d{3}[\s\-.]?\d{4}'
    linkedin_re = r'linkedin\.com/in/[\w\-]+'
    github_re   = r'github\.com/[\w\-]+'
    website_re  = r'https?://(?!linkedin|github)[\w\-.]+\.[a-z]{2,}(?:/\S*)?'

    return {
        'emails':   re.findall(email_re, text),
        'phones':   re.findall(phone_re, text),
        'linkedin': re.findall(linkedin_re, text, re.IGNORECASE),
        'github':   re.findall(github_re, text, re.IGNORECASE),
        'website':  re.findall(website_re, text, re.IGNORECASE),
    }


# ── Section Detection ────────────────────────────────────────────────────────

def detect_sections(text: str) -> dict:
    from .skills_db import SECTION_HEADERS

    sections: dict = {}
    lines   = text.split('\n')
    current = None

    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        line_lower = stripped.lower()
        matched = False
        for section, keywords in SECTION_HEADERS.items():
            if any(line_lower == kw or line_lower.startswith(kw) for kw in keywords):
                if len(stripped) < 60:
                    current = section
                    sections.setdefault(section, [])
                    matched = True
                    break
        if not matched and current:
            sections[current].append(stripped)

    return sections


# ── Name Extraction (heuristic) ──────────────────────────────────────────────

def extract_name(text: str) -> str:
    lines = [l.strip() for l in text.split('\n') if l.strip()]
    for line in lines[:5]:
        if (len(line.split()) in (2, 3)
                and not re.search(r'[@./\d]', line)
                and line[0].isupper()):
            return line
    return ''
