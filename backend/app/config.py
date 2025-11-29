import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev_secret_key_12345')
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'sqlite:///educheck.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
    
    # API Keys
    GOOGLE_FACT_CHECK_API_KEY = os.getenv('GOOGLE_FACT_CHECK_API_KEY')
    GOOGLE_SEARCH_API_KEY = os.getenv('GOOGLE_SEARCH_API_KEY')
    GOOGLE_SEARCH_ENGINE_ID = os.getenv('GOOGLE_SEARCH_ENGINE_ID')
    NEWS_API_KEY = os.getenv('NEWS_API_KEY')
    UGC_API_KEY = os.getenv('UGC_API_KEY')
    
    # SMTP Configuration (for Email OTP)
    SMTP_SERVER = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
    SMTP_PORT = int(os.getenv('SMTP_PORT', 587))
    SMTP_USERNAME = os.getenv('SMTP_USERNAME')  # Your Gmail address
    SMTP_PASSWORD = os.getenv('SMTP_PASSWORD')  # App password, not regular password
    SENDER_EMAIL = os.getenv('SENDER_EMAIL', os.getenv('SMTP_USERNAME'))
    
    # SMS Configuration (for Phone OTP)
    SMS_PROVIDER = os.getenv('SMS_PROVIDER', 'console')  # 'twilio', 'msg91', or 'console'
    
    # Twilio (International SMS)
    TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID')
    TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN')
    TWILIO_PHONE_NUMBER = os.getenv('TWILIO_PHONE_NUMBER')
    
    # MSG91 (India SMS)
    MSG91_AUTH_KEY = os.getenv('MSG91_AUTH_KEY')
    MSG91_SENDER_ID = os.getenv('MSG91_SENDER_ID', 'EDUCHE')
    MSG91_TEMPLATE_ID = os.getenv('MSG91_TEMPLATE_ID')
    
    # Security
    RATELIMIT_DEFAULT = "100 per day"
    RATELIMIT_STORAGE_URL = REDIS_URL
    
    # Google OAuth
    GOOGLE_CLIENT_ID = os.getenv('GOOGLE_CLIENT_ID')
    GOOGLE_CLIENT_SECRET = os.getenv('GOOGLE_CLIENT_SECRET')
