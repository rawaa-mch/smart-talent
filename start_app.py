# start_app.py - Script de démarrage complet
import os
import sys
import subprocess

def install_requirements():
    """Installe les dépendances nécessaires"""
    print("🔧 Installation des dépendances...")
    
    requirements = [
        "streamlit==1.28.0",
        "pandas==2.0.3", 
        "numpy==1.24.3",
        "plotly==5.15.0",
        "scikit-learn==1.3.0",
        "nltk==3.8.1"
    ]
    
    for package in requirements:
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            print(f"✅ {package} installé")
        except:
            print(f"⚠️ Échec installation de {package}")

def setup_database():
    """Configure la base de données"""
    print("🗃️ Configuration de la base de données...")
    try:
        from db_setup import setup_database
        if setup_database():
            print("✅ Base de données configurée")
        else:
            print("❌ Erreur configuration base de données")
    except Exception as e:
        print(f"❌ Erreur: {e}")

def main():
    """Fonction principale"""
    print("🚀 Démarrage de SmartTalent Pro...")
    
    # Vérifier et installer les dépendances
    install_requirements()
    
    # Configurer la base de données
    setup_database()
    
    # Lancer l'application
    print("🌐 Lancement de l'application Streamlit...")
    os.system("streamlit run app.py")

if __name__ == "__main__":
    main()