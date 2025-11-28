# simulation.py - Système de simulation d'entretien amélioré
import streamlit as st
import sqlite3
import random
import time
from datetime import datetime
import os

def run_simulation(user_id, job_position, difficulty="medium"):
    """Exécute une simulation d'entretien améliorée"""
    
    st.header(f"🎯 Simulation d'Entretien: {job_position}")
    st.info(f"Difficulté: {difficulty.upper()} | Poste: {job_position}")
    
    # Questions selon le poste et la difficulté
    questions = generate_questions(job_position, difficulty)
    
    if not questions:
        st.error("❌ Aucune question disponible pour ce poste")
        return None
    
    # Initialisation des réponses
    if 'current_question' not in st.session_state:
        st.session_state.current_question = 0
        st.session_state.answers = {}
        st.session_state.interview_started = True
        st.session_state.interview_finished = False
    
    # Affichage de la progression
    progress = st.session_state.current_question / len(questions)
    st.progress(progress)
    st.write(f"Question {st.session_state.current_question + 1} sur {len(questions)}")
    
    # Affichage de la question actuelle
    if not st.session_state.interview_finished:
        current_q = questions[st.session_state.current_question]
        display_question(current_q, st.session_state.current_question)
    
    # Navigation
    col1, col2 = st.columns(2)
    
    with col1:
        if st.session_state.current_question > 0:
            if st.button("⬅️ Question précédente"):
                st.session_state.current_question -= 1
                st.rerun()
    
    with col2:
        if st.session_state.current_question < len(questions) - 1:
            if st.button("Question suivante ➡️"):
                st.session_state.current_question += 1
                st.rerun()
        else:
            if st.button("🏁 Terminer l'entretien", type="primary"):
                return evaluate_interview(user_id, job_position, questions, st.session_state.answers)
    
    return None

def generate_questions(job_position, difficulty):
    """Génère des questions selon le poste et la difficulté"""
    
    # Base de questions par catégorie
    question_templates = {
        "technical": {
            "easy": [
                "Qu'est-ce que le principe DRY en programmation?",
                "Expliquez brièvement le concept d'héritage en POO",
                "Quelle est la différence entre HTTP et HTTPS?",
                "Qu'est-ce qu'une base de données relationnelle?",
                "Décrivez le concept de responsive design"
            ],
            "medium": [
                "Comment gérez-vous les conflits de merge dans Git?",
                "Expliquez le pattern MVC et ses avantages",
                "Qu'est-ce que l'injection de dépendances?",
                "Comment optimiser les performances d'une requête SQL?",
                "Décrivez les principes SOLID"
            ],
            "hard": [
                "Expliquez le pattern CQRS et ses cas d'usage",
                "Comment implémenteriez-vous un système de cache distribué?",
                "Décrivez les différences entre microservices et architecture monolithique",
                "Qu'est-ce que le Event Sourcing et quels sont ses avantages?",
                "Comment gérer la cohérence des données dans un système distribué?"
            ]
        },
        "behavioral": [
            "Décrivez une situation où vous avez dû résoudre un conflit dans votre équipe",
            "Comment gérez-vous les délais serrés?",
            "Parlez-moi d'un projet qui vous a particulièrement challengé",
            "Comment restez-vous à jour avec les nouvelles technologies?",
            "Décrivez une situation où vous avez dû prendre une décision difficile"
        ],
        "job_specific": {
            "Développeur Fullstack": [
                "Comment gérez-vous la sécurité dans une application web?",
                "Décrivez votre expérience avec les frameworks frontend et backend",
                "Comment optimisez-vous les performances d'une application complète?",
                "Quelle est votre approche pour le déploiement continu?"
            ],
            "Data Scientist": [
                "Expliquez la différence entre apprentissage supervisé et non supervisé",
                "Comment évaluez-vous la performance d'un modèle de machine learning?",
                "Décrivez votre processus de nettoyage et préparation des données",
                "Qu'est-ce que le feature engineering?"
            ],
            "Marketing Digital": [
                "Comment mesurez-vous le ROI d'une campagne marketing?",
                "Décrivez votre expérience avec les outils d'analytics",
                "Quelle est votre stratégie pour améliorer le SEO?",
                "Comment gérez-vous une campagne publicitaire sur les réseaux sociaux?"
            ]
        }
    }
    
    # Sélection des questions selon la difficulté
    questions = []
    
    # Questions techniques
    tech_questions = random.sample(
        question_templates["technical"][difficulty], 
        min(3, len(question_templates["technical"][difficulty]))
    )
    questions.extend([{"type": "technical", "question": q} for q in tech_questions])
    
    # Questions comportementales
    behavioral_questions = random.sample(
        question_templates["behavioral"], 
        min(2, len(question_templates["behavioral"]))
    )
    questions.extend([{"type": "behavioral", "question": q} for q in behavioral_questions])
    
    # Questions spécifiques au poste
    if job_position in question_templates["job_specific"]:
        job_questions = random.sample(
            question_templates["job_specific"][job_position],
            min(2, len(question_templates["job_specific"][job_position]))
        )
        questions.extend([{"type": "job_specific", "question": q} for q in job_questions])
    
    # Mélanger les questions
    random.shuffle(questions)
    
    return questions

