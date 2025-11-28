# db_setup.py - Script d'initialisation de la base de données
import sqlite3
import os
from datetime import datetime

def setup_database():
    """Initialise la base de données avec toutes les tables nécessaires"""
    
    try:
        # Créer le dossier database s'il n'existe pas
        os.makedirs("database", exist_ok=True)
        
        # Connexion à la base de données
        conn = sqlite3.connect("database/db.sqlite3")
        c = conn.cursor()
        
        # Table Users
        c.execute('''
            CREATE TABLE IF NOT EXISTS Users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('candidat', 'entreprise')),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                profile_data TEXT,
                skills TEXT,
                experience_level TEXT
            )
        ''')
        
        # Table JobOffers
        c.execute('''
            CREATE TABLE IF NOT EXISTS JobOffers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                requirements TEXT NOT NULL,
                location TEXT,
                salary_range TEXT,
                employment_type TEXT,
                experience_level TEXT,
                category TEXT,
                remote_work BOOLEAN DEFAULT 0,
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                expiry_date TIMESTAMP,
                is_active BOOLEAN DEFAULT 1,
                FOREIGN KEY (company_id) REFERENCES Users (id)
            )
        ''')
        
        # Table InterviewResults
        c.execute('''
            CREATE TABLE IF NOT EXISTS InterviewResults (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                job_position TEXT NOT NULL,
                score REAL NOT NULL,
                technical_score REAL NOT NULL,
                behavioral_score REAL NOT NULL,
                communication_score REAL NOT NULL,
                problem_solving_score REAL NOT NULL,
                hiring_decision TEXT NOT NULL,
                strengths TEXT,
                improvements TEXT,
                feedback TEXT,
                interview_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                duration_minutes INTEGER,
                difficulty_level TEXT,
                status TEXT DEFAULT 'completed',
                FOREIGN KEY (user_id) REFERENCES Users (id)
            )
        ''')
        
        # Table UserSkills
        c.execute('''
            CREATE TABLE IF NOT EXISTS UserSkills (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                skill_name TEXT NOT NULL,
                skill_level INTEGER CHECK(skill_level >= 1 AND skill_level <= 5),
                skill_category TEXT,
                verified BOOLEAN DEFAULT 0,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES Users (id)
            )
        ''')
        
        # Table Applications
        c.execute('''
            CREATE TABLE IF NOT EXISTS Applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                job_offer_id INTEGER NOT NULL,
                application_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'pending',
                cover_letter TEXT,
                FOREIGN KEY (user_id) REFERENCES Users (id),
                FOREIGN KEY (job_offer_id) REFERENCES JobOffers (id)
            )
        ''')
        
        # Table AIEvaluations
        c.execute('''
            CREATE TABLE IF NOT EXISTS AIEvaluations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                evaluation_type TEXT NOT NULL,
                evaluation_data TEXT NOT NULL,
                scores TEXT NOT NULL,
                recommendations TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES Users (id)
            )
        ''')
        
        # Table SystemMetrics
        c.execute('''
            CREATE TABLE IF NOT EXISTS SystemMetrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                metric_name TEXT NOT NULL,
                metric_value REAL NOT NULL,
                recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Insérer des données de démonstration
        insert_sample_data(c)
        
        conn.commit()
        conn.close()
        
        print("✅ Base de données initialisée avec succès!")
        print("📊 Tables créées: Users, JobOffers, InterviewResults, UserSkills, Applications, AIEvaluations, SystemMetrics")
        
        return True
        
    except Exception as e:
        print(f"❌ Erreur lors de l'initialisation: {e}")
        return False

def insert_sample_data(cursor):
    """Insère des données de démonstration"""
    
    # Insérer des utilisateurs de démonstration
    sample_users = [
        ('Alice Martin', 'alice@email.com', 'password123', 'candidat'),
        ('Bob Wilson', 'bob@email.com', 'password123', 'candidat'),
        ('TechCorp', 'contact@techcorp.com', 'password123', 'entreprise'),
        ('DataSolutions', 'hr@datasolutions.com', 'password123', 'entreprise')
    ]
    
    cursor.executemany('''
        INSERT OR IGNORE INTO Users (name, email, password, role) 
        VALUES (?, ?, ?, ?)
    ''', sample_users)
    
    # Récupérer les IDs des entreprises
    cursor.execute("SELECT id FROM Users WHERE role = 'entreprise'")
    company_ids = [row[0] for row in cursor.fetchall()]
    
    if company_ids:
        # Insérer des offres d'emploi de démonstration
        sample_jobs = [
            (company_ids[0], 'Développeur Fullstack Python/React', 
             'Nous recherchons un développeur fullstack passionné pour rejoindre notre équipe technique.',
             'Python, JavaScript, React, Node.js, SQL', 'Paris', '45K-55K', 'CDI', 'Intermédiaire', 'Technique', 1),
            (company_ids[0], 'Data Scientist', 
             'Rejoignez notre équipe data pour développer des modèles prédictifs innovants.',
             'Python, Machine Learning, SQL, Statistics', 'Lyon', '50K-60K', 'CDI', 'Senior', 'Data', 1),
            (company_ids[1], 'Marketing Digital Manager',
             'Gestion des campagnes marketing et stratégie digitale.',
             'Marketing, Analytics, SEO, Social Media', 'Remote', '40K-50K', 'CDI', 'Intermédiaire', 'Marketing', 1)
        ]
        
        cursor.executemany('''
            INSERT INTO JobOffers 
            (company_id, title, description, requirements, location, salary_range, 
             employment_type, experience_level, category, remote_work) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', sample_jobs)
    
    # Récupérer les IDs des candidats
    cursor.execute("SELECT id FROM Users WHERE role = 'candidat'")
    candidate_ids = [row[0] for row in cursor.fetchall()]
    
    if candidate_ids:
        # Insérer des résultats d'entretien de démonstration
        sample_interviews = [
            (candidate_ids[0], 'Développeur Fullstack', 85.5, 88.0, 83.0, 82.0, 87.0, 
             'Recommandé', 'Python, Résolution de problèmes', 'Communication, Présentation', 
             'Excellent profil technique', '2024-01-15 10:00:00', 45, 'medium'),
            (candidate_ids[0], 'Data Scientist', 78.0, 82.0, 74.0, 76.0, 80.0,
             'À reconsidérer', 'Analyse statistique', 'Deep Learning, Communication',
             'Bon potentiel mais besoin d expérience', '2024-01-20 14:30:00', 60, 'hard'),
            (candidate_ids[1], 'Développeur Fullstack', 92.0, 95.0, 89.0, 88.0, 94.0,
             'Fortement recommandé', 'JavaScript, Architecture', 'Documentation',
             'Profil exceptionnel', '2024-01-18 11:15:00', 50, 'medium')
        ]
        
        cursor.executemany('''
            INSERT INTO InterviewResults 
            (user_id, job_position, score, technical_score, behavioral_score, 
             communication_score, problem_solving_score, hiring_decision, 
             strengths, improvements, feedback, interview_date, duration_minutes, difficulty_level) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', sample_interviews)
        
        # Insérer des compétences utilisateur
        sample_skills = [
            (candidate_ids[0], 'Python', 4, 'Technique'),
            (candidate_ids[0], 'JavaScript', 3, 'Technique'),
            (candidate_ids[0], 'SQL', 4, 'Technique'),
            (candidate_ids[0], 'Communication', 3, 'Comportemental'),
            (candidate_ids[1], 'Python', 5, 'Technique'),
            (candidate_ids[1], 'React', 4, 'Technique'),
            (candidate_ids[1], 'Leadership', 4, 'Comportemental')
        ]
        
        cursor.executemany('''
            INSERT INTO UserSkills 
            (user_id, skill_name, skill_level, skill_category) 
            VALUES (?, ?, ?, ?)
        ''', sample_skills)

def check_database_integrity():
    """Vérifie l'intégrité de la base de données"""
    try:
        conn = sqlite3.connect("database/db.sqlite3")
        c = conn.cursor()
        
        # Vérifier l'existence des tables
        required_tables = ['Users', 'JobOffers', 'InterviewResults', 'UserSkills', 'Applications', 'AIEvaluations']
        existing_tables = []
        
        for table in required_tables:
            c.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table}'")
            if c.fetchone():
                existing_tables.append(table)
        
        conn.close()
        
        if len(existing_tables) == len(required_tables):
            print("✅ Toutes les tables sont présentes")
            return True
        else:
            missing_tables = set(required_tables) - set(existing_tables)
            print(f"❌ Tables manquantes: {missing_tables}")
            return False
            
    except Exception as e:
        print(f"❌ Erreur de vérification: {e}")
        return False

if __name__ == "__main__":
    print("🚀 Initialisation de la base de données SmartTalent Pro...")
    
    if setup_database():
        print("🎉 Base de données prête à l'emploi!")
        
        # Vérification finale
        if check_database_integrity():
            print("📊 Structure de la base de données validée avec succès!")
        else:
            print("⚠️ Problèmes détectés dans la structure de la base de données")
    else:
        print("💥 Échec de l'initialisation de la base de données")