# interview_system.py - Système d'entretien amélioré
import streamlit as st
import sqlite3
import pandas as pd
from simulation import run_simulation

def show_interviews_page(user_id):
    """Affiche la page principale des entretiens"""
    
    st.header("🎯 Système d'Entretiens Intelligents")
    
    # Navigation des entretiens
    tab1, tab2, tab3 = st.tabs(["💼 Nouvel Entretien", "📋 Historique", "📊 Préparation"])
    
    with tab1:
        show_new_interview(user_id)
    
    with tab2:
        show_interview_history(user_id)
    
    with tab3:
        show_interview_preparation()

def show_new_interview(user_id):
    """Affiche l'interface pour démarrer un nouvel entretien"""
    
    st.subheader("🚀 Démarrer un Nouvel Entretien")
    
    # Sélection du poste
    col1, col2 = st.columns([2, 1])
    
    with col1:
        job_position = st.selectbox(
            "Poste visé",
            [
                "Développeur Fullstack",
                "Data Scientist", 
                "Marketing Digital",
                "Chef de Projet",
                "Analyste Business",
                "Designer UX/UI"
            ]
        )
    
    with col2:
        difficulty = st.selectbox(
            "Niveau de difficulté",
            ["easy", "medium", "hard"],
            format_func=lambda x: {"easy": "Facile", "medium": "Moyen", "hard": "Difficile"}[x]
        )
    
    # Description du poste sélectionné
    job_descriptions = {
        "Développeur Fullstack": """
        **Missions principales:**
        - Développement d'applications web complètes (frontend + backend)
        - Conception et maintenance de bases de données
        - Collaboration avec les équipes design et produit
        - Déploiement et monitoring des applications
        
        **Compétences évaluées:** Python, JavaScript, React, Node.js, SQL, Git
        """,
        
        "Data Scientist": """
        **Missions principales:**
        - Analyse de données et création de modèles prédictifs
        - Nettoyage et préparation des données
        - Développement d'algorithmes de machine learning
        - Présentation des résultats aux parties prenantes
        
        **Compétences évaluées:** Python, Machine Learning, Statistiques, SQL, Data Visualization
        """,
        
        "Marketing Digital": """
        **Missions principales:**
        - Gestion de campagnes publicitaires
        - Analyse des performances marketing
        - Optimisation SEO et contenu
        - Stratégie réseaux sociaux
        
        **Compétences évaluées:** Analytics, SEO, Réseaux sociaux, Stratégie marketing
        """
    }
    
    st.info(job_descriptions.get(job_position, "Sélectionnez un poste pour voir les détails"))
    
    # Options d'entretien
    st.subheader("⚙️ Configuration de l'Entretien")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        interview_type = st.selectbox(
            "Type d'entretien",
            ["Technique", "Comportemental", "Mixte"]
        )
    
    with col2:
        duration = st.slider("Durée estimée (minutes)", 15, 90, 45)
    
    with col3:
        questions_count = st.slider("Nombre de questions", 5, 20, 10)
    
    # Démarrer l'entretien
    st.markdown("---")
    st.subheader("🎯 Prêt à commencer?")
    
    if st.button("🚀 Démarrer l'Entretien", type="primary", use_container_width=True):
        st.session_state.interview_config = {
            'user_id': user_id,
            'job_position': job_position,
            'difficulty': difficulty,
            'interview_type': interview_type,
            'duration': duration,
            'questions_count': questions_count
        }
        st.rerun()
    
    # Si un entretien est en cours
    if 'interview_config' in st.session_state:
        config = st.session_state.interview_config
        if config['user_id'] == user_id:
            run_simulation(user_id, config['job_position'], config['difficulty'])