def display_question(question_data, question_index):
    """Affiche une question et capture la réponse"""
    
    st.subheader(f"Question {question_index + 1}")
    
    # Indicateur de type de question
    type_icons = {
        "technical": "🔧",
        "behavioral": "👥", 
        "job_specific": "🎯"
    }
    
    st.write(f"{type_icons.get(question_data['type'], '❓')} **{question_data['type'].upper()}**")
    st.write(f"**{question_data['question']}**")
    
    # Zone de réponse
    answer_key = f"answer_{question_index}"
    
    if answer_key not in st.session_state.answers:
        st.session_state.answers[answer_key] = ""
    
    answer = st.text_area(
        "Votre réponse:",
        value=st.session_state.answers[answer_key],
        height=150,
        key=f"textarea_{question_index}",
        placeholder="Décrivez votre réponse en détail..."
    )
    
    if answer != st.session_state.answers[answer_key]:
        st.session_state.answers[answer_key] = answer

def evaluate_interview(user_id, job_position, questions, answers):
    """Évalue les réponses et génère un score"""
    
    st.header("📊 Résultats de l'Entretien")
    
    # Simulation de l'évaluation
    with st.spinner("🤖 Intelligence artificielle en train d'analyser vos réponses..."):
        time.sleep(2)
        
        # Calcul des scores
        technical_score = calculate_technical_score(questions, answers)
        behavioral_score = calculate_behavioral_score(questions, answers)
        job_fit_score = calculate_job_fit_score(job_position, questions, answers)
        
        # Score total pondéré
        total_score = (technical_score * 0.4 + behavioral_score * 0.3 + job_fit_score * 0.3)
        
        # Génération du feedback
        feedback, strengths, improvements = generate_feedback(questions, answers, total_score)
        
        # Décision de recrutement
        hiring_decision = generate_hiring_decision(total_score, technical_score, behavioral_score)
        
        # Sauvegarde des résultats
        save_interview_results(
            user_id, job_position, total_score, technical_score, 
            behavioral_score, job_fit_score, hiring_decision, 
            feedback, strengths, improvements
        )
        
        # Affichage des résultats
        display_results(
            total_score, technical_score, behavioral_score, job_fit_score,
            hiring_decision, feedback, strengths, improvements
        )
        
        return {
            'total_score': total_score,
            'technical_score': technical_score,
            'behavioral_score': behavioral_score,
            'job_fit_score': job_fit_score,
            'hiring_decision': hiring_decision,
            'feedback': feedback
        }

