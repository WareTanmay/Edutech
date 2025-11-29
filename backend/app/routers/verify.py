from flask import Blueprint, request, jsonify
from ..services.verification_engine import verification_engine

verify_bp = Blueprint('verify', __name__)

@verify_bp.route('/check', methods=['POST'])
def check_claim():
    data = request.get_json()
    if not data or 'text' not in data:
        return jsonify({"error": "No text provided"}), 400
    
    text = data['text']
    language = data.get('language', 'en')
    
    result = verification_engine.verify_claim(text, language)
    
    return jsonify(result)
