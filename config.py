"""
Configuration module for Travel Planner AI
"""
import os
from datetime import timedelta

class Config:
    """Base configuration"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    
    # OpenAI Configuration
    OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY')
    OPENAI_MODEL = os.environ.get('OPENAI_MODEL', 'gpt-4')
    OPENAI_TEMPERATURE = float(os.environ.get('OPENAI_TEMPERATURE', '0.7'))
    OPENAI_MAX_TOKENS = int(os.environ.get('OPENAI_MAX_TOKENS', '2000'))
    
    # Session Configuration
    SESSION_TYPE = 'filesystem'
    SESSION_PERMANENT = False
    SESSION_USE_SIGNER = True
    SESSION_KEY_PREFIX = 'travelplanner:'
    PERMANENT_SESSION_LIFETIME = timedelta(hours=24)
    
    # Application Settings
    MAX_TRAVELERS = int(os.environ.get('MAX_TRAVELERS', '20'))
    DEFAULT_CURRENCY = os.environ.get('DEFAULT_CURRENCY', 'USD')
    DEFAULT_TRIP_DURATION = int(os.environ.get('DEFAULT_TRIP_DURATION', '7'))
    
    # Rate Limiting (requests per minute)
    PLANNING_RATE_LIMIT = int(os.environ.get('PLANNING_RATE_LIMIT', '5'))
    CHAT_RATE_LIMIT = int(os.environ.get('CHAT_RATE_LIMIT', '20'))
    
    # API Keys for enhanced features (optional)
    AMADEUS_API_KEY = os.environ.get('AMADEUS_API_KEY')
    AMADEUS_SECRET = os.environ.get('AMADEUS_SECRET')
    GOOGLE_MAPS_API_KEY = os.environ.get('GOOGLE_MAPS_API_KEY')

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    TESTING = False
    
class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False
    
    # Enhanced security for production
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'

class TestingConfig(Config):
    """Testing configuration"""
    DEBUG = True
    TESTING = True
    WTF_CSRF_ENABLED = False

# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}