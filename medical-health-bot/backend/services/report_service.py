"""
Report Service - PDF/Image text extraction and AI analysis
"""

import os
import json
from typing import Dict, Any


def extract_text_from_file(file_path: str) -> str:
    """Extract text from uploaded file (PDF or image)"""
    ext = os.path.splitext(file_path)[1].lower()
    text = ""
    
    # Try PDF extraction
    if ext == ".pdf":
        try:
            import fitz  # PyMuPDF
            with fitz.open(file_path) as doc:
                for page in doc:
                    text += page.get_text()
        except ImportError:
            text = "[PDF extraction requires PyMuPDF. Install with: pip install PyMuPDF]"
        except Exception as e:
            text = f"[Could not extract PDF: {str(e)}]"
    
    # Try image OCR using Vision API
    elif ext in [".png", ".jpg", ".jpeg", ".bmp", ".tiff"]:
        try:
            import base64
            from services.ai_service import extract_text_from_image_ai
            with open(file_path, "rb") as image_file:
                encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
            text = extract_text_from_image_ai(encoded_string)
        except Exception as e:
            text = f"[Image processing error: {str(e)}]"
    
    # Plain text file
    elif ext in [".txt", ".csv"]:
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()
        except Exception as e:
            text = f"[Could not read file: {str(e)}]"
    
    else:
        text = f"[Unsupported file type: {ext}. Supported: PDF, PNG, JPG, TXT]"
    
    return text.strip()


def analyze_report_text(text: str, ai_service=None) -> Dict[str, Any]:
    """Analyze extracted report text using AI"""
    
    if not text or len(text) < 10:
        return {
            "status": "error",
            "analysis": "No readable content found in the uploaded file.",
            "key_findings": [],
            "recommendations": []
        }
    
    from services.ai_service import analyze_medical_report
    analysis_data = analyze_medical_report(text)
    
    if not analysis_data:
        analysis_data = {
            "summary": _fallback_analysis(text),
            "key_findings": _extract_key_values(text),
            "recommendations": [
                "Consult your doctor for proper interpretation of these results",
                "Keep this report for your medical records",
                "Follow up if any values are outside normal range"
            ]
        }
    
    return {
        "status": "success",
        "analysis": analysis_data.get("summary", ""),
        "extracted_text_length": len(text),
        "key_findings": analysis_data.get("key_findings", []),
        "recommendations": analysis_data.get("recommendations", [])
    }


def _fallback_analysis(text: str) -> str:
    """Simple rule-based analysis when AI is not available"""
    lines = text.split('\n')
    findings = []
    
    keywords = {
        "hemoglobin": ("12-17 g/dL", "anemia"),
        "glucose": ("70-100 mg/dL fasting", "diabetes"),
        "cholesterol": ("<200 mg/dL", "heart disease"),
        "creatinine": ("0.7-1.3 mg/dL", "kidney function"),
        "wbc": ("4,500-11,000/mcL", "infection/immunity"),
        "platelets": ("150,000-400,000/mcL", "clotting"),
        "blood pressure": ("120/80 mmHg", "hypertension"),
        "bilirubin": ("<1.2 mg/dL", "liver function"),
    }
    
    text_lower = text.lower()
    for keyword, (normal_range, related_to) in keywords.items():
        if keyword in text_lower:
            findings.append(f"• **{keyword.title()}** detected — Normal range: {normal_range} (related to {related_to})")
    
    if findings:
        summary = "**Report Analysis Summary:**\n\n" + "\n".join(findings)
    else:
        summary = "**Report Received:** Your medical report has been processed. The content appears to be a medical document."
    
    summary += "\n\n⚠️ *This is an automated analysis. Always consult your doctor for accurate interpretation.*"
    return summary


def _extract_key_values(text: str) -> list:
    """Extract numeric values that look like test results"""
    import re
    results = []
    pattern = r'([A-Za-z\s]+):\s*([\d.]+)\s*([a-zA-Z/%]+)?'
    matches = re.findall(pattern, text)
    for match in matches[:10]:
        name = match[0].strip()
        value = match[1]
        unit = match[2] if len(match) > 2 else ""
        if len(name) > 2 and len(name) < 50:
            results.append({"name": name, "value": value, "unit": unit})
    return results