def calculate_technical_score(questions, answers):
    """Calcule le score technique basé sur les réponses"""
    technical_questions = [q for q in questions if q['type'] == 'technical']
    
    if not technical_questions:
        return 75  # Score par défaut
    
    base_score = 70
    answer_quality_bonus = 0
    
    for i, question in enumerate(technical_questions):
        answer_key = f"answer_{questions.index(question)}"
        answer = answers.get(answer_key, "")
        
        # Évaluation simple basée sur la longueur et la complexité
        if len(answer) > 100:
            answer_quality_bonus += 10
        elif len(answer) > 50:
            answer_quality_bonus += 5
    
    return min(100, base_score + answer_quality_bonus + random.randint(0, 15))

def calculate_behavioral_score(questions, answers):
    """Calcule le score comportemental"""
    behavioral_questions = [q for q in questions if q['type'] == 'behavioral']
    
    if not behavioral_questions:
        return 75
    
    base_score = 70
    
    for i, question in enumerate(behavioral_questions):
        answer_key = f"answer_{questions.index(question)}"
        answer = answers.get(answer_key, "")
        
        if len(answer) > 80:
            base_score += 8
        elif len(answer) > 40:
            base_score += 4
    
    return min(100, base_score + random.randint(0, 10))

def calculate_job_fit_score(job_position, questions, answers):
    """Calcule le score d'adéquation au poste"""
    base_score = 65
    
    # Bonus selon le poste
    job_bonus = {
        "Développeur Fullstack": 10,
        "Data Scientist": 8,
        "Marketing Digital": 7
    }
    
    bonus = job_bonus.get(job_position, 5)
    
    # Bonus pour les réponses spécifiques
    specific_questions = [q for q in questions if q['type'] == 'job_specific']
    
    for question in specific_questions:
        answer_key = f"answer_{questions.index(question)}"
        answer = answers.get(answer_key, "")
        
        if len(answer) > 60:
            bonus += 5
    
    return min(100, base_score + bonus + random.randint(0, 10))

def generate_feedback(questions, answers, total_score):
    """Génère un feedback personnalisé"""
    
    strengths = []
    improvements = []
    
    if total_score >= 80:
        feedback = "🎉 Excellent entretien! Votre profil correspond parfaitement aux attentes."
        strengths = [
            "Très bonnes connaissances techniques",
            "Excellente communication",
            "Réponses structurées et pertinentes"
        ]
        improvements = [
            "Continuez à vous perfectionner dans votre domaine",
            "Envisagez de prendre des responsabilités d'encadrement"
        ]
    
    elif total_score >= 65:
        feedback = "👍 Bon entretien avec un bon potentiel. Quelques points à améliorer."
        strengths = [
            "Bases techniques solides",
            "Bon esprit d'équipe",
            "Motivation évidente"
        ]
        improvements = [
            "Approfondir les connaissances sur les technologies spécifiques",
            "Améliorer la structuration des réponses",
            "Développer davantage l'aspect leadership"
        ]
    
    else:
        feedback = "📝 Entretien correct, mais des efforts sont nécessaires pour progresser."
        strengths = [
            "Intérêt pour le domaine visible",
            "Quelques connaissances de base présentes"
        ]
        improvements = [
            "Renforcer les compétences techniques fondamentales",
            "Travailler la communication lors des entretiens",
            "Se préparer davantage aux questions comportementales"
        ]
    
    return feedback, strengths, improvements

def generate_hiring_decision(total_score, technical_score, behavioral_score):
    """Génère une décision de recrutement"""
    
    if total_score >= 80 and technical_score >= 75:
        return "EMBAUCHÉ - Profil excellent correspondant parfaitement au poste"
    elif total_score >= 70:
        return "RÉSERVE - Bon profil, nécessite un entretien complémentaire"
    elif total_score >= 60:
        return "FORMATION - Potentiel détecté, programme de formation recommandé"
    else:
        return "NON RETENU - Profil ne correspondant pas aux exigences du poste"