def show_interview_history(user_id):
    """Affiche l'historique des entretiens"""
    
    st.subheader("📋 Historique de vos Entretiens")
    
    try:
        conn = sqlite3.connect("database/db.sqlite3")
        
        # Récupérer l'historique des entretiens
        interviews = pd.read_sql_query("""
            SELECT id, job_position, score, technical_score, behavioral_score, 
                   hiring_decision, interview_date, status
            FROM InterviewResults 
            WHERE user_id = ? 
            ORDER BY interview_date DESC
        """, conn, params=(user_id,))
        
        conn.close()
        
        if not interviews.empty:
            # Statistiques globales
            st.write("### 📊 Vue d'ensemble")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                total_interviews = len(interviews)
                st.metric("Entretiens Total", total_interviews)
            
            with col2:
                avg_score = interviews['score'].mean()
                st.metric("Score Moyen", f"{avg_score:.1f}")
            
            with col3:
                best_score = interviews['score'].max()
                st.metric("Meilleur Score", f"{best_score:.1f}")
            
            with col4:
                success_rate = len(interviews[interviews['score'] >= 70]) / len(interviews) * 100
                st.metric("Taux de Réussite", f"{success_rate:.1f}%")
            
            # Derniers entretiens
            st.write("### 📝 Derniers Entretiens")
            
            for _, interview in interviews.head(5).iterrows():
                display_interview_summary(interview)
        
        else:
            st.info("""
            **📝 Vous n'avez pas encore passé d'entretiens.**
            
            Lancez votre premier entretien pour :
            - 🎯 Évaluer vos compétences
            - 📊 Recevoir un feedback personnalisé
            - 💼 Améliorer votre matching avec les offres
            - 🚀 Booster votre confiance en entretien
            """)
    
    except Exception as e:
        st.error(f"❌ Erreur: {e}")

def display_interview_summary(interview):
    """Affiche un résumé d'entretien"""
    
    score = interview['score']
    score_color = "green" if score >= 80 else "orange" if score >= 65 else "red"
    
    col1, col2, col3 = st.columns([3, 1, 1])
    
    with col1:
        st.write(f"**{interview['job_position']}**")
        st.write(f"📅 {interview['interview_date'][:10]}")
        st.write(f"📊 {interview['status']}")
    
    with col2:
        st.markdown(f"<h3 style='color: {score_color}; text-align: center;'>{score:.1f}</h3>", 
                   unsafe_allow_html=True)
        st.markdown("<p style='text-align: center;'>Score</p>", unsafe_allow_html=True)
    
    with col3:
        st.write(f"**{interview['technical_score']:.1f}** Tech")
        st.write(f"**{interview['behavioral_score']:.1f}** Comp")
        st.write(f"**{interview['hiring_decision'].split(' - ')[0]}**")
    
    # Boutons d'action
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("📋 Voir détails", key=f"details_{interview['id']}"):
            st.session_state.selected_interview = interview['id']
    
    with col2:
        if st.button("🔄 Refaire", key=f"retry_{interview['id']}"):
            st.session_state.interview_config = {
                'user_id': st.session_state.user[0],
                'job_position': interview['job_position'],
                'difficulty': "medium"
            }
            st.rerun()
    
    st.divider()

