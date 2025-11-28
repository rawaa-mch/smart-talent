# skills_assessment.py - Évaluation des compétences
import streamlit as st
import sqlite3

class SkillsAssessment:
    def __init__(self, user_id):
        self.user_id = user_id
    
    def get_connection(self):
        return sqlite3.connect("database/db.sqlite3")
    
    def show_assessment_page(self):
        st.header("🔧 Évaluation des Compétences")
        
        st.info("""
        **Évaluez votre niveau sur différentes compétences:**
        - 🟢 Débutant: Connaissances de base
        - 🟡 Intermédiaire: Mise en pratique régulière  
        - 🔴 Avancé: Expertise et mentorat
        - 🟣 Expert: Référence dans le domaine
        """)
        
        # Compétences techniques
        st.subheader("💻 Compétences Techniques")
        
        technical_skills = [
            "Python", "JavaScript", "Java", "SQL", "HTML/CSS",
            "React", "Node.js", "Git", "Docker", "AWS",
            "Machine Learning", "Data Analysis", "DevOps"
        ]
        
        tech_levels = {}
        for skill in technical_skills:
            tech_levels[skill] = st.select_slider(
                f"{skill}",
                options=["Débutant", "Intermédiaire", "Avancé", "Expert"],
                value="Intermédiaire"
            )
        
        # Compétences comportementales
        st.subheader("👥 Compétences Comportementales")
        
        soft_skills = [
            "Communication", "Leadership", "Résolution de problèmes",
            "Travail d'équipe", "Adaptabilité", "Gestion du temps"
        ]
        
        soft_levels = {}
        for skill in soft_skills:
            soft_levels[skill] = st.select_slider(
                f"{skill}",
                options=["Débutant", "Intermédiaire", "Avancé", "Expert"],
                value="Intermédiaire"
            )
        
        if st.button("📊 Calculer mon score", type="primary"):
            score = self.calculate_score(tech_levels, soft_levels)
            st.success(f"🎯 Votre score global: {score}/100")
            
            # Recommandations
            st.subheader("💡 Recommandations personnalisées")
            self.show_recommendations(tech_levels, soft_levels)
    
    def calculate_score(self, tech_levels, soft_levels):
        """Calcule un score basé sur les niveaux de compétences"""
        level_scores = {"Débutant": 1, "Intermédiaire": 2, "Avancé": 3, "Expert": 4}
        
        total_tech = sum(level_scores[level] for level in tech_levels.values())
        total_soft = sum(level_scores[level] for level in soft_levels.values())
        
        max_tech = len(tech_levels) * 4
        max_soft = len(soft_levels) * 4
        
        tech_score = (total_tech / max_tech) * 60  # 60% du score total
        soft_score = (total_soft / max_soft) * 40  # 40% du score total
        
        return int(tech_score + soft_score)
    
    def show_recommendations(self, tech_levels, soft_levels):
        """Affiche des recommandations basées sur les compétences"""
        
        # Identifier les compétences à améliorer
        weak_tech = [skill for skill, level in tech_levels.items() if level in ["Débutant", "Intermédiaire"]]
        weak_soft = [skill for skill, level in soft_levels.items() if level in ["Débutant", "Intermédiaire"]]
        
        if weak_tech:
            st.write("**🔧 Compétences techniques à développer:**")
            for skill in weak_tech[:3]:
                st.write(f"- {skill}: Suivre des cours avancés et pratiquer sur des projets concrets")
        
        if weak_soft:
            st.write("**👥 Compétences comportementales à renforcer:**")
            for skill in weak_soft[:2]:
                st.write(f"- {skill}: Participer à des ateliers et demander du feedback régulier")