def save_interview_results(user_id, job_position, total_score, technical_score, 
                          behavioral_score, job_fit_score, hiring_decision, 
                          feedback, strengths, improvements):
    """Sauvegarde les résultats de l'entretien dans la base de données"""
    
    try:
        conn = sqlite3.connect("database/db.sqlite3")
        c = conn.cursor()
        
        interview_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        c.execute("""
            INSERT INTO InterviewResults 
            (user_id, job_position, score, technical_score, behavioral_score, 
             job_fit_score, hiring_decision, feedback, strengths, improvement_areas,
             interview_date, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (user_id, job_position, total_score, technical_score, behavioral_score,
              job_fit_score, hiring_decision, feedback, 
              "\n".join(strengths) if strengths else "",
              "\n".join(improvements) if improvements else "",
              interview_date, "Terminé"))
        
        conn.commit()
        conn.close()
        
    except sqlite3.Error as e:
        st.error(f"❌ Erreur lors de la sauvegarde: {e}")

def display_results(total_score, technical_score, behavioral_score, job_fit_score,
                   hiring_decision, feedback, strengths, improvements):
    """Affiche les résultats de manière visuelle"""
    
    # Métriques principales
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("🎯 Score Total", f"{total_score:.1f}/100")
    with col2:
        st.metric("🔧 Score Technique", f"{technical_score:.1f}/100")
    with col3:
        st.metric("👥 Score Comportemental", f"{behavioral_score:.1f}/100")
    with col4:
        st.metric("💼 Adéquation Poste", f"{job_fit_score:.1f}/100")
    
    # Barre de progression visuelle
    st.subheader("📊 Niveau de Performance")
    
    score_color = "green" if total_score >= 80 else "orange" if total_score >= 65 else "red"
    
    st.markdown(f"""
    <div style="background: #f0f0f0; border-radius: 10px; padding: 10px; margin: 10px 0;">
        <div style="background: {score_color}; width: {total_score}%; height: 20px; border-radius: 10px;"></div>
    </div>
    <div style="text-align: center; font-weight: bold; color: {score_color};">
        {total_score:.1f}% - {hiring_decision.split(' - ')[0]}
    </div>
    """, unsafe_allow_html=True)
    
    # Décision de recrutement
    st.subheader("📝 Décision de Recrutement")
    st.write(f"**{hiring_decision}**")
    
    # Feedback détaillé
    st.subheader("💡 Feedback Détaillé")
    st.info(feedback)
    
    # Points forts
    if strengths:
        st.subheader("✅ Vos Points Forts")
        for strength in strengths:
            st.write(f"✓ {strength}")
    
    # Axes d'amélioration
    if improvements:
        st.subheader("📈 Axes d'Amélioration")
        for improvement in improvements:
            st.write(f"↗️ {improvement}")
    
    # Recommandations
    st.subheader("🎯 Prochaines Étapes")
    
    if total_score >= 80:
        st.success("""
        **Félicitations!** Votre profil est excellent. Nous vous recommandons de:
        - Postuler à des postes similaires
        - Envisager des responsabilités d'encadrement
        - Continuer votre développement technique
        """)
    elif total_score >= 65:
        st.warning("""
        **Bon potentiel!** Pour améliorer vos chances:
        - Renforcez vos compétences techniques spécifiques
        - Pratiquez davantage les entretiens comportementaux
        - Envisagez des formations ciblées
        """)
    else:
        st.info("""
        **Continuez vos efforts!** Nous vous recommandons de:
        - Suivre des formations sur les bases techniques
        - Pratiquer régulièrement les entretiens
        - Développer vos projets personnels
        - Refaire un entretien dans 2-3 semaines
        """)
    
    # Bouton pour recommencer
    if st.button("🔄 Refaire un entretien", use_container_width=True):
        st.session_state.current_question = 0
        st.session_state.answers = {}
        st.session_state.interview_finished = False
        st.rerun()