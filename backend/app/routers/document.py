from flask import Blueprint, request, jsonify
from ..services.ocr_service import ocr_service
import logging

document_bp = Blueprint('document', __name__)
logger = logging.getLogger(__name__)

@document_bp.route('/verify-document', methods=['POST'])
def verify_document():
    """
    Verify uploaded document using OCR.
    """
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    try:
        filename = file.filename.lower()
        is_pdf = filename.endswith('.pdf')
        
        # Preprocess only if image
        is_blurred = False
        blur_score = 0
        
        if not is_pdf:
            # Check for blur
            _, is_blurred, blur_score = ocr_service.preprocess_image(file)
            file.seek(0) # Reset after preprocess check

        # Extract Text
        raw_text = ocr_service.extract_text(file, is_pdf=is_pdf)
        
        # Validate
        validation_result = ocr_service.validate_document(raw_text)
        
        validation_result['quality_check'] = {
            'is_blurred': bool(is_blurred),
            'blur_score': float(blur_score)
        }
        
        if is_blurred and not is_pdf:
            validation_result['status'] = 'poor_quality'
            validation_result['suggestion'] = 'Image is too blurry. Please retake.'
        
        return jsonify(validation_result), 200

    except Exception as e:
        logger.error(f"Document verification error: {e}")
        return jsonify({'error': str(e)}), 500
