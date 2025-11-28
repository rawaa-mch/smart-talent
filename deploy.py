# deploy.py - Script de déploiement automatique
import os
import shutil
import sys

def setup_project_structure():
    """Crée la structure de projet complète"""
    
    directories = [
        'templates',
        'static/css',
        'static/js', 
        'static/images',
        'database',
        'uploads'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✅ Dossier créé: {directory}")
    
    # Vérifier si les fichiers HTML existent et les copier
    html_files = {
        'base.html': '''<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SmartTalent Pro</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-dark bg-primary">
        <div class="container">
            <a class="navbar-brand" href="/">
                <i class="fas fa-brain me-2"></i>
                <strong>SmartTalent Pro</strong>
            </a>
        </div>
    </nav>

    <main class="container mt-4">
        <div class="row">
            <div class="col-12">
                <div class="card">
                    <div class="card-body text-center py-5">
                        <h1>🚀 SmartTalent Pro</h1>
                        <p class="lead">Plateforme de recrutement intelligente</p>
                        <div class="mt-4">
                            <a href="/dashboard" class="btn btn-primary btn-lg me-3">
                                <i class="fas fa-tachometer-alt me-2"></i>Tableau de Bord
                            </a>
                            <a href="/interviews" class="btn btn-outline-primary btn-lg">
                                <i class="fas fa-comments me-2"></i>Entretiens IA
                            </a>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </main>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>''',
        
        'dashboard.html': '''{% extends "base.html" %}

{% block content %}
<div class="container-fluid py-4">
    <div class="row">
        <div class="col-12">
            <div class="card bg-gradient-primary text-white">
                <div class="card-body">
                    <h1 class="h2 mb-2">Bonjour ! 👋</h1>
                    <p class="mb-0 opacity-75">
                        Bienvenue sur SmartTalent Pro
                    </p>
                </div>
            </div>
        </div>
    </div>
</div>
{% endblock %}'''
    }
    
    for filename, content in html_files.items():
        filepath = os.path.join('templates', filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"✅ Fichier créé: templates/{filename}")

def install_requirements():
    """Installe les dépendances nécessaires"""
    try:
        # Essayer d'abord avec pip normal
        subprocess.check_call([sys.executable, "-m", "pip", "install", "flask", "pandas", "nltk"])
        print("✅ Dépendances principales installées")
        return True
    except:
        try:
            # Fallback: utiliser le script d'installation personnalisé
            from install_dependencies import main as install_main
            install_main()
            return True
        except:
            print("❌ Erreur lors de l'installation des dépendances")
            return False

def check_database():
    """Vérifie et initialise la base de données"""
    try:
        from db_setup import setup_database
        if setup_database():
            print("✅ Base de données initialisée")
            return True
        else:
            print("❌ Erreur base de données")
            return False
    except Exception as e:
        print(f"❌ Erreur DB: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Déploiement de SmartTalent Pro...")
    
    # Importer subprocess ici pour éviter les erreurs
    import subprocess
    
    setup_project_structure()
    
    if install_requirements():
        print("✅ Dépendances installées avec succès")
    else:
        print("⚠️ Problèmes avec les dépendances, continuation...")
    
    check_database()
    print("🎉 Déploiement terminé! Lancez: python app.py")