def show_interview_preparation():
    """Affiche les conseils de préparation aux entretiens"""
    
    st.subheader("🎓 Préparation aux Entretiens")
    
    # Conseils par type d'entretien
    tab1, tab2, tab3 = st.tabs(["💡 Conseils Généraux", "🔧 Technique", "👥 Comportemental"])
    
    with tab1:
        st.write("""
        ### 🎯 Conseils Généraux pour Réussir
        
        **📝 Avant l'entretien:**
        - 🔍 Recherchez l'entreprise et son secteur
        - 📚 Préparez des questions pertinentes
        - 🎽 Habillez-vous professionnellement
        - ⏰ Arrivez à l'heure (ou connectez-vous en avance)
        
        **🗣️ Pendant l'entretien:**
        - 👂 Écoutez attentivement les questions
        - 💭 Prenez quelques secondes pour structurer vos réponses
        - 🎭 Restez authentique et positif
        - ❓ Posez des questions intelligentes
        
        **📊 Après l'entretien:**
        - 📧 Envoyez un email de remerciement
        - 📝 Notez les points à améliorer
        - 🔄 Pratiquez régulièrement
        """)
    
    with tab2:
        st.write("""
        ### 🔧 Préparation aux Questions Techniques
        
        **💻 Programmation:**
        - Pratiquez les algorithmes sur LeetCode/HackerRank
        - Revoyez les concepts fondamentaux (structures de données, complexité)
        - Préparez des exemples de code propre et commenté
        
        **🏗️ Architecture:**
        - Comprenez les patterns de conception
        - Préparez des exemples d'architecture de systèmes
        - Soyez prêt à discuter scaling et performance
        
        **🛠️ Outils et Technologies:**
        - Maîtrisez votre stack technique
        - Restez à jour avec les nouvelles technologies
        - Ayez des projets concrets à présenter
        
        **📋 Exemple de questions techniques:**
        - "Expliquez le principe de responsabilité unique (SOLID)"
        - "Comment optimiseriez-vous une requête SQL lente?"
        - "Décrivez l'architecture d'un système que vous avez conçu"
        """)
    
    with tab3:
        st.write("""
        ### 👥 Préparation aux Questions Comportementales
        
        **🌟 Méthode STAR:**
        - **S**ituation : Décrivez le contexte
        - **T**âche : Expliquez votre mission
        - **A**ction : Détaillez ce que vous avez fait
        - **R**ésultat : Partagez les résultats obtenus
        
        **🎭 Préparation des exemples:**
        - Succès et réalisations
        - Échecs et apprentissages
        - Résolution de problèmes complexes
        - Leadership et travail d'équipe
        - Gestion de conflits
        
        **💬 Exemple de questions comportementales:**
        - "Parlez-moi d'une situation où vous avez dû résoudre un conflit"
        - "Comment gérez-vous les délais serrés?"
        - "Décrivez un projet qui vous a particulièrement challengé"
        - "Comment motivez-vous votre équipe?"
        """)
    
    # Simulation rapide
    st.markdown("---")
    st.subheader("🎯 Simulation Express")
    
    col1, col2 = st.columns(2)
    
    with col1:
        question_type = st.selectbox(
            "Type de question",
            ["Technique", "Comportementale", "Mixte"]
        )
    
    with col2:
        practice_time = st.slider("Temps de pratique (minutes)", 5, 30, 15)
    
    if st.button("🧪 Démarrer la simulation express", use_container_width=True):
        st.info("🚀 Fonctionnalité en cours de développement!")
        st.write("""
        **Prochainement:**
        - ⏱️ Entretiens chronométrés
        - 🎤 Reconnaissance vocale
        - 🤖 Feedback IA en temps réel
        - 📊 Analyse de votre langage corporel
        """)

def get_interview_tips(job_position):
    """Retourne des conseils spécifiques selon le poste"""
    
    tips = {
        "Développeur Fullstack": """
        **Conseils spécifiques Développeur Fullstack:**
        - Maîtrisez à la fois frontend et backend
        - Préparez des exemples de projets complets
        - Soyez prêt à coder en direct
        - Connaissez les bonnes pratiques de sécurité
        """,
        
        "Data Scientist": """
        **Conseils spécifiques Data Scientist:**
        - Préparez des études de cas concrètes
        - Maîtrisez les métriques d'évaluation
        - Soyez prêt à expliquer vos modèles
        - Connaissez les outils de data visualization
        """,
        
        "Marketing Digital": """
        **Conseils spécifiques Marketing Digital:**
        - Préparez des analyses de campagnes
        - Maîtrisez les outils d'analytics
        - Restez à jour avec les trends
        - Ayez des résultats chiffrés à présenter
        """
    }
    
    return tips.get(job_position, "Concentrez-vous sur vos compétences principales et soyez authentique!")