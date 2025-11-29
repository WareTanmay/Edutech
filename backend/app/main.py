from flask import Flask, render_template
from flask_cors import CORS
from .config import Config
from .models.database import db
from .utils.cache import cache
from .utils.oauth import oauth
from .routers.verify import verify_bp
from .routers.auth import auth_bp
from .models import auth  # Import auth models to register them

def create_app(config_class=Config):
    app = Flask(__name__, 
                template_folder='../../frontend/templates',
                static_folder='../../frontend/static')
    app.config.from_object(config_class)
    
    # Initialize extensions
    CORS(app)
    db.init_app(app)
    cache.init_app(app)
    oauth.init_app(app)
    
    # Register Google OAuth
    oauth.register(
        name='google',
        client_id=app.config['GOOGLE_CLIENT_ID'],
        client_secret=app.config['GOOGLE_CLIENT_SECRET'],
        server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
        client_kwargs={
            'scope': 'openid email profile'
        }
    )
    
    # Register Blueprints
    app.register_blueprint(verify_bp, url_prefix='/api')
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    
    from .routers.document import document_bp
    app.register_blueprint(document_bp, url_prefix='/api')
    
    # Frontend Routes
    @app.route('/')
    def index():
        return render_template('index.html')

    @app.route('/verification')
    def verification():
        return render_template('verification.html')

    @app.route('/voice-input')
    def voice_input():
        return render_template('voice_input.html')
        
    @app.route('/result')
    def result():
        return render_template('result.html')

    @app.route('/admin')
    def admin():
        return render_template('admin.html')
    
    @app.route('/login')
    def login():
        return render_template('login.html')

    @app.route('/resources')
    def resources():
        return render_template('resources.html')

    @app.route('/contact')
    def contact():
        return render_template('contact.html')

    @app.route('/document-verification')
    def document_verification():
        return render_template('document_verification.html')

    with app.app_context():
        db.create_all()
        
    return app
