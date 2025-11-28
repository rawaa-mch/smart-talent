# config.py - Configuration de l'application
import os

class Config:
    # Clé secrète
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'smarttalent-pro-dev-key-2024'
    
    # Base de données
    DATABASE_PATH = 'database/db.sqlite3'
    
    # Upload configuration
    UPLOAD_FOLDER = 'uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    
    # AI Configuration
    OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY', '')
    
    # App settings
    DEBUG = True
    TESTING = False

class ProductionConfig(Config):
    DEBUG = False
    SECRET_KEY = os.environ.get('SECRET_KEY')

class DevelopmentConfig(Config):
    DEBUG = True

class TestingConfig(Config):
    TESTING = True