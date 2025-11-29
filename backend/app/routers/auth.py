"""
Authentication Routes
Handles login, OTP generation, and verification endpoints
"""

from flask import Blueprint, request, jsonify, session, url_for, redirect
from datetime import datetime, timedelta
from ..models.auth import db, User, OTP, UserSession
from ..services.auth_service import auth_service
import re

auth_bp = Blueprint('auth', __name__)

def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_phone(phone):
    """Validate phone number format (Indian format)"""
    # Remove spaces and special characters
    phone = re.sub(r'[^\d+]', '', phone)
    # Check if it's a valid Indian number (10 digits or +91 followed by 10 digits)
    pattern = r'^(\+91)?[6-9]\d{9}$'
    return re.match(pattern, phone) is not None

def normalize_phone(phone):
    """Normalize phone number to standard format"""
    phone = re.sub(r'[^\d+]', '', phone)
    if phone.startswith('+91'):
        return phone
    elif phone.startswith('91') and len(phone) == 12:
        return '+' + phone
    elif len(phone) == 10:
        return '+91' + phone
    return phone


@auth_bp.route('/request-otp', methods=['POST'])
def request_otp():
    """
    Request OTP for login
    Accepts either email or phone number
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        email = data.get('email')
        phone = data.get('phone')
        name = data.get('name', '')
        
        # Validate input
        if not email and not phone:
            return jsonify({'error': 'Email or phone number is required'}), 400
        
        if email and not validate_email(email):
            return jsonify({'error': 'Invalid email format'}), 400
        
        if phone:
            if not validate_phone(phone):
                return jsonify({'error': 'Invalid phone number format'}), 400
            phone = normalize_phone(phone)
        
        # Find or create user
        if email:
            user = User.query.filter_by(email=email).first()
            otp_type = 'email'
            contact = email
        else:
            user = User.query.filter_by(phone=phone).first()
            otp_type = 'phone'
            contact = phone
        
        if not user:
            # Create new user
            user = User(
                email=email,
                phone=phone,
                name=name
            )
            db.session.add(user)
            db.session.commit()
        
        # Generate OTP
        otp_code = OTP.generate_otp()
        
        # Create OTP record
        otp = OTP(
            user_id=user.id,
            otp_code=otp_code,
            otp_type=otp_type,
            expires_at=datetime.utcnow() + timedelta(minutes=10)
        )
        db.session.add(otp)
        db.session.commit()
        
        # Send OTP
        if otp_type == 'email':
            success = auth_service.send_email_otp(email, otp_code, user.name)
        else:
            success = auth_service.send_sms_otp(phone, otp_code, user.name)
        
        if success:
            return jsonify({
                'success': True,
                'message': f'OTP sent successfully to your {otp_type}',
                'otp_type': otp_type,
                'contact': contact,
                'expires_in': 600  # 10 minutes in seconds
            }), 200
        else:
            return jsonify({'error': 'Failed to send OTP. Please try again.'}), 500
            
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500


@auth_bp.route('/verify-otp', methods=['POST'])
def verify_otp():
    """
    Verify OTP and create session
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        email = data.get('email')
        phone = data.get('phone')
        otp_code = data.get('otp')
        
        if not otp_code:
            return jsonify({'error': 'OTP is required'}), 400
        
        if not email and not phone:
            return jsonify({'error': 'Email or phone number is required'}), 400
        
        # Normalize phone if provided
        if phone:
            phone = normalize_phone(phone)
        
        # Find user
        if email:
            user = User.query.filter_by(email=email).first()
        else:
            user = User.query.filter_by(phone=phone).first()
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Find the most recent unused OTP
        otp = OTP.query.filter_by(
            user_id=user.id,
            is_used=False
        ).order_by(OTP.created_at.desc()).first()
        
        if not otp:
            return jsonify({'error': 'No valid OTP found. Please request a new one.'}), 400
        
        # Verify OTP
        if not auth_service.verify_otp(otp, otp_code):
            return jsonify({'error': 'Invalid or expired OTP'}), 400
        
        # Mark OTP as used
        otp.is_used = True
        
        # Update user verification status
        if not user.is_verified:
            user.is_verified = True
        
        # Update last login
        user.last_login = datetime.utcnow()
        
        # Create session
        session_token = UserSession.generate_token()
        user_session = UserSession(
            user_id=user.id,
            session_token=session_token,
            ip_address=request.remote_addr,
            user_agent=request.headers.get('User-Agent', '')[:200],
            expires_at=datetime.utcnow() + timedelta(days=30)  # 30 days session
        )
        db.session.add(user_session)
        
        db.session.commit()
        
        # Set session cookie
        session['user_id'] = user.id
        session['session_token'] = session_token
        
        return jsonify({
            'success': True,
            'message': 'Login successful',
            'user': user.to_dict(),
            'session_token': session_token,
            'expires_in': 30 * 24 * 60 * 60  # 30 days in seconds
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500


@auth_bp.route('/logout', methods=['POST'])
def logout():
    """
    Logout user and invalidate session
    """
    try:
        session_token = request.headers.get('Authorization') or session.get('session_token')
        
        if session_token:
            # Remove 'Bearer ' prefix if present
            if session_token.startswith('Bearer '):
                session_token = session_token[7:]
            
            # Find and deactivate session
            user_session = UserSession.query.filter_by(session_token=session_token).first()
            if user_session:
                user_session.is_active = False
                db.session.commit()
        
        # Clear session
        session.clear()
        
        return jsonify({
            'success': True,
            'message': 'Logged out successfully'
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500


@auth_bp.route('/verify-session', methods=['GET'])
def verify_session():
    """
    Verify if current session is valid
    """
    try:
        session_token = request.headers.get('Authorization') or session.get('session_token')
        
        if not session_token:
            return jsonify({'valid': False, 'error': 'No session found'}), 401
        
        # Remove 'Bearer ' prefix if present
        if session_token.startswith('Bearer '):
            session_token = session_token[7:]
        
        # Find session
        user_session = UserSession.query.filter_by(session_token=session_token).first()
        
        if not user_session or not user_session.is_valid():
            return jsonify({'valid': False, 'error': 'Invalid or expired session'}), 401
        
        # Get user
        user = User.query.get(user_session.user_id)
        
        if not user:
            return jsonify({'valid': False, 'error': 'User not found'}), 404
        
        return jsonify({
            'valid': True,
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'An error occurred: {str(e)}'}), 500


@auth_bp.route('/resend-otp', methods=['POST'])
def resend_otp():
    """
    Resend OTP (same as request-otp but with different message)
    """
    return request_otp()

from ..utils.oauth import oauth

@auth_bp.route('/login/google')
def google_login():
    """
    Initiate Google Login
    """
    redirect_uri = url_for('auth.google_auth', _external=True)
    return oauth.google.authorize_redirect(redirect_uri)

@auth_bp.route('/login/google/callback')
def google_auth():
    """
    Handle Google Login Callback
    """
    try:
        token = oauth.google.authorize_access_token()
        user_info = token.get('userinfo')
        
        if not user_info:
            return jsonify({'error': 'Failed to fetch user info from Google'}), 400
            
        email = user_info.get('email')
        name = user_info.get('name')
        
        # Find or create user
        user = User.query.filter_by(email=email).first()
        if not user:
            user = User(
                email=email,
                name=name,
                is_verified=True  # Google verified
            )
            db.session.add(user)
            db.session.commit()
        
        # Create session
        session_token = UserSession.generate_token()
        user_session = UserSession(
            user_id=user.id,
            session_token=session_token,
            ip_address=request.remote_addr,
            user_agent=request.headers.get('User-Agent', '')[:200],
            expires_at=datetime.utcnow() + timedelta(days=30)
        )
        db.session.add(user_session)
        db.session.commit()
        
        # Set session cookie
        session['user_id'] = user.id
        session['session_token'] = session_token
        
        # Redirect to frontend (admin or home)
        return redirect('/admin')
        
    except Exception as e:
        return jsonify({'error': f'Google login failed: {str(e)}'}), 500
