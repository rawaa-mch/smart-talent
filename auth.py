# auth.py - Module d'authentification complet
import sqlite3
import streamlit as st
import hashlib
import secrets
import time
from datetime import datetime, timedelta

class AuthenticationSystem:
    """Système d'authentification sécurisé"""
    
    def __init__(self, db_path="database/db.sqlite3"):
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        """Initialise les tables d'authentification si nécessaire"""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            
            # Table des sessions
            c.execute('''
                CREATE TABLE IF NOT EXISTS UserSessions (
                    session_id TEXT PRIMARY KEY,
                    user_id INTEGER NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    expires_at TIMESTAMP NOT NULL,
                    is_active BOOLEAN DEFAULT 1,
                    FOREIGN KEY (user_id) REFERENCES Users (id)
                )
            ''')
            
            # Table des tentatives de connexion
            c.execute('''
                CREATE TABLE IF NOT EXISTS LoginAttempts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    email TEXT NOT NULL,
                    attempt_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    success BOOLEAN DEFAULT 0,
                    ip_address TEXT
                )
            ''')
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            st.error(f"Erreur d'initialisation de la base de données: {e}")
    
    def hash_password(self, password):
        """Hash un mot de passe avec salt"""
        salt = "smarttalent_pro_2024"
        return hashlib.sha256((password + salt).encode()).hexdigest()
    
    def register_user(self, name, email, password, role):
        """Inscription d'un nouvel utilisateur"""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            
            # Vérifier si l'email existe déjà
            c.execute("SELECT id FROM Users WHERE email = ?", (email,))
            if c.fetchone():
                return False, "Cet email est déjà utilisé"
            
            # Hasher le mot de passe
            hashed_password = self.hash_password(password)
            
            # Insérer l'utilisateur
            c.execute('''
                INSERT INTO Users (name, email, password, role)
                VALUES (?, ?, ?, ?)
            ''', (name, email, hashed_password, role))
            
            conn.commit()
            user_id = c.lastrowid
            conn.close()
            
            # Créer une session automatique
            session_id = self.create_session(user_id)
            
            return True, "Inscription réussie", session_id
            
        except Exception as e:
            return False, f"Erreur d'inscription: {e}"
    
    def login_user(self, email, password):
        """Authentification d'un utilisateur"""
        try:
            # Vérifier les tentatives récentes
            if self.is_account_locked(email):
                return None, "Trop de tentatives. Réessayez dans 15 minutes."
            
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            
            # Récupérer l'utilisateur
            hashed_password = self.hash_password(password)
            c.execute('''
                SELECT id, name, email, password, role FROM Users 
                WHERE email = ? AND password = ?
            ''', (email, hashed_password))
            
            user = c.fetchone()
            conn.close()
            
            # Enregistrer la tentative
            self.record_login_attempt(email, bool(user))
            
            if user:
                # Créer une nouvelle session
                session_id = self.create_session(user[0])
                return user, session_id
            else:
                return None, "Email ou mot de passe incorrect"
                
        except Exception as e:
            return None, f"Erreur de connexion: {e}"
    
    def create_session(self, user_id):
        """Crée une nouvelle session utilisateur"""
        session_id = secrets.token_urlsafe(32)
        expires_at = datetime.now() + timedelta(days=7)  # Session de 7 jours
        
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            
            # Désactiver les anciennes sessions
            c.execute('''
                UPDATE UserSessions 
                SET is_active = 0 
                WHERE user_id = ? AND is_active = 1
            ''', (user_id,))
            
            # Créer une nouvelle session
            c.execute('''
                INSERT INTO UserSessions (session_id, user_id, expires_at)
                VALUES (?, ?, ?)
            ''', (session_id, user_id, expires_at))
            
            conn.commit()
            conn.close()
            
            return session_id
            
        except Exception as e:
            st.error(f"Erreur de création de session: {e}")
            return None
    
    def verify_session(self, session_id):
        """Vérifie la validité d'une session"""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            
            c.execute('''
                SELECT us.user_id, u.name, u.email, u.role 
                FROM UserSessions us
                JOIN Users u ON us.user_id = u.id
                WHERE us.session_id = ? 
                AND us.is_active = 1 
                AND us.expires_at > datetime('now')
            ''', (session_id,))
            
            user_data = c.fetchone()
            conn.close()
            
            return user_data
            
        except Exception as e:
            st.error(f"Erreur de vérification de session: {e}")
            return None
    
    def logout_user(self, session_id):
        """Déconnecte un utilisateur"""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            
            c.execute('''
                UPDATE UserSessions 
                SET is_active = 0 
                WHERE session_id = ?
            ''', (session_id,))
            
            conn.commit()
            conn.close()
            
            return True
            
        except Exception as e:
            st.error(f"Erreur de déconnexion: {e}")
            return False
    
    def record_login_attempt(self, email, success):
        """Enregistre une tentative de connexion"""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            
            c.execute('''
                INSERT INTO LoginAttempts (email, success)
                VALUES (?, ?)
            ''', (email, success))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            st.error(f"Erreur d'enregistrement de tentative: {e}")
    
    def is_account_locked(self, email):
        """Vérifie si un compte est temporairement verrouillé"""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            
            # Compter les tentatives échouées des dernières 15 minutes
            c.execute('''
                SELECT COUNT(*) FROM LoginAttempts 
                WHERE email = ? 
                AND success = 0 
                AND attempt_time > datetime('now', '-15 minutes')
            ''', (email,))
            
            failed_attempts = c.fetchone()[0]
            conn.close()
            
            return failed_attempts >= 5  # Verrouillage après 5 tentatives
            
        except Exception as e:
            st.error(f"Erreur de vérification de verrouillage: {e}")
            return False
    
    def get_user_profile(self, user_id):
        """Récupère le profil utilisateur"""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            
            c.execute('''
                SELECT id, name, email, role, created_at, profile_data, skills, experience_level
                FROM Users 
                WHERE id = ?
            ''', (user_id,))
            
            profile = c.fetchone()
            conn.close()
            
            return profile
            
        except Exception as e:
            st.error(f"Erreur de récupération du profil: {e}")
            return None
    
    def update_user_profile(self, user_id, name, profile_data=None, skills=None, experience_level=None):
        """Met à jour le profil utilisateur"""
        try:
            conn = sqlite3.connect(self.db_path)
            c = conn.cursor()
            
            c.execute('''
                UPDATE Users 
                SET name = ?, profile_data = ?, skills = ?, experience_level = ?, updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (name, profile_data, skills, experience_level, user_id))
            
            conn.commit()
            conn.close()
            
            return True
            
        except Exception as e:
            st.error(f"Erreur de mise à jour du profil: {e}")
            return False

# Fonctions d'interface pour Streamlit
def show_login_form(auth_system):
    """Affiche le formulaire de connexion"""
    st.header("🔐 Connexion à SmartTalent Pro")
    
    with st.form("login_form"):
        email = st.text_input("📧 Email", placeholder="votre@email.com")
        password = st.text_input("🔒 Mot de passe", type="password", 
                               placeholder="Votre mot de passe")
        
        submitted = st.form_submit_button("🚀 Se Connecter", use_container_width=True)
        
        if submitted:
            if not email or not password:
                st.error("❌ Veuillez remplir tous les champs")
                return None
            
            user, message = auth_system.login_user(email, password)
            
            if user:
                st.success("✅ Connexion réussie!")
                
                # Stocker les informations utilisateur dans la session
                st.session_state.user = user
                st.session_state.user_id = user[0]
                st.session_state.user_role = user[4]
                st.session_state.user_name = user[1]
                
                time.sleep(1)
                st.rerun()
                
                return user
            else:
                st.error(f"❌ {message}")
    
    return None

def show_registration_form(auth_system):
    """Affiche le formulaire d'inscription"""
    st.header("👤 Créer un Compte SmartTalent Pro")
    
    with st.form("register_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input("👤 Nom complet", placeholder="Votre nom et prénom")
            email = st.text_input("📧 Email", placeholder="votre@email.com")
        
        with col2:
            password = st.text_input("🔒 Mot de passe", type="password", 
                                   placeholder="Créez un mot de passe")
            confirm_password = st.text_input("🔒 Confirmer le mot de passe", type="password",
                                           placeholder="Confirmez votre mot de passe")
            role = st.selectbox("🎭 Type de compte", ["candidat", "entreprise"])
        
        # Conditions d'utilisation
        agree = st.checkbox("J'accepte les conditions d'utilisation")
        
        submitted = st.form_submit_button("📝 Créer mon compte", use_container_width=True)
        
        if submitted:
            if not name or not email or not password:
                st.error("❌ Veuillez remplir tous les champs obligatoires")
                return False
            
            if len(password) < 6:
                st.error("❌ Le mot de passe doit contenir au moins 6 caractères")
                return False
            
            if password != confirm_password:
                st.error("❌ Les mots de passe ne correspondent pas")
                return False
            
            if not agree:
                st.error("❌ Veuillez accepter les conditions d'utilisation")
                return False
            
            success, message, session_id = auth_system.register_user(name, email, password, role)
            
            if success:
                st.success("✅ Compte créé avec succès! Vous pouvez maintenant vous connecter.")
                return True
            else:
                st.error(f"❌ {message}")
                return False
    
    return False

def show_profile_management(auth_system, user_id):
    """Affiche la gestion du profil utilisateur"""
    st.header("👤 Gestion du Profil")
    
    # Récupérer les données actuelles
    profile = auth_system.get_user_profile(user_id)
    
    if profile:
        with st.form("profile_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                name = st.text_input("Nom complet", value=profile[1])
                email = st.text_input("Email", value=profile[2], disabled=True)
                phone = st.text_input("Téléphone", placeholder="+33 1 23 45 67 89")
            
            with col2:
                location = st.text_input("Localisation", placeholder="Paris, France")
                job_title = st.text_input("Poste actuel", placeholder="Développeur Fullstack")
                experience = st.selectbox("Années d'expérience", ["0-2", "3-5", "6-10", "10+"])
            
            bio = st.text_area("Bio / Description", placeholder="Décrivez votre parcours et vos compétences...", height=100)
            
            # Compétences
            st.subheader("🔧 Compétences")
            tech_skills = st.text_area("Compétences techniques", placeholder="Python, JavaScript, React, SQL...", height=80)
            soft_skills = st.text_area("Compétences comportementales", placeholder="Communication, Leadership, Travail d'équipe...", height=80)
            
            if st.form_submit_button("💾 Sauvegarder le profil"):
                profile_data = f"{bio}|{phone}|{location}|{job_title}|{experience}"
                skills_data = f"{tech_skills}|{soft_skills}"
                
                if auth_system.update_user_profile(user_id, name, profile_data, skills_data, experience):
                    st.success("✅ Profil sauvegardé avec succès!")
                else:
                    st.error("❌ Erreur lors de la sauvegarde du profil")

def logout_user(auth_system):
    """Déconnecte l'utilisateur"""
    if 'session_id' in st.session_state:
        auth_system.logout_user(st.session_state.session_id)
    
    # Nettoyer la session
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    
    st.success("👋 Déconnexion réussie!")
    time.sleep(1)
    st.rerun()

# Fonctions de compatibilité pour l'application principale
def register_user(name, email, password, role):
    """Fonction d'inscription pour compatibilité"""
    auth_system = AuthenticationSystem()
    success, message, _ = auth_system.register_user(name, email, password, role)
    return success

def login_user(email, password):
    """Fonction de connexion pour compatibilité"""
    auth_system = AuthenticationSystem()
    user, message = auth_system.login_user(email, password)
    return user

# Test du module
if __name__ == "__main__":
    print("🔐 Test du module d'authentification...")
    
    auth = AuthenticationSystem()
    
    # Test d'inscription
    success, message, session_id = auth.register_user("Test User", "test@email.com", "password123", "candidat")
    print(f"Inscription: {success} - {message}")
    
    # Test de connexion
    user, message = auth.login_user("test@email.com", "password123")
    print(f"Connexion: {user is not None} - {message}")
    
    # Test de session
    if session_id:
        user_data = auth.verify_session(session_id)
        print(f"Session valide: {user_data is not None}")
    
    print("✅ Tests d'authentification terminés")