# job_matching.py - Système de recommandation d'emplois amélioré
import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime

def show_job_recommendations(user_id):
    """Affiche les recommandations d'emploi personnalisées"""
    
    st.header("💼 Offres d'Emploi Recommandées")
    
    try:
        # Récupérer les offres d'emploi
        conn = sqlite3.connect("database/db.sqlite3")
        
        # Récupérer toutes les offres actives
        jobs = pd.read_sql_query("""
            SELECT jo.*, u.name as company_name 
            FROM JobOffers jo
            JOIN Users u ON jo.company_id = u.id
            WHERE jo.is_active = 1
            ORDER BY jo.created_date DESC
        """, conn)
        
        conn.close()
        
        if jobs.empty:
            st.info("""
            **📭 Aucune offre d'emploi disponible pour le moment.**
            
            Revenez plus tard pour découvrir de nouvelles opportunités!
            """)
            return
        
        # Filtrer et scorer les offres
        recommended_jobs = score_jobs_for_user(jobs, user_id)
        
        # Afficher les recommandations
        display_job_recommendations(recommended_jobs, user_id)
        
    except Exception as e:
        st.error(f"❌ Erreur lors du chargement des offres: {e}")

def score_jobs_for_user(jobs, user_id):
    """Calcule un score de matching pour chaque offre d'emploi"""
    
    scored_jobs = []
    
    for _, job in jobs.iterrows():
        match_score = calculate_match_score(job, user_id)
        
        job_dict = job.to_dict()
        job_dict['match_score'] = match_score
        job_dict['match_reason'] = generate_match_reason(job, match_score)
        
        scored_jobs.append(job_dict)
    
    # Trier par score de matching
    scored_jobs.sort(key=lambda x: x['match_score'], reverse=True)
    
    return scored_jobs

def calculate_match_score(job, user_id):
    """Calcule un score de matching basé sur différents critères"""
    
    score = 50  # Score de base
    
    try:
        # Récupérer les compétences de l'utilisateur
        conn = sqlite3.connect("database/db.sqlite3")
        
        user_skills = pd.read_sql_query("""
            SELECT s.name, us.proficiency_level
            FROM UserSkills us
            JOIN Skills s ON us.skill_id = s.id
            WHERE us.user_id = ?
        """, conn, params=(user_id,))
        
        conn.close()
        
        # Vérifier les compétences correspondantes
        if not user_skills.empty:
            job_requirements = str(job.get('requirements', '')).lower()
            user_skill_names = [skill.lower() for skill in user_skills['name'].tolist()]
            
            # Compétences correspondantes
            matching_skills = []
            for skill in user_skill_names:
                if skill in job_requirements:
                    matching_skills.append(skill)
            
            # Bonus pour les compétences correspondantes
            score += len(matching_skills) * 10
        
        # Bonus pour les offres récentes
        created_date = job.get('created_date')
        if created_date:
            try:
                job_date = datetime.strptime(created_date[:10], "%Y-%m-%d")
                days_old = (datetime.now() - job_date).days
                if days_old < 7:
                    score += 15  # Offre très récente
                elif days_old < 30:
                    score += 5   # Offre récente
            except:
                pass
        
        # Normaliser le score entre 0 et 100
        score = max(0, min(100, score))
        
    except Exception as e:
        st.error(f"Erreur calcul score: {e}")
    
    return score

def generate_match_reason(job, match_score):
    """Génère une explication pour le score de matching"""
    
    if match_score >= 80:
        return "🎯 Correspondance exceptionnelle avec votre profil!"
    elif match_score >= 60:
        return "✅ Bonne adéquation avec vos compétences"
    elif match_score >= 40:
        return "🤝 Certaines compétences correspondent"
    else:
        return "📝 Intéressant pour développer de nouvelles compétences"

def display_job_recommendations(jobs, user_id):
    """Affiche les offres d'emploi recommandées"""
    
    for job in jobs[:10]:  # Limiter aux 10 premières
        match_score = job['match_score']
        match_color = "green" if match_score >= 80 else "orange" if match_score >= 60 else "blue"
        
        with st.container():
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.subheader(f"{job['title']}")
                st.write(f"🏢 **{job.get('company_name', 'Entreprise')}**")
                st.write(f"📍 {job.get('location', 'Non spécifié')}")
                st.write(f"💰 {job.get('salary_range', 'Salaire non spécifié')}")
                st.write(f"📅 Publié le: {job.get('created_date', '')[:10]}")
                
                # Aperçu des exigences
                requirements = job.get('requirements', '')[:200] + "..." if len(job.get('requirements', '')) > 200 else job.get('requirements', '')
                with st.expander("📋 Voir les détails de l'offre"):
                    st.write(f"**Description:** {job.get('description', '')}")
                    st.write(f"**Exigences:** {requirements}")
                    st.write(f"**Type:** {job.get('employment_type', '')} | **Niveau:** {job.get('experience_level', '')}")
            
            with col2:
                st.markdown(f"<h3 style='color: {match_color}; text-align: center;'>{match_score}%</h3>", 
                          unsafe_allow_html=True)
                st.markdown(f"<p style='text-align: center; font-size: 0.8rem;'>{job['match_reason']}</p>", 
                          unsafe_allow_html=True)
                
                # Boutons d'action
                if st.button("📝 Postuler", key=f"apply_{job['id']}", use_container_width=True):
                    handle_job_application(user_id, job['id'])
                
                if st.button("💾 Sauvegarder", key=f"save_{job['id']}", use_container_width=True):
                    st.success("✅ Offre sauvegardée dans vos favoris!")
            
            st.divider()

def handle_job_application(user_id, job_id):
    """Gère la candidature à une offre d'emploi"""
    
    try:
        conn = sqlite3.connect("database/db.sqlite3")
        c = conn.cursor()
        
        # Vérifier si déjà candidaté
        c.execute("SELECT id FROM JobApplications WHERE user_id = ? AND job_id = ?", 
                 (user_id, job_id))
        
        if c.fetchone():
            st.warning("⚠️ Vous avez déjà postulé à cette offre")
        else:
            # Enregistrer la candidature
            applied_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            c.execute("""
                INSERT INTO JobApplications (user_id, job_id, applied_date, status)
                VALUES (?, ?, ?, 'En attente')
            """, (user_id, job_id, applied_date))
            
            conn.commit()
            st.success("🎉 Candidature envoyée avec succès!")
        
        conn.close()
        
    except Exception as e:
        st.error(f"❌ Erreur lors de la candidature: {e}")