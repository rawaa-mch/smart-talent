# install_dependencies.py - Installation automatique des dépendances
import subprocess
import sys
import os

def install_package(package):
    """Installe un package Python"""
    try:
        print(f"📦 Installation de {package}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        print(f"✅ {package} installé avec succès")
        return True
    except subprocess.CalledProcessError:
        print(f"❌ Échec de l'installation de {package}")
        return False

def main():
    print("🔧 Installation des dépendances SmartTalent Pro...")
    
    # Liste des dépendances principales
    dependencies = [
        "flask==2.3.0",
        "streamlit==1.28.0",
        "pandas==2.0.3", 
        "numpy==1.24.3",
        "plotly==5.15.0",
        "scikit-learn==1.3.0",
        "nltk==3.8.1",
        "openai==1.3.0",
        "python-dotenv==1.0.0",
        "requests==2.31.0"
    ]
    
    # Installation des packages
    success_count = 0
    for package in dependencies:
        if install_package(package):
            success_count += 1
    
    print(f"\n📊 Résultat: {success_count}/{len(dependencies)} packages installés")
    
    # Installation spécifique de NLTK avec téléchargement des données
    try:
        import nltk
        print("📥 Téléchargement des données NLTK...")
        nltk.download('vader_lexicon', quiet=True)
        nltk.download('punkt', quiet=True)
        nltk.download('stopwords', quiet=True)
        print("✅ Données NLTK téléchargées avec succès")
    except Exception as e:
        print(f"⚠️ Erreur lors du téléchargement NLTK: {e}")
    
    if success_count >= len(dependencies) - 2:  # Permet quelques échecs
        print("\n🎉 Installation terminée! Vous pouvez maintenant lancer l'application.")
        print("👉 Commande: python app.py")
    else:
        print("\n❌ Trop d'échecs d'installation. Vérifiez votre connexion internet.")

if __name__ == "__main__":
    main()