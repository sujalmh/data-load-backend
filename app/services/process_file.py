# import fitz  # PyMuPDF
# import pdfplumber
# import tempfile
# import os
# import pandas as pd
# from typing import List, Dict
# from uuid import uuid4
# import math
# from pdf2image import convert_from_path
# import pytesseract
# from doctr.models import ocr_predictor
# from doctr.io import DocumentFile

# os.environ["TORCH_HOME"] = "data/.torch"

# def detect_table_pages_from_images(pdf_path):
#     # Load OCR model (once globally in practice for efficiency)
#     model = ocr_predictor(pretrained=True)
    
#     # Load and process PDF
#     doc = DocumentFile.from_pdf(pdf_path)
#     result = model(doc)

#     table_pages = 0
#     total_pages = len(result.pages)

#     for page in result.pages:
#         row_blocks = 0
#         for block in page.blocks:
#             lines = block.lines
#             if len(lines) >= 2 and all(len(line.words) >= 3 for line in lines[:2]):
#                 # If at least two rows have at least 3 words: likely table
#                 row_blocks += 1
#         if row_blocks >= 1:
#             table_pages += 1

#     return table_pages, total_pages

# def extract_text(filepath: str) -> List[str]:
#     """
#     Extracts plain text from all pages of a PDF.
#     Returns a list of text chunks.
#     """
#     text_chunks = []
#     with pdfplumber.open(filepath) as pdf:
#         for page in pdf.pages:
#             text = page.extract_text()
#             if text:
#                 text_chunks.append(text)
#     return text_chunks

# def extract_tables(filepath: str) -> List[Dict]:
#     """
#     Extracts tables from PDF and converts them to markdown.
#     Returns a list of dicts: { page: int, markdown: str, dataframe: pd.DataFrame }
#     """
#     extracted = []
#     with pdfplumber.open(filepath) as pdf:
#         for i, page in enumerate(pdf.pages):
#             tables = page.extract_tables()
#             for table in tables:
#                 df = pd.DataFrame(table[1:], columns=table[0])
#                 markdown = df.to_markdown(index=False)
#                 extracted.append({
#                     "page": i + 1,
#                     "markdown": markdown,
#                     "dataframe": df
#                 })
#     return extracted

# def extract_images(filepath: str) -> List[Dict]:
#     """
#     Extracts images and graphs from PDF pages.
#     Saves them temporarily and returns their metadata.
#     """
#     output_dir = "data/images"
#     os.makedirs(output_dir, exist_ok=True)

#     images = []
#     doc = fitz.open(filepath)

#     for i in range(doc.page_count):
#         page = doc.load_page(i)
#         images_on_page = page.get_images(full=True)
#         for j, img in enumerate(images_on_page):
#             xref = img[0]
#             base_image = doc.extract_image(xref)
#             img_bytes = base_image["image"]
#             ext = base_image["ext"]
#             image_id = f"{uuid4().hex}.{ext}"
#             image_path = os.path.join(output_dir, image_id)

#             with open(image_path, "wb") as f:
#                 f.write(img_bytes)

#             images.append({
#                 "file_id": image_id,
#                 "page": i + 1,
#                 "path": image_path
#             })

#     return images

# def assess_pdf_quality(filepath):
#     def is_flat_pdf(pdf):
#         extracted_text = [page.extract_text() for page in pdf.pages]
#         non_empty_pages = sum(1 for t in extracted_text if t and len(t.strip()) > 30)
#         return non_empty_pages / len(pdf.pages) < 0.3, extracted_text

#     def extract_text_ocr(pdf_path):
#         images = convert_from_path(pdf_path)
#         text = [pytesseract.image_to_string(img) for img in images]
#         return "\n".join(text), len(text)

#     def compute_parse_accuracy(text, total_pages):
#         lines = text.splitlines()
#         usable_pages_estimate = sum(1 for i in range(0, len(lines), 20) if len(lines[i].strip()) > 10)
#         accuracy = min(1.0, usable_pages_estimate / total_pages)
#         return round(accuracy * 3, 0)

#     def compute_completeness(text, total_pages, min_words_per_page=10):
#         total_words = len(text.split())
#         estimated_min = total_pages * min_words_per_page
#         if estimated_min == 0:
#             return 0.0
#         completeness = min(1.0, total_words / estimated_min)
#         return round(completeness * 3, 0)

#     def compute_format_consistency(text):
#         lines = text.splitlines()
#         if not lines:
#             return 0.0
#         short_lines = sum(1 for l in lines if len(l.strip()) < 5)
#         consistency = 1.0 - min(1.0, short_lines / len(lines))
#         return round(consistency * 3, 0)

#     def classify_pdf(pdf, is_flat, full_text):
#         total_pages = len(pdf.pages)
#         table_pages = 0

#         if is_flat:
#             table_pages, total_pages_ocr = detect_table_pages_from_images(filepath)
#         else:
#             table_pages = 0
#             for page in pdf.pages:
#                 tables = page.extract_tables()
#                 if tables and any(any(cell for row in table for cell in row) for table in tables):
#                     table_pages += 1


#         table_ratio = table_pages / total_pages if total_pages > 0 else 0

#         if is_flat:
#             return "unstructured"
#         elif table_ratio >= 0.8:
#             return "structured"
#         elif table_ratio >= 0.3:
#             return "semi-structured"
#         else:
#             return "unstructured"

#     # Main logic
#     with pdfplumber.open(filepath) as pdf:
#         total_pages = len(pdf.pages)
#         is_flat, native_text_list = is_flat_pdf(pdf)

#         if is_flat:
#             full_text, page_count = extract_text_ocr(filepath)
#         else:
#             full_text = "\n".join(native_text_list)

#         parse_accuracy = compute_parse_accuracy(full_text, total_pages)
#         completeness = compute_completeness(full_text, total_pages)
#         format_consistency = compute_format_consistency(full_text)
#         file_type = classify_pdf(pdf, is_flat, full_text)

#     final_score = round((parse_accuracy + completeness + format_consistency) / 3, 2)
    
#     return filepath.split("/")[-1], final_score, parse_accuracy, completeness, format_consistency, file_type, is_flat

# def extract_pdf_contents(filepath: str) -> Dict:
#     """
#     Extract text, tables (as markdown), and images from a PDF file.
#     Returns a dictionary with keys: text, tables, images, classification, quality_score.
#     """

#     text_chunks = extract_text(filepath)
#     tables = extract_tables(filepath)
#     images = extract_images(filepath)
#     filename, score, parse_accuracy, completeness, format_consistency, category, used_ocr = assess_pdf_quality(filepath)
    
#     return {
#         "text": text_chunks,
#         "tables": tables,
#         "images": images,
#         "classification": category,
#         "parse_accuracy": parse_accuracy,
#         "completeness": completeness,
#         "format_consistency": format_consistency,
#     }

# print(extract_pdf_contents("data/pdf-input/IIP_PR_30june25-image.pdf"))

import os
import base64
import time
from mistralai import Mistral
from dotenv import load_dotenv
import re
from datetime import datetime
# Load environment variables
load_dotenv()

MISTRAL_OCR_KEY = os.getenv("MISTRAL_OCR_KEY")
client = Mistral(api_key=MISTRAL_OCR_KEY)
output_dir = "markdown_output" 
os.makedirs(output_dir, exist_ok=True) 

def extract_markdown_from_pdf(file_path):

    if not file_path:
        print(f'Error: Failed to load document {file_path}')
        return False

    with open(file_path, "rb") as f:
        encoded_pdf = base64.b64encode(f.read()).decode("utf-8")
    document = {
        "type": "document_url",
        "document_url": f"data:application/pdf;base64,{encoded_pdf}"
    }
    try:
        ocr_response = client.ocr.process(model="mistral-ocr-latest", document=document, include_image_base64=False)
        time.sleep(1)  # prevent rate limiting
        pages = ocr_response.pages if hasattr(ocr_response, "pages") else ocr_response
        all_markdown = ""
        for i, page in enumerate(pages):
            markdown = page.markdown
            all_markdown += markdown + "\n\n"

        file_name = os.path.basename(file_path)
        base_name, _ = os.path.splitext(file_name)
        output_file_path = os.path.join(output_dir, f"{base_name}.md")
        with open(output_file_path, "w", encoding="utf-8") as output_file:
            output_file.write(all_markdown)
        
        print(f"Extracted all markdown from {file_path} to {output_file_path}")
        return all_markdown  # Return a single entry

    except Exception as e:
        print(f"Error processing {file_path}: {e}")
        return None

    
def categorize_structure(md):
    total_lines = 0
    table_lines = 0

    lines = md.split('\n')
    total_lines += len(lines)
    table_lines += sum(1 for line in lines if '|' in line)

    if total_lines == 0:
        return "Unstructured"

    print("Table lines:", table_lines)
    print("Total lines:", total_lines)

    ratio = table_lines / total_lines
    if ratio > 0.5:
        return "Structured"
    elif 0.2 <= ratio <= 0.5:
        return "Semi-Structured"
    return "Unstructured"

def check_parse_quality(markdown):
    lines = markdown.split('\n')
    table_lines = [line for line in lines if '|' in line]
    valid_rows = [line for line in table_lines if line.count('|') >= 3]

    if len(valid_rows) >= 5:
        return 3  # High quality
    elif len(valid_rows) >= 3:
        return 2
    elif len(valid_rows) >= 1:
        return 1
    return 0

def check_format_consistency(markdown):
    table_lines = [line for line in markdown.split('\n') if '|' in line]
    header_lines = [line for line in markdown.split('\n') if line.strip().startswith('#')]
    list_lines = [line for line in markdown.split('\n') if line.strip().startswith(('-', '*'))]

    count = sum([
        1 if len(table_lines) > 1 else 0,
        1 if len(header_lines) > 0 else 0,
        1 if len(list_lines) > 1 else 0,
    ])
    return count  # 0 to 3 scale

def check_completeness(markdown):
    lines = markdown.strip().split('\n')
    non_empty_lines = [line for line in lines if line.strip()]
    print("Total lines:", len(lines))
    print("Non-empty lines:", len(non_empty_lines))
    ratio = len(non_empty_lines) / len(lines) if len(lines) > 0 else 0
    print("Completeness ratio:", ratio)
    if ratio >= 0.8:
        return 3  # Complete
    elif ratio >= 0.5:
        return 2
    elif ratio >= 0.2:
        return 1
    return 0  # Incomplete

def process_pdf(file_path):
    file_name = os.path.basename(file_path)
    base_name, _ = os.path.splitext(file_name)
    markdown_path = os.path.join(output_dir, f"{base_name}.md")

    markdown_result = None

    if os.path.exists(markdown_path):
        print(f"Using cached markdown file: {markdown_path}")
        with open(markdown_path, "r", encoding="utf-8") as f:
            markdown_result = f.read()
    else:
        markdown_result = extract_markdown_from_pdf(file_path)
        if not markdown_result:
            return None

    quality_scores = check_parse_quality(markdown_result)
    completeness_scores = check_completeness(markdown_result)
    format_scores = check_format_consistency(markdown_result)

    structure = categorize_structure(markdown_result)

    return {
        "file": file_path,
        "structure": structure,
        "avg_parse_quality": round(quality_scores, 2),
        "avg_completeness": round(completeness_scores, 2),
        "avg_format_consistency": round(format_scores, 2)
    }