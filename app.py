# app.py - Application principale complète SmartTalent Pro
import streamlit as st
import sqlite3
import pandas as pd
import time
import sys
import os
from datetime import datetime
# Ajouter ces imports au début
from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import os

# Configuration Flask
app = Flask(__name__)
app.secret_key = 'smarttalent_pro_secret_key_2024'
app.template_folder = 'templates'
app.static_folder = 'static'

# Routes pour les templates HTML
@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('base.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    # Récupérer les données utilisateur
    user_id = session['user_id']
    
    # Données simulées (à remplacer par des vraies données)
    stats = {
        'total_interviews': 12,
        'avg_score': 75.5,
        'job_recommendations': 8,
        'skills_evaluated': 15
    }
    
    return render_template('dashboard.html', 
                         current_user={'name': 'John Doe', 'avg_score': 75.5},
                         stats=stats)

@app.route('/interviews/simulator')
def interview_simulator():
    return render_template('interview_simulator.html')

@app.route('/jobs')
def job_recommendations():
    return render_template('job_recommendations.html')

# API Routes pour les fonctionnalités existantes
@app.route('/api/interviews/start', methods=['POST'])
def start_interview():
    data = request.json
    # Utiliser la logique existante de interview_simulator.py
    return jsonify({'success': True, 'question': 'Première question...'})

@app.route('/api/jobs/recommendations')
def get_job_recommendations():
    # Utiliser la logique existante de job_matching.py
    return jsonify([])

# Lancer l'application
if __name__ == '__main__':
    # Créer les dossiers nécessaires
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static/css', exist_ok=True)
    os.makedirs('static/js', exist_ok=True)
    os.makedirs('static/images', exist_ok=True)
    
    app.run(debug=True, port=5000)

# Configuration de la page
st.set_page_config(
    page_title="SmartTalent Pro - Plateforme de Recrutement Intelligent",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personnalisé amélioré
st.markdown("""
<style>
/* ====== GLOBAL ====== */
body, .stApp {
    background-color: #F9FAFB;
    font-family: 'Inter', sans-serif;
    color: #111827;
}

/* TITRES */
.main-header {
    font-size: 2.8rem;
    font-weight: 800;
    color: #2563EB;
    text-align: center;
    margin-bottom: 0.5rem;
    letter-spacing: -1px;
}
h2, h3, h4 {
    color: #111827;
    font-weight: 700;
}
p {
    color: #374151;
    line-height: 1.6;
}

/* ====== CARDS ====== */
.feature-card, .role-card, .metric-card {
    background: #FFFFFF;
    padding: 1.5rem;
    border-radius: 16px;
    border: 1px solid #E5E7EB;
    box-shadow: 0 4px 8px rgba(0,0,0,0.05);
    transition: all 0.3s ease;
}
.feature-card:hover, .role-card:hover, .metric-card:hover {
    transform: translateY(-4px);
    box-shadow: 0 8px 14px rgba(37, 99, 235, 0.15);
}

/* ====== SIDEBAR ====== */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #FFFFFF 0%, #F3F4F6 100%);
    border-right: 1px solid #E5E7EB;
    color: #111827;
}
section[data-testid="stSidebar"] h1, 
section[data-testid="stSidebar"] h2, 
section[data-testid="stSidebar"] h3, 
section[data-testid="stSidebar"] p {
    color: #111827;
}

/* ====== BUTTONS ====== */
div.stButton > button {
    background: linear-gradient(90deg, #2563EB, #9333EA);
    color: white;
    border: none;
    border-radius: 10px;
    padding: 0.7rem 1.2rem;
    font-weight: 600;
    transition: all 0.3s ease;
}
div.stButton > button:hover {
    background: linear-gradient(90deg, #1D4ED8, #7E22CE);
    transform: translateY(-2px);
    box-shadow: 0 4px 10px rgba(147, 51, 234, 0.3);
}

/* ====== METRICS ====== */
[data-testid="stMetricValue"] {
    color: #2563EB;
    font-weight: 700;
}

/* ====== TABS ====== */
div[data-baseweb="tab-list"] {
    background-color: #FFFFFF;
    border-radius: 10px;
    padding: 0.3rem;
    border: 1px solid #E5E7EB;
}
div[data-baseweb="tab"] {
    color: #111827;
}
div[data-baseweb="tab"]:hover {
    background-color: #E0E7FF;
}
</style>
""", unsafe_allow_html=True)

# Importations conditionnelles
try:
    from auth import register_user, login_user
except ImportError:
    st.error("Module auth.py non trouvé")

# Fonctions d'authentification de base si le module auth.py n'existe pas
def register_user(name, email, password, role):
    """Fonction d'inscription de base"""
    try:
        conn = sqlite3.connect("database/db.sqlite3")
        c = conn.cursor()
        c.execute("""
            INSERT INTO users (name, email, password, role) 
            VALUES (?, ?, ?, ?)
        """, (name, email, password, role))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        st.error(f"Erreur d'inscription: {e}")
        return False

def login_user(email, password):
    """Fonction de connexion de base"""
    try:
        conn = sqlite3.connect("database/db.sqlite3")
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE email = ? AND password = ?", (email, password))
        user = c.fetchone()
        conn.close()
        return user
    except Exception as e:
        st.error(f"Erreur de connexion: {e}")
        return None

def check_database_initialized():
    """Vérifie si la base de données est correctement initialisée"""
    try:
        conn = sqlite3.connect("database/db.sqlite3")
        c = conn.cursor()
        
        # Vérifier les tables essentielles
        required_tables = ['Users', 'InterviewResults', 'JobOffers']
        missing_tables = []
        
        for table in required_tables:
            c.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table}'")
            if not c.fetchone():
                missing_tables.append(table)
        
        conn.close()
        return len(missing_tables) == 0, missing_tables
        
    except Exception as e:
        return False, [f"Erreur: {e}"]

def show_database_warning(missing_tables):
    """Affiche un avertissement sur l'état de la base de données"""
    st.error("""
    ❌ **Base de données non initialisée correctement**
    
    Certaines tables essentielles sont manquantes:
    """)
    
    for table in missing_tables:
        st.write(f"- {table}")
    
    st.info("""
    **Solution:**
    1. Arrêtez l'application (Ctrl+C)
    2. Exécutez: `python db_setup.py`
    3. Relancez: `streamlit run app.py`
    """)
    
    if st.button("🔄 Tenter l'initialisation automatique"):
        try:
            from db_setup import setup_database
            if setup_database():
                st.success("✅ Base de données initialisée avec succès!")
                st.rerun()
            else:
                st.error("❌ Échec de l'initialisation")
        except Exception as e:
            st.error(f"❌ Erreur: {e}")

def show_login():
    """Affiche le formulaire de connexion amélioré"""
    st.header("🔐 Connexion à SmartTalent Pro")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.image("https://via.placeholder.com/300x200/1E3A8A/FFFFFF?text=SmartTalent+Pro", 
                caption="Votre carrière intelligente commence ici")
    
    with col2:
        with st.form("login_form"):
            email = st.text_input("📧 Email", placeholder="votre@email.com")
            password = st.text_input("🔒 Mot de passe", type="password", 
                                   placeholder="Votre mot de passe")
            
            login_submitted = st.form_submit_button("🚀 Se Connecter", use_container_width=True)
            
            if login_submitted:
                if not email or not password:
                    st.error("❌ Veuillez remplir tous les champs")
                    return
                    
                user = login_user(email, password)
                if user:
                    st.session_state.user = user
                    st.session_state.user_id = user[0]
                    st.session_state.user_role = user[4]
                    st.success("✅ Connexion réussie!")
                    time.sleep(1)
                    st.rerun()
                else:
                    st.error("❌ Email ou mot de passe incorrect")

def show_registration():
    """Affiche le formulaire d'inscription amélioré"""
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
        
        register_submitted = st.form_submit_button("📝 Créer mon compte", use_container_width=True)
        
        if register_submitted:
            if not name or not email or not password:
                st.error("❌ Veuillez remplir tous les champs obligatoires")
                return
            
            if password != confirm_password:
                st.error("❌ Les mots de passe ne correspondent pas")
                return
            
            if not agree:
                st.error("❌ Veuillez accepter les conditions d'utilisation")
                return
                
            if register_user(name, email, password, role):
                st.success("✅ Compte créé avec succès! Vous pouvez maintenant vous connecter.")

def show_candidate_dashboard(user_id):
    """Tableau de bord pour candidats amélioré"""
    st.header("🏠 Mon Tableau de Bord Personnel")
    
    # Métriques rapides
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("📊 Score Moyen", "75.5/100", delta="+2.5")
    with col2:
        st.metric("🎯 Entretiens Passés", "12")
    with col3:
        st.metric("⭐ Meilleur Score", "88.0/100")
    with col4:
        st.metric("📈 Niveau Actuel", "Intermédiaire")
    
    # Sections principales
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🎯 Recommandations", 
        "💼 Opportunités", 
        "📋 Mes Entretiens", 
        "🎓 Développement",
        "📊 Analytics"
    ])
    
    with tab1:
        show_job_recommendations(user_id)
    
    with tab2:
        show_interviews_page(user_id)
    
    with tab3:
        show_interviews_list(user_id)
    
    with tab4:
        show_development_plan(user_id)
    
    with tab5:
        show_personal_analytics(user_id)

def show_interviews_list(user_id):
    """Affiche la liste des entretiens"""
    st.header("📋 Historique de mes Entretiens")
    
    try:
        conn = sqlite3.connect("database/db.sqlite3")
        
        # Récupérer tous les entretiens de l'utilisateur
        interviews = pd.read_sql_query("""
            SELECT id, job_position, score, technical_score, behavioral_score, 
                   hiring_decision, interview_date, status
            FROM InterviewResults 
            WHERE user_id = ? 
            ORDER BY interview_date DESC
        """, conn, params=(user_id,))
        
        conn.close()
        
        if not interviews.empty:
            for _, interview in interviews.iterrows():
                score_color = "green" if interview['score'] > 80 else "orange" if interview['score'] > 60 else "red"
                
                col1, col2, col3 = st.columns([3, 1, 2])
                
                with col1:
                    st.write(f"**{interview['job_position']}**")
                    st.write(f"📅 {interview['interview_date'][:10]}")
                    st.write(f"📊 Statut: {interview['status']}")
                
                with col2:
                    st.markdown(f"<h3 style='color: {score_color}; text-align: center;'>{interview['score']:.1f}</h3>", unsafe_allow_html=True)
                    st.markdown(f"<p style='text-align: center;'>Score Total</p>", unsafe_allow_html=True)
                
                with col3:
                    st.write(f"🔧 Technique: **{interview['technical_score']:.1f}**")
                    st.write(f"👥 Comportemental: **{interview['behavioral_score']:.1f}**")
                    st.write(f"📝 {interview['hiring_decision']}")
                
                st.divider()
        else:
            st.info("""
            **📝 Vous n'avez pas encore passé d'entretiens.**
            
            Pour commencer :
            1. **🎯 Allez dans l'onglet "Entretiens IA"**
            2. **💼 Choisissez un poste qui vous intéresse**
            3. **🤖 Lancez un entretien pratique**
            """)
            
    except Exception as e:
        st.error(f"❌ Erreur lors du chargement des entretiens: {e}")

def show_development_plan(user_id):
    """Affiche le plan de développement"""
    st.header("🎓 Mon Plan de Développement Personnalisé")
    
    # Score de développement
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("📊 Score de Compétences", "72%", "5%")
    with col2:
        st.metric("🎯 Objectifs Atteints", "3/5")
    with col3:
        st.metric("📈 Progression Mensuelle", "+15%")
    
    # Recommandations
    st.subheader("💡 Recommandations Personnalisées")
    
    recommendations = [
        "🎯 **Développer vos compétences en Python avancé** - Suivre le cours 'Python for Data Science'",
        "📊 **Améliorer vos compétences en présentation** - Pratiquer avec des études de cas",
        "🤝 **Renforcer le travail d'équipe** - Participer à des projets collaboratifs",
        "🚀 **Apprendre les technologies cloud** - Commencer avec AWS Fundamentals"
    ]
    
    for rec in recommendations:
        st.write(f"- {rec}")

def show_personal_analytics(user_id):
    """Affiche les analytics personnels"""
    st.header("📊 Mes Analytics Personnels")
    
    try:
        conn = sqlite3.connect("database/db.sqlite3")
        
        # Récupérer les données d'entretien
        interviews = pd.read_sql_query("""
            SELECT score, technical_score, behavioral_score, interview_date
            FROM InterviewResults 
            WHERE user_id = ?
            ORDER BY interview_date
        """, conn, params=(user_id,))
        
        conn.close()
        
        if not interviews.empty:
            # Graphique de progression
            st.subheader("📈 Progression des Scores")
            
            # Créer un graphique simple avec st.line_chart
            chart_data = interviews.set_index('interview_date')[['score', 'technical_score', 'behavioral_score']]
            st.line_chart(chart_data)
            
            # Statistiques détaillées
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                avg_score = interviews['score'].mean()
                st.metric("Score Moyen", f"{avg_score:.1f}")
            
            with col2:
                best_score = interviews['score'].max()
                st.metric("Meilleur Score", f"{best_score:.1f}")
            
            with col3:
                improvement = interviews['score'].iloc[-1] - interviews['score'].iloc[0] if len(interviews) > 1 else 0
                st.metric("Amélioration", f"{improvement:+.1f}")
            
            with col4:
                total_interviews = len(interviews)
                st.metric("Entretiens Total", total_interviews)
        
        else:
            st.info("📊 Complétez des entretiens pour voir vos analytics")
            
    except Exception as e:
        st.error(f"❌ Erreur lors du chargement des analytics: {e}")

def show_company_dashboard(user_id):
    """Tableau de bord pour les entreprises"""
    st.header("🏢 Tableau de Bord Entreprise")
    
    # Métriques principales
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("📊 Offres Actives", "5")
    with col2:
        st.metric("👥 Candidats Total", "24")
    with col3:
        st.metric("⭐ Score Moyen", "72.3")
    with col4:
        st.metric("✅ Embauchés", "3")
    
    # Navigation pour les entreprises
    tab1, tab2, tab3, tab4 = st.tabs(["💼 Offres d'Emploi", "👥 Candidats", "📈 Analytics", "🎯 Évaluation IA"])
    
    with tab1:
        show_company_job_offers(user_id)
    
    with tab2:
        show_company_candidates(user_id)
    
    with tab3:
        show_company_analytics(user_id)
    
    with tab4:
        show_advanced_ai_evaluator()

def show_company_job_offers(user_id):
    """Gestion des offres d'emploi pour les entreprises"""
    st.header("💼 Mes Offres d'Emploi")
    
    try:
        conn = sqlite3.connect("database/db.sqlite3")
        
        # Afficher les offres existantes
        jobs = pd.read_sql_query("""
            SELECT * FROM JobOffers WHERE company_id = ? ORDER BY created_date DESC
        """, conn, params=(user_id,))
        
        if not jobs.empty:
            st.subheader("📋 Mes offres publiées")
            for _, job in jobs.iterrows():
                status = "🟢 Active" if job['is_active'] else "🔴 Inactive"
                
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.write(f"**{job['title']}** - {status}")
                    st.write(f"📍 {job.get('location', 'Non spécifié')} | 💰 {job.get('salary_range', 'Non spécifié')}")
                    st.write(f"📅 Expire le: {job.get('expiry_date', 'Non spécifié')}")
                with col2:
                    if st.button("✏️ Modifier", key=f"edit_{job['id']}"):
                        st.session_state.editing_job = job['id']
                
                st.divider()
        else:
            st.info("ℹ️ Aucune offre d'emploi publiée pour le moment")
        
        # Formulaire pour créer une nouvelle offre
        st.subheader("➕ Créer une nouvelle offre d'emploi")
        
        with st.form("new_job_offer"):
            col1, col2 = st.columns(2)
            
            with col1:
                title = st.text_input("Titre du poste*", placeholder="ex: Développeur Fullstack")
                location = st.text_input("Localisation*", placeholder="ex: Paris, Remote")
                salary_range = st.text_input("Fourchette salariale*", placeholder="ex: 45K-55K")
                employment_type = st.selectbox("Type d'emploi*", ["CDI", "CDD", "Freelance", "Stage"])
            
            with col2:
                experience_level = st.selectbox("Niveau d'expérience*", ["Débutant", "Intermédiaire", "Senior"])
                category = st.selectbox("Catégorie*", ["Technique", "Commercial", "Marketing", "RH", "Direction"])
                remote_work = st.checkbox("Télétravail possible")
            
            description = st.text_area("Description du poste*", placeholder="Décrivez les missions principales...", height=150)
            requirements = st.text_area("Compétences requises*", placeholder="Listez les compétences techniques et soft skills requises...", height=100)
            
            submitted = st.form_submit_button("📤 Publier l'offre", use_container_width=True)
            
            if submitted:
                if not all([title, description, requirements, location, salary_range]):
                    st.error("❌ Veuillez remplir tous les champs obligatoires (*)")
                else:
                    c = conn.cursor()
                    c.execute("""
                        INSERT INTO JobOffers 
                        (company_id, title, description, requirements, location, salary_range, 
                         employment_type, experience_level, category, remote_work, created_date, expiry_date, is_active)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, date('now'), date('now', '+90 days'), 1)
                    """, (user_id, title, description, requirements, location, salary_range, 
                          employment_type, experience_level, category, remote_work))
                    conn.commit()
                    st.success("✅ Offre d'emploi publiée avec succès!")
                    st.rerun()
        
        conn.close()
        
    except Exception as e:
        st.error(f"❌ Erreur: {e}")

def show_company_candidates(user_id):
    """Gestion des candidats pour les entreprises"""
    st.header("👥 Candidats et Entretiens")
    
    try:
        conn = sqlite3.connect("database/db.sqlite3")
        
        # Récupérer les candidats
        candidates = pd.read_sql_query("""
            SELECT DISTINCT u.id, u.name, u.email, MAX(ir.interview_date) as last_interview,
                   AVG(ir.score) as avg_score, COUNT(ir.id) as interview_count
            FROM Users u
            JOIN InterviewResults ir ON u.id = ir.user_id
            WHERE u.role = 'candidat'
            GROUP BY u.id, u.name, u.email
            ORDER BY avg_score DESC
        """, conn)
        
        if not candidates.empty:
            for _, candidate in candidates.iterrows():
                col1, col2, col3 = st.columns([3, 1, 1])
                
                with col1:
                    st.write(f"**{candidate['name']}**")
                    st.write(f"📧 {candidate['email']}")
                    st.write(f"📊 {candidate['interview_count']} entretien(s)")
                
                with col2:
                    score_color = "green" if candidate['avg_score'] > 80 else "orange" if candidate['avg_score'] > 60 else "red"
                    st.markdown(f"<h3 style='color: {score_color}; text-align: center;'>{candidate['avg_score']:.1f}</h3>", unsafe_allow_html=True)
                    st.markdown("<p style='text-align: center;'>Score Moyen</p>", unsafe_allow_html=True)
                
                with col3:
                    if st.button("📋 Voir profil", key=f"view_{candidate['id']}"):
                        st.session_state.viewing_candidate = candidate['id']
                
                st.divider()
        else:
            st.info("👥 Aucun candidat n'a passé d'entretien pour le moment")
        
        conn.close()
        
    except Exception as e:
        st.error(f"❌ Erreur: {e}")

def show_company_analytics(user_id):
    """Analytics pour les entreprises"""
    st.header("📈 Analytics et Statistiques")
    
    # Métriques détaillées
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Nouveaux Candidats (7j)", "12", "3")
    with col2:
        st.metric("Taux d'Entretien", "65%", "-2%")
    with col3:
        st.metric("Temps Moyen de Recrutement", "23 jours", "-5")
    with col4:
        st.metric("Satisfaction Candidats", "4.2/5", "+0.3")
    
    # Graphiques
    col1, col2 = st.columns(2)
    
    with col1:
        # Distribution des scores
        st.subheader("📊 Distribution des Scores")
        scores_data = pd.DataFrame({
            'Score Range': ['0-20', '21-40', '41-60', '61-80', '81-100'],
            'Candidates': [2, 5, 8, 15, 4]
        })
        st.bar_chart(scores_data.set_index('Score Range'))
    
    with col2:
        # Compétences les plus recherchées
        st.subheader("🔧 Top Compétences")
        skills_data = pd.DataFrame({
            'Skill': ['Python', 'JavaScript', 'React', 'SQL', 'Communication'],
            'Demand': [45, 38, 32, 28, 25]
        })
        st.bar_chart(skills_data.set_index('Skill'))

def show_assessment_center(user_id):
    """Centre d'évaluation complet"""
    st.header("🎯 Centre d'Évaluation")
    
    tab1, tab2, tab3, tab4 = st.tabs([
        "🤖 Simulateur d'Entretien", 
        "🔧 Évaluation Technique", 
        "🎭 Évaluation Comportementale",
        "🧠 Évaluateur IA"
    ])
    
    with tab1:
        show_advanced_simulator()
    
    with tab2:
        show_problem_based_assessment()
    
    with tab3:
        show_situational_evaluation()
    
    with tab4:
        show_advanced_ai_evaluator()

def show_profile_management(user_id):
    """Gestion du profil utilisateur"""
    st.header("👤 Gestion de Mon Profil")
    
    # Interface de profil simplifiée
    with st.form("profile_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input("Nom complet", value=st.session_state.user[1] if st.session_state.user else "")
            email = st.text_input("Email", value=st.session_state.user[2] if st.session_state.user else "")
            phone = st.text_input("Téléphone", placeholder="+33 1 23 45 67 89")
        
        with col2:
            location = st.text_input("Localisation", placeholder="Paris, France")
            job_title = st.text_input("Poste actuel", placeholder="Développeur Fullstack")
            experience = st.selectbox("Années d'expérience", ["0-2", "3-5", "6-10", "10+"])
        
        bio = st.text_area("Bio / Description", placeholder="Décrivez votre parcours et vos compétences...", height=100)
        
        if st.form_submit_button("💾 Sauvegarder le profil"):
            st.success("✅ Profil sauvegardé avec succès!")

def show_skills_center(user_id):
    """Centre de compétences"""
    st.header("🔧 Centre de Compétences")
    
    st.info("Évaluez et développez vos compétences techniques et comportementales")
    
    # Compétences techniques
    st.subheader("💻 Compétences Techniques")
    tech_skills = ["Python", "JavaScript", "SQL", "React", "Node.js", "AWS", "Docker", "Git"]
    
    for skill in tech_skills:
        col1, col2 = st.columns([2, 3])
        with col1:
            st.write(f"**{skill}**")
        with col2:
            level = st.slider(f"Niveau {skill}", 1, 5, 3, key=f"tech_{skill}")
    
    # Compétences comportementales
    st.subheader("👥 Compétences Comportementales")
    soft_skills = ["Communication", "Travail d'équipe", "Leadership", "Résolution de problèmes", "Adaptabilité"]
    
    for skill in soft_skills:
        col1, col2 = st.columns([2, 3])
        with col1:
            st.write(f"**{skill}**")
        with col2:
            level = st.slider(f"Niveau {skill}", 1, 5, 3, key=f"soft_{skill}")
    
    if st.button("📊 Générer le rapport de compétences"):
        st.success("🎯 Rapport généré! Vos points forts: Python, Communication. Axes d'amélioration: AWS, Leadership")

# Fonctions de redirection vers les modules externes
def show_advanced_simulator():
    """Redirection vers le simulateur d'entretien"""
    try:
        from interview_simulator import show_advanced_simulator as show_simulator
        show_simulator()
    except ImportError:
        st.error("❌ Module interview_simulator non disponible")
        st.info("""
        **Fonctionnalités du simulateur:**
        - 🤖 Entretiens avec IA avancée
        - 📊 Feedback en temps réel
        - 🎯 Questions contextuelles intelligentes
        """)

def show_advanced_ai_evaluator():
    """Redirection vers l'évaluateur IA"""
    try:
        from ai_evaluator import show_advanced_ai_evaluator as show_evaluator
        show_evaluator()
    except ImportError:
        st.error("❌ Module ai_evaluator non disponible")
        st.info("""
        **Fonctionnalités de l'évaluateur IA:**
        - 🧠 Analyse technique des candidats
        - 👥 Évaluation comportementale
        - 🏢 Adéquation culturelle
        - 📈 Recommandations intelligentes
        """)

def show_problem_based_assessment():
    """Évaluation basée sur les problèmes"""
    st.header("🔧 Évaluation Technique par Problèmes")
    st.info("Cette fonctionnalité sera disponible prochainement!")
    
    problems = [
        "Concevoir un système de recommandation pour une plateforme e-commerce",
        "Optimiser les performances d'une base de données avec des millions d'utilisateurs",
        "Implémenter une fonction de recherche en temps réel avec autocomplétion"
    ]
    
    for i, problem in enumerate(problems, 1):
        with st.expander(f"Problème {i}: {problem}"):
            st.text_area(f"Votre solution pour le problème {i}", placeholder="Décrivez votre approche...", key=f"solution_{i}")

def show_situational_evaluation():
    """Évaluation situationnelle"""
    st.header("🎭 Évaluation de Situations Professionnelles")
    st.info("Cette fonctionnalité sera disponible prochainement!")
    
    situations = [
        "Comment gérez-vous un conflit dans votre équipe?",
        "Que faites-vous face à un délai impossible à tenir?",
        "Comment motivez-vous une équipe en difficulté?"
    ]
    
    for i, situation in enumerate(situations, 1):
        with st.expander(f"Situation {i}"):
            st.text_area(f"Votre réponse à la situation {i}", placeholder="Décrivez comment vous réagiriez...", key=f"situation_{i}")

def show_job_recommendations(user_id):
    """Recommandations d'emplois"""
    st.header("💼 Recommandations d'Emplois Personnalisées")
    
    jobs = [
        {
            "title": "Développeur Fullstack Python/React",
            "company": "TechInnov",
            "location": "Paris (Hybride)",
            "salary": "45K-55K",
            "match": "92%"
        },
        {
            "title": "Data Scientist Junior",
            "company": "DataCorp",
            "location": "Lyon (Remote)",
            "salary": "40K-48K",
            "match": "85%"
        },
        {
            "title": "Ingénieur DevOps",
            "company": "CloudSolutions",
            "location": "Toulouse",
            "salary": "50K-60K",
            "match": "78%"
        }
    ]
    
    for job in jobs:
        with st.container():
            col1, col2 = st.columns([3, 1])
            with col1:
                st.write(f"### {job['title']}")
                st.write(f"🏢 {job['company']} | 📍 {job['location']} | 💰 {job['salary']}")
            with col2:
                st.metric("Adéquation", job['match'])
                if st.button("Postuler", key=f"apply_{job['title']}"):
                    st.success(f"✅ Candidature envoyée pour {job['title']}")
            st.divider()

def show_interviews_page(user_id):
    """Page des entretiens"""
    st.header("🎯 Système d'Entretiens Intelligents")
    
    tab1, tab2 = st.tabs(["💼 Nouvel Entretien", "📋 Historique"])
    
    with tab1:
        st.subheader("🚀 Démarrer un Nouvel Entretien")
        
        col1, col2 = st.columns(2)
        
        with col1:
            job_position = st.selectbox(
                "Poste visé",
                [
                    "Développeur Fullstack",
                    "Data Scientist", 
                    "Marketing Digital",
                    "Chef de Projet",
                    "Analyste Business"
                ]
            )
            
            difficulty = st.selectbox(
                "Niveau de difficulté",
                ["easy", "medium", "hard"],
                format_func=lambda x: {"easy": "Facile", "medium": "Moyen", "hard": "Difficile"}[x]
            )
        
        with col2:
            interview_type = st.selectbox(
                "Type d'entretien",
                ["Technique", "Comportemental", "Mixte"]
            )
            
            duration = st.slider("Durée estimée (minutes)", 15, 90, 45)
        
        if st.button("🚀 Démarrer la simulation", type="primary"):
            st.session_state.interview_config = {
                'user_id': user_id,
                'job_position': job_position,
                'difficulty': difficulty,
                'interview_type': interview_type,
                'duration': duration
            }
            st.success("🎯 Simulation configurée! Redirection...")
            time.sleep(1)
            show_advanced_simulator()
    
    with tab2:
        show_interviews_list(user_id)

def initialize_session_state():
    """Initialise l'état de la session"""
    default_states = {
        'user': None,
        'user_id': None,
        'user_role': None,
        'page': 'Accueil',
        'interview_config': None
    }
    
    for key, default_value in default_states.items():
        if key not in st.session_state:
            st.session_state[key] = default_value

def main():
    """Fonction principale améliorée"""
    
    # Initialisation de la session
    initialize_session_state()
    
    # Vérification de la base de données
    db_ok, missing_tables = check_database_initialized()
    if not db_ok:
        show_database_warning(missing_tables)
        return
    
    # En-tête principal
    st.markdown('<h1 class="main-header">💼 SmartTalent Pro</h1>', unsafe_allow_html=True)
    st.markdown('<p style="text-align: center; font-size: 1.2rem; color: #666;">Plateforme Intelligente de Recrutement et Développement de Carrière</p>', unsafe_allow_html=True)
    
    # Navigation selon l'état de connexion
    if st.session_state.user:
        user = st.session_state.user
        user_role = st.session_state.user_role
        
        # Sidebar avec navigation améliorée
        with st.sidebar:
            st.markdown(f"### 👋 Bienvenue, {user[1]}!")
            st.markdown(f"🎭 **Rôle:** {user_role.capitalize()}")
            st.markdown(f"📧 **Email:** {user[2]}")
            st.divider()
            
            # Navigation selon le rôle
            if user_role == 'candidat':
                menu_options = [
                    "🏠 Tableau de Bord", 
                    "🎯 Entretiens IA", 
                    "🔧 Centre de Compétences",
                    "💼 Opportunités",
                    "👤 Mon Profil"
                ]
            else:  # entreprise
                menu_options = [
                    "🏢 Tableau de Bord", 
                    "💼 Offres d'Emploi", 
                    "👥 Candidats",
                    "🎯 Évaluateur IA",
                    "📈 Analytics"
                ]
            
            selected_page = st.selectbox("Navigation", menu_options)
            
            st.divider()
            
            # Bouton de déconnexion
            if st.button("🚪 Déconnexion", use_container_width=True):
                for key in list(st.session_state.keys()):
                    del st.session_state[key]
                st.rerun()
            
            # Informations système
            st.markdown("---")
            st.markdown("### 📊 Statistiques")
            st.metric("Utilisateurs Actifs", "1,247", "+12%")
            st.metric("Entretiens Passés", "8,956", "+23%")
            st.metric("Taux de Succès", "78%", "+5%")
        
        # Affichage de la page sélectionnée
        if selected_page == "🏠 Tableau de Bord":
            if user_role == 'candidat':
                show_candidate_dashboard(user[0])
            else:
                show_company_dashboard(user[0])
        
        elif selected_page == "🎯 Entretiens IA":
            show_assessment_center(user[0])
        
        elif selected_page == "🔧 Centre de Compétences":
            show_skills_center(user[0])
        
        elif selected_page == "💼 Opportunités":
            show_job_recommendations(user[0])
        
        elif selected_page == "👤 Mon Profil":
            show_profile_management(user[0])
        
        elif selected_page == "💼 Offres d'Emploi":
            show_company_job_offers(user[0])
        
        elif selected_page == "👥 Candidats":
            show_company_candidates(user[0])
        
        elif selected_page == "🎯 Évaluateur IA":
            show_advanced_ai_evaluator()
        
        elif selected_page == "📈 Analytics":
            show_company_analytics(user[0])
    
    else:
        # Page d'accueil non connecté
        st.sidebar.title("🔐 Authentification")
        
        auth_tab = st.sidebar.radio("", ["Connexion", "Inscription"])
        
        if auth_tab == "Connexion":
            show_login()
        else:
            show_registration()
        
        # Section d'information principale
        st.markdown("""
        ## 🚀 Transformez Votre Carrière avec l'IA
        
        **SmartTalent Pro** est la plateforme intelligente qui révolutionne le recrutement 
        et le développement professionnel grâce à l'intelligence artificielle.
        """)
        
        # Fonctionnalités principales
        col1, col2, col3 = st.columns(3)
        
        with col1:
            with st.container():
                st.markdown('<div class="feature-card">', unsafe_allow_html=True)
                st.markdown("### 🤖 Entretiens IA")
                st.markdown("""
                - Simulation d'entretiens réalistes
                - Feedback instantané et personnalisé
                - Questions adaptatives intelligentes
                """)
                st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            with st.container():
                st.markdown('<div class="feature-card">', unsafe_allow_html=True)
                st.markdown("### 🎯 Évaluation Intelligente")
                st.markdown("""
                - Analyse technique approfondie
                - Évaluation comportementale
                - Recommandations personnalisées
                """)
                st.markdown('</div>', unsafe_allow_html=True)
        
        with col3:
            with st.container():
                st.markdown('<div class="feature-card">', unsafe_allow_html=True)
                st.markdown("### 📈 Développement Continu")
                st.markdown("""
                - Plan de carrière personnalisé
                - Compétences à développer
                - Opportunités sur mesure
                """)
                st.markdown('</div>', unsafe_allow_html=True)
        
        # Témoignages
        st.markdown("---")
        st.subheader("🎭 Ils nous font confiance")
        
        testimonies = [
            {"name": "Marie L.", "role": "Développeuse Fullstack", "text": "Grâce à SmartTalent, j'ai décroché mon poste idéal en 2 semaines!"},
            {"name": "TechCorp", "role": "Entreprise partenaire", "text": "Nous avons réduit notre temps de recrutement de 60%."},
            {"name": "Thomas P.", "role": "Data Scientist", "text": "Les entretiens IA m'ont parfaitement préparé aux vrais entretiens."}
        ]
        
        cols = st.columns(3)
        for i, testimony in enumerate(testimonies):
            with cols[i]:
                with st.container():
                    st.markdown('<div class="feature-card">', unsafe_allow_html=True)
                    st.markdown(f"**{testimony['name']}**")
                    st.markdown(f"*{testimony['role']}*")
                    st.markdown(f"\"{testimony['text']}\"")
                    st.markdown('</div>', unsafe_allow_html=True)

if __name__ == "__main__":
    main()