from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Claim(db.Model):
    __tablename__ = 'claims'
    
    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.Text, nullable=False)
    language = db.Column(db.String(10), default='en')
    status = db.Column(db.String(20)) # verified, fake, misleading, unverified
    confidence_score = db.Column(db.Float)
    sources = db.Column(db.JSON)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'text': self.text,
            'language': self.language,
            'status': self.status,
            'confidence_score': self.confidence_score,
            'sources': self.sources,
            'created_at': self.created_at.isoformat()
        }

class ScamPattern(db.Model):
    __tablename__ = 'scam_patterns'
    
    id = db.Column(db.Integer, primary_key=True)
    pattern_text = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50)) # scholarship, exam, job
    severity = db.Column(db.String(20)) # high, medium, low
    
    def to_dict(self):
        return {
            'id': self.id,
            'pattern_text': self.pattern_text,
            'category': self.category,
            'severity': self.severity
        }
