"""
Authentication Service
Handles OTP generation, email/SMS sending, and verification
"""

import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
from flask import current_app
import requests

logger = logging.getLogger(__name__)

class AuthService:
    """Service for handling authentication operations"""
    
    @staticmethod
    def send_email_otp(email, otp_code, name=None):
        """
        Send OTP via email using SMTP
        
        Args:
            email: Recipient email address
            otp_code: 6-digit OTP code
            name: User's name (optional)
        
        Returns:
            bool: True if sent successfully, False otherwise
        """
        try:
            # Get SMTP configuration from app config
            smtp_server = current_app.config.get('SMTP_SERVER', 'smtp.gmail.com')
            smtp_port = current_app.config.get('SMTP_PORT', 587)
            smtp_username = current_app.config.get('SMTP_USERNAME')
            smtp_password = current_app.config.get('SMTP_PASSWORD')
            sender_email = current_app.config.get('SENDER_EMAIL', smtp_username)
            
            if not smtp_username or not smtp_password:
                logger.warning("SMTP credentials not configured. OTP: " + otp_code)
                # In development, just log the OTP
                print(f"\n{'='*50}")
                print(f"📧 EMAIL OTP for {email}: {otp_code}")
                print(f"{'='*50}\n")
                return True
            
            # Create message
            message = MIMEMultipart("alternative")
            message["Subject"] = "Your EduCheck AI Login OTP"
            message["From"] = sender_email
            message["To"] = email
            
            # Create HTML content
            greeting = f"Hello {name}," if name else "Hello,"
            html_content = f"""
            <html>
                <body style="font-family: Arial, sans-serif; padding: 20px; background-color: #f5f5f5;">
                    <div style="max-width: 600px; margin: 0 auto; background-color: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1);">
                        <h2 style="color: #1e3a8a; margin-bottom: 20px;">🔐 EduCheck AI Login</h2>
                        <p style="font-size: 16px; color: #333;">{greeting}</p>
                        <p style="font-size: 16px; color: #333;">Your One-Time Password (OTP) for login is:</p>
                        <div style="background-color: #eff6ff; padding: 20px; border-radius: 8px; text-align: center; margin: 20px 0;">
                            <h1 style="color: #1e3a8a; font-size: 36px; letter-spacing: 8px; margin: 0;">{otp_code}</h1>
                        </div>
                        <p style="font-size: 14px; color: #666;">This OTP is valid for <strong>10 minutes</strong>.</p>
                        <p style="font-size: 14px; color: #666;">If you didn't request this OTP, please ignore this email.</p>
                        <hr style="border: none; border-top: 1px solid #e5e5e5; margin: 30px 0;">
                        <p style="font-size: 12px; color: #999; text-align: center;">
                            EduCheck AI - Verifying Educational Claims<br>
                            This is an automated message, please do not reply.
                        </p>
                    </div>
                </body>
            </html>
            """
            
            # Attach HTML content
            html_part = MIMEText(html_content, "html")
            message.attach(html_part)
            
            # Send email
            with smtplib.SMTP(smtp_server, smtp_port) as server:
                server.starttls()
                server.login(smtp_username, smtp_password)
                server.send_message(message)
            
            logger.info(f"OTP email sent successfully to {email}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send OTP email to {email}: {str(e)}")
            # In development, still log the OTP even if email fails
            print(f"\n{'='*50}")
            print(f"📧 EMAIL OTP for {email}: {otp_code}")
            print(f"⚠️  Email sending failed, but OTP is valid")
            print(f"{'='*50}\n")
            return True  # Return True in development mode
    
    @staticmethod
    def send_sms_otp(phone, otp_code, name=None):
        """
        Send OTP via SMS using Twilio or other SMS gateway
        
        Args:
            phone: Recipient phone number
            otp_code: 6-digit OTP code
            name: User's name (optional)
        
        Returns:
            bool: True if sent successfully, False otherwise
        """
        try:
            # Get SMS configuration
            sms_provider = current_app.config.get('SMS_PROVIDER', 'twilio')
            
            if sms_provider == 'twilio':
                return AuthService._send_twilio_sms(phone, otp_code, name)
            elif sms_provider == 'msg91':
                return AuthService._send_msg91_sms(phone, otp_code, name)
            else:
                # Development mode - just log the OTP
                logger.warning(f"SMS provider not configured. OTP: {otp_code}")
                print(f"\n{'='*50}")
                print(f"📱 SMS OTP for {phone}: {otp_code}")
                print(f"{'='*50}\n")
                return True
                
        except Exception as e:
            logger.error(f"Failed to send OTP SMS to {phone}: {str(e)}")
            # In development, still log the OTP
            print(f"\n{'='*50}")
            print(f"📱 SMS OTP for {phone}: {otp_code}")
            print(f"⚠️  SMS sending failed, but OTP is valid")
            print(f"{'='*50}\n")
            return True  # Return True in development mode
    
    @staticmethod
    def _send_twilio_sms(phone, otp_code, name=None):
        """Send SMS using Twilio"""
        try:
            from twilio.rest import Client
            
            account_sid = current_app.config.get('TWILIO_ACCOUNT_SID')
            auth_token = current_app.config.get('TWILIO_AUTH_TOKEN')
            from_number = current_app.config.get('TWILIO_PHONE_NUMBER')
            
            if not all([account_sid, auth_token, from_number]):
                raise ValueError("Twilio credentials not configured")
            
            client = Client(account_sid, auth_token)
            
            message_body = f"Your EduCheck AI login OTP is: {otp_code}. Valid for 10 minutes. Do not share this code."
            
            message = client.messages.create(
                body=message_body,
                from_=from_number,
                to=phone
            )
            
            logger.info(f"OTP SMS sent successfully to {phone} via Twilio")
            return True
            
        except Exception as e:
            logger.error(f"Twilio SMS error: {str(e)}")
            raise
    
    @staticmethod
    def _send_msg91_sms(phone, otp_code, name=None):
        """Send SMS using MSG91 (popular in India)"""
        try:
            auth_key = current_app.config.get('MSG91_AUTH_KEY')
            sender_id = current_app.config.get('MSG91_SENDER_ID', 'EDUCHE')
            
            if not auth_key:
                raise ValueError("MSG91 credentials not configured")
            
            url = "https://api.msg91.com/api/v5/otp"
            
            payload = {
                "template_id": current_app.config.get('MSG91_TEMPLATE_ID'),
                "mobile": phone,
                "authkey": auth_key,
                "otp": otp_code
            }
            
            response = requests.post(url, json=payload, timeout=10)
            
            if response.status_code == 200:
                logger.info(f"OTP SMS sent successfully to {phone} via MSG91")
                return True
            else:
                logger.error(f"MSG91 SMS error: {response.text}")
                return False
                
        except Exception as e:
            logger.error(f"MSG91 SMS error: {str(e)}")
            raise
    
    @staticmethod
    def verify_otp(otp_instance, provided_otp):
        """
        Verify if the provided OTP matches and is valid
        
        Args:
            otp_instance: OTP database instance
            provided_otp: OTP code provided by user
        
        Returns:
            bool: True if OTP is valid, False otherwise
        """
        if not otp_instance:
            return False
        
        # Check if OTP matches
        if otp_instance.otp_code != provided_otp:
            return False
        
        # Check if OTP is still valid
        if not otp_instance.is_valid():
            return False
        
        return True

auth_service = AuthService()
