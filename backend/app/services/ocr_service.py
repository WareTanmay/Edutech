import pytesseract
import cv2
import numpy as np
from PIL import Image
import re
import logging
from fuzzywuzzy import fuzz
import os
import io
from pypdf import PdfReader

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Set Tesseract path
tesseract_paths = [
    r'C:\Program Files\Tesseract-OCR\tesseract.exe',
    r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
    r'/usr/bin/tesseract',
    r'/usr/local/bin/tesseract'
]

tesseract_cmd = None
for path in tesseract_paths:
    if os.path.exists(path):
        tesseract_cmd = path
        break

if tesseract_cmd:
    pytesseract.pytesseract.tesseract_cmd = tesseract_cmd
else:
    logger.warning("Tesseract executable not found. OCR for images will fail.")

class OCRService:
    def __init__(self):
        # Compiled regex for better performance
        self.patterns = {
            'aadhaar': r'\b\d{4}\s?\d{4}\s?\d{4}\b',
            'pan': r'\b[A-Z]{5}[0-9]{4}[A-Z]{1}\b',
            'voter_id': r'\b[A-Z]{3}[0-9]{7}\b',
            'driving_license': r'\b[A-Z]{2}[0-9]{2}\s?[0-9]{11}\b',
            'dob': r'\b\d{2}[/-]\d{2}[/-]\d{4}\b',
            'pincode': r'\b\d{6}\b',
            'gender': r'\b(MALE|FEMALE|TRANSGENDER)\b',
            'mobile': r'\b[6-9]\d{9}\b'
        }

    def preprocess_image(self, file_storage):
        """
        Returns a list of images to try OCR on: [Original, Gray, Thresholded]
        """
        images_to_try = []
        try:
            file_bytes = np.frombuffer(file_storage.read(), np.uint8)
            file_storage.seek(0)
            
            original = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
            if original is None:
                return [], False, 0
            
            # 1. Original (converted to RGB for Pillow)
            images_to_try.append(Image.fromarray(cv2.cvtColor(original, cv2.COLOR_BGR2RGB)))

            # 2. Grayscale + Upscale
            gray = cv2.cvtColor(original, cv2.COLOR_BGR2GRAY)
            height, width = gray.shape
            if width < 1000:
                scale = 2
                gray = cv2.resize(gray, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
            images_to_try.append(Image.fromarray(gray))

            # 3. Thresholding (Otsu)
            blur = cv2.GaussianBlur(gray, (5, 5), 0)
            _, thresh = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            images_to_try.append(Image.fromarray(thresh))

            # Check blur
            laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
            is_blurred = laplacian_var < 60 # Conservative threshold
            
            return images_to_try, is_blurred, laplacian_var
            
        except Exception as e:
            logger.error(f"Preprocessing failed: {e}")
            return [], False, 0

    def extract_text(self, file_storage, is_pdf=False):
        """
        Multi-pass extraction to maximize text recovery.
        """
        full_text = ""
        try:
            if is_pdf:
                reader = PdfReader(file_storage)
                raw_text = ""
                for page in reader.pages:
                    raw_text += (page.extract_text() or "") + "\n"
                
                # If text extraction is insufficient (likely scanned PDF), try OCR on images
                if len(raw_text.strip()) < 50:
                    logger.info("PDF text extraction insufficient. Attempting OCR on embedded images.")
                    full_text = ""
                    for page in reader.pages:
                        count = 0
                        for image_file_object in page.images:
                            try:
                                image_data = image_file_object.data
                                image = Image.open(io.BytesIO(image_data))
                                
                                # Convert to RGB if necessary
                                if image.mode != 'RGB':
                                    image = image.convert('RGB')
                                    
                                # Run OCR
                                text = pytesseract.image_to_string(image, config=r'--oem 3 --psm 6')
                                full_text += text + "\n"
                                count += 1
                            except Exception as e:
                                logger.warning(f"Failed to OCR image in PDF: {e}")
                        
                        if count == 0:
                             # If no images found either, keep the raw text
                             full_text += (page.extract_text() or "") + "\n"
                else:
                    full_text = raw_text
            else:
                if not tesseract_cmd:
                    return "TESSERACT_MISSING"
                
                # Get multiple versions of the image
                images, _, _ = self.preprocess_image(file_storage)
                
                # Try OCR on each version until we get a good result
                for img in images:
                    custom_config = r'--oem 3 --psm 6' # Assume block of text
                    text = pytesseract.image_to_string(img, config=custom_config)
                    
                    if len(text.strip()) > 50: # If we got a decent amount of text, stop
                        full_text = text
                        break
                    
                    # If failed, try preserving layout
                    custom_config = r'--oem 3 --psm 3'
                    text_layout = pytesseract.image_to_string(img, config=custom_config)
                    if len(text_layout) > len(full_text):
                        full_text = text_layout

            return full_text
        except Exception as e:
            logger.error(f"Extraction failed: {e}")
            return ""

    def validate_document(self, text, user_data=None):
        result = {
            "status": "verified",
            "extracted_data": {},
            "confidence_score": 0,
            "suggestion": "Document processed."
        }
        
        if text == "TESSERACT_MISSING":
            result["status"] = "error"
            result["suggestion"] = "OCR Engine not found on server."
            return result

        if not text or len(text.strip()) < 5:
            result["status"] = "fake"
            result["suggestion"] = "Image is unclear or blank. Please upload a high-quality scan."
            return result

        # 1. Detect Document Type
        doc_type = "General Document"
        confidence = 50
        
        # Aadhaar
        aadhaar_match = re.search(self.patterns['aadhaar'], text)
        if aadhaar_match:
            doc_type = "Aadhaar Card"
            result['extracted_data']['id_number'] = aadhaar_match.group(0).replace('\n', ' ')
            confidence += 30
            
        # PAN
        pan_match = re.search(self.patterns['pan'], text)
        if pan_match:
            doc_type = "PAN Card"
            result['extracted_data']['id_number'] = pan_match.group(0)
            confidence += 30
            
        # Voter ID
        voter_match = re.search(self.patterns['voter_id'], text)
        if voter_match:
            doc_type = "Voter ID"
            result['extracted_data']['id_number'] = voter_match.group(0)
            confidence += 30

        result['extracted_data']['document_type'] = doc_type

        # 2. Extract Common Fields
        # DOB
        dob_match = re.search(self.patterns['dob'], text)
        if dob_match:
            result['extracted_data']['dob'] = dob_match.group(0)
            confidence += 10
            
        # Gender
        gender_match = re.search(self.patterns['gender'], text, re.IGNORECASE)
        if gender_match:
            result['extracted_data']['gender'] = gender_match.group(0).upper()
            
        # Pincode (Address indicator)
        pincode_match = re.search(self.patterns['pincode'], text)
        if pincode_match:
            result['extracted_data']['pincode'] = pincode_match.group(0)

        # Name Extraction (Heuristic)
        # Look for lines with "Name" keyword, or assume capitalized lines near top are names
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        for i, line in enumerate(lines):
            # Explicit "Name" label
            if re.search(r'(?i)(Name|Candidate|Father)', line):
                # Check if name is on same line
                parts = re.split(r'[:\-]', line)
                if len(parts) > 1 and len(parts[1].strip()) > 2:
                    key = "father_name" if "Father" in line else "name"
                    result['extracted_data'][key] = parts[1].strip()
                # Or next line
                elif i + 1 < len(lines):
                    key = "father_name" if "Father" in line else "name"
                    # Avoid capturing other labels
                    if not re.search(r'[:\-]', lines[i+1]):
                        result['extracted_data'][key] = lines[i+1]
        
        # Fallback for Name: Look for the first line that is all uppercase and not a keyword
        if 'name' not in result['extracted_data']:
            for line in lines[:5]: # Check first 5 lines
                if line.isupper() and len(line) > 4 and not any(x in line for x in ['GOVT', 'INDIA', 'CARD', 'INCOME', 'TAX']):
                    result['extracted_data']['potential_name'] = line
                    break
        
        # 5. ID Number (Generic Fallback)
        if 'id_number' not in result['extracted_data']:
             # Look for patterns like "ID No: XXXXX" or "Number: XXXXX"
             id_match = re.search(r'(?i)(ID\s?No\.?|Number|No\.?)\s*[:\-]?\s*([A-Z0-9]{5,})', text)
             if id_match:
                 result['extracted_data']['id_number'] = id_match.group(2)

        # 3. Final Status Logic
        if confidence > 80:
            result['status'] = "verified"
            result['suggestion'] = "High confidence verification."
        elif confidence > 50:
            result['status'] = "verified"
            result['suggestion'] = "Verified with moderate confidence. Check extracted details."
        else:
            result['status'] = "poor_quality"
            result['suggestion'] = "Could not clearly identify document type or details."

        result['confidence_score'] = min(confidence, 100)
        
        # Add raw text for debugging (truncated)
        result['extracted_data']['raw_text_snippet'] = text[:200].replace('\n', ' ') + "..."

        return result

ocr_service = OCRService()
