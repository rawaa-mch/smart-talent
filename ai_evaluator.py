# ai_evaluator.py - Version simplifiée et fonctionnelle
import streamlit as st
import sqlite3
import pandas as pd
import numpy as np
from datetime import datetime
import re
import random

class SimpleAIEvaluator:
    """Évaluateur IA simplifié pour l'analyse des candidats"""
    
    def __init__(self):
        self.technical_keywords = {
            'python': ['python', 'django', 'flask', 'pandas', 'numpy'],
            'javascript': ['javascript', 'react', 'node', 'vue', 'angular'],
            'java': ['java', 'spring', 'hibernate'],
            'sql': ['sql', 'mysql', 'postgresql', 'database'],
            'aws': ['aws', 'amazon web services', 'lambda', 's3'],
            'machine_learning': ['machine learning', 'ml', 'ai', 'tensorflow', 'pytorch'],
            'devops': ['docker', 'kubernetes', 'ci/cd', 'jenkins']
        }
        
        self.behavioral_competencies = {
            'communication': ['expliquer', 'présenter', 'communiquer', 'écouter'],
            'teamwork': ['équipe', 'collaborer', 'coopérer', 'partager'],
            'problem_solving': ['résoudre', 'solution', 'problème', 'défi'],
            'leadership': ['diriger', 'manager', 'coordonner', 'superviser'],
            'adaptability': ['adapter', 'changement', 'flexible', 'nouveau']
        }
    
    def analyze_technical_skills(self, responses, job_requirements):
        """Analyse des compétences techniques basique"""
        all_text = ' '.join([str(v) for v in responses.values() if isinstance(v, str)]).lower()
        job_req_lower = job_requirements.lower()
        
        detected_skills = []
        skill_score = 0
        
        # Détection des compétences
        for skill, keywords in self.technical_keywords.items():
            matches = sum(1 for keyword in keywords if keyword in all_text)
            if matches > 0:
                confidence = min(1.0, matches / len(keywords))
                detected_skills.append({
                    'skill': skill,
                    'confidence': confidence,
                    'level': self.assess_skill_level(skill, all_text)
                })
                skill_score += confidence * 20
        
        # Matching avec les exigences du poste
        requirement_match = 0
        for skill in self.technical_keywords.keys():
            if skill in job_req_lower:
                if any(s['skill'] == skill for s in detected_skills):
                    requirement_match += 1
        
        total_requirements = len([s for s in self.technical_keywords.keys() if s in job_req_lower])
        match_percentage = (requirement_match / total_requirements * 100) if total_requirements > 0 else 0
        
        technical_score = min(100, skill_score + (match_percentage * 0.3))
        
        return {
            'technical_score': technical_score,
            'detected_skills': detected_skills,
            'requirement_match': match_percentage,
            'skill_gaps': self.identify_skill_gaps(detected_skills, job_requirements)
        }
    
    def assess_skill_level(self, skill, text):
        """Évalue le niveau de compétence basé sur le contexte"""
        text_lower = text.lower()
        
        if any(word in text_lower for word in ['expert', 'avancé', 'senior', 'maîtrise']):
            return 'avancé'
        elif any(word in text_lower for word in ['intermédiaire', 'expérimenté', 'expérience']):
            return 'intermédiaire'
        else:
            return 'débutant'
    
    def identify_skill_gaps(self, detected_skills, job_requirements):
        """Identifie les compétences manquantes"""
        job_req_lower = job_requirements.lower()
        required_skills = [skill for skill, keywords in self.technical_keywords.items() 
                          if any(keyword in job_req_lower for keyword in keywords)]
        
        detected_skill_names = [skill['skill'] for skill in detected_skills]
        gaps = [skill for skill in required_skills if skill not in detected_skill_names]
        
        return gaps[:5]  # Retourne max 5 gaps
    
    def analyze_behavioral_profile(self, responses):
        """Analyse comportementale simplifiée"""
        all_text = ' '.join([str(v) for v in responses.values() if isinstance(v, str)]).lower()
        
        competencies = []
        behavioral_score = 0
        
        for competency, keywords in self.behavioral_competencies.items():
            matches = sum(1 for keyword in keywords if keyword in all_text)
            score = min(100, (matches / len(keywords)) * 100)
            
            competencies.append({
                'competency': competency,
                'score': score,
                'level': 'élevé' if score > 70 else 'moyen' if score > 40 else 'faible'
            })
            
            behavioral_score += score * 0.2  # Chaque compétence contribue 20%
        
        behavioral_score = min(100, behavioral_score)
        
        return {
            'behavioral_score': behavioral_score,
            'competencies': competencies,
            'communication_style': self.assess_communication_style(all_text)
        }
    
    def assess_communication_style(self, text):
        """Évalue le style de communication"""
        sentences = text.split('.')
        avg_length = np.mean([len(sentence.split()) for sentence in sentences if sentence.strip()])
        
        if avg_length > 20:
            return 'détaillé'
        elif avg_length > 10:
            return 'équilibré'
        else:
            return 'concis'
    
    def analyze_cultural_fit(self, responses, company_profile=None):
        """Analyse d'adéquation culturelle simplifiée"""
        all_text = ' '.join([str(v) for v in responses.values() if isinstance(v, str)]).lower()
        
        cultural_values = {
            'innovation': ['innov', 'créatif', 'nouveau', 'transformer'],
            'collaboration': ['équipe', 'collabor', 'ensemble', 'partenaire'],
            'excellence': ['excellence', 'qualité', 'meilleur', 'perfection'],
            'adaptability': ['adapt', 'changement', 'flexible', 'agile']
        }
        
        cultural_score = 0
        detected_values = []
        
        for value, keywords in cultural_values.items():
            matches = sum(1 for keyword in keywords if keyword in all_text)
            if matches > 0:
                detected_values.append(value)
                cultural_score += 25  # Chaque valeur détectée ajoute 25 points
        
        # Score de base + ajustement aléatoire pour la démo
        cultural_score = min(100, cultural_score + random.randint(-10, 20))
        
        return {
            'cultural_fit_score': cultural_score,
            'detected_values': detected_values,
            'work_preference': self.assess_work_preference(all_text)
        }
    
    def assess_work_preference(self, text):
        """Évalue les préférences de travail"""
        if 'remote' in text or 'télétravail' in text:
            return 'remote'
        elif 'bureau' in text or 'présentiel' in text:
            return 'présentiel'
        else:
            return 'flexible'
    
    def generate_recommendation(self, technical_analysis, behavioral_analysis, cultural_analysis):
        """Génère une recommandation basée sur les analyses"""
        technical_score = technical_analysis['technical_score']
        behavioral_score = behavioral_analysis['behavioral_score']
        cultural_score = cultural_analysis['cultural_fit_score']
        
        overall_score = (technical_score * 0.5 + behavioral_score * 0.3 + cultural_score * 0.2)
        
        if overall_score >= 80:
            decision = "✅ FORTE RECOMMANDATION"
            reasoning = "Profil exceptionnel avec une adéquation parfaite"
            urgency = "Immédiate"
        elif overall_score >= 65:
            decision = "✅ RECOMMANDATION POSITIVE"
            reasoning = "Bon candidat avec quelques points à valider"
            urgency = "Sous 7 jours"
        elif overall_score >= 50:
            decision = "⚠️ À CONSIDÉRER"
            reasoning = "Potentiel détecté mais besoin d'accompagnement"
            urgency = "À planifier"
        else:
            decision = "❌ NON RECOMMANDÉ"
            reasoning = "Écarts importants avec les exigences"
            urgency = "Aucune"
        
        return {
            'overall_score': overall_score,
            'decision': decision,
            'reasoning': reasoning,
            'urgency': urgency,
            'technical_score': technical_score,
            'behavioral_score': behavioral_score,
            'cultural_score': cultural_score
        }
    
    def evaluate_candidate(self, responses, job_requirements, company_profile=None):
        """Évaluation complète du candidat"""
        technical_analysis = self.analyze_technical_skills(responses, job_requirements)
        behavioral_analysis = self.analyze_behavioral_profile(responses)
        cultural_analysis = self.analyze_cultural_fit(responses, company_profile)
        
        recommendation = self.generate_recommendation(
            technical_analysis, behavioral_analysis, cultural_analysis
        )
        
        return {
            'recommendation': recommendation,
            'technical_analysis': technical_analysis,
            'behavioral_analysis': behavioral_analysis,
            'cultural_analysis': cultural_analysis,
            'improvement_suggestions': self.generate_improvement_suggestions(
                technical_analysis, behavioral_analysis
            )
        }
    
    def generate_improvement_suggestions(self, technical_analysis, behavioral_analysis):
        """Génère des suggestions d'amélioration"""
        suggestions = []
        
        # Suggestions techniques
        skill_gaps = technical_analysis.get('skill_gaps', [])
        if skill_gaps:
            suggestions.append({
                'category': 'Compétences Techniques',
                'suggestion': f'Développer les compétences en {", ".join(skill_gaps[:2])}',
                'priority': 'Élevée' if len(skill_gaps) > 2 else 'Moyenne'
            })
        
        # Suggestions comportementales
        behavioral_score = behavioral_analysis.get('behavioral_score', 0)
        if behavioral_score < 60:
            suggestions.append({
                'category': 'Compétences Comportementales',
                'suggestion': 'Améliorer les soft skills et la communication',
                'priority': 'Moyenne'
            })
        
        return suggestions

def show_advanced_ai_evaluator():
    """Interface Streamlit pour l'évaluateur IA"""
    
    st.header("🧠 Évaluateur IA - Analyse de Candidature")
    
    # Initialisation de l'évaluateur
    if 'ai_evaluator' not in st.session_state:
        st.session_state.ai_evaluator = SimpleAIEvaluator()
    
    # Configuration
    with st.sidebar:
        st.subheader("⚙️ Configuration")
        st.info("Configurez les paramètres d'analyse")
    
    # Formulaire principal
    with st.form("ai_evaluation_form"):
        st.subheader("📋 Informations Candidat")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Réponses du Candidat**")
            tech_response1 = st.text_area("Compétences techniques", 
                                        placeholder="Décrivez vos compétences techniques...",
                                        height=100)
            tech_response2 = st.text_area("Expérience professionnelle",
                                        placeholder="Parlez de votre expérience...",
                                        height=100)
        
        with col2:
            st.write("**Contexte du Poste**")
            job_requirements = st.text_area("Exigences du poste",
                                          placeholder="Compétences requises, expérience...",
                                          height=150)
            company_culture = st.text_area("Culture d'entreprise (optionnel)",
                                         placeholder="Valeurs, environnement...",
                                         height=80)
        
        submitted = st.form_submit_button("🚀 Lancer l'Analyse IA")
        
        if submitted:
            if not tech_response1.strip() or not job_requirements.strip():
                st.error("❌ Veuillez remplir au moins les compétences techniques et les exigences du poste")
                return
            
            # Préparation des données
            responses = {
                'technical_skills': tech_response1,
                'experience': tech_response2
            }
            
            # Nettoyage des réponses vides
            responses = {k: v for k, v in responses.items() if v.strip()}
            
            # Analyse
            with st.spinner("🤖 Intelligence artificielle en cours d'analyse..."):
                results = st.session_state.ai_evaluator.evaluate_candidate(
                    responses, job_requirements, company_culture
                )
            
            # Affichage des résultats
            display_results(results)

def display_results(results):
    """Affiche les résultats de l'analyse"""
    
    recommendation = results['recommendation']
    
    # En-tête avec score principal
    st.header("📊 Résultats de l'Analyse IA")
    
    # Métriques principales
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Score Global", f"{recommendation['overall_score']:.1f}/100")
    
    with col2:
        st.metric("Technique", f"{recommendation['technical_score']:.1f}/100")
    
    with col3:
        st.metric("Comportemental", f"{recommendation['behavioral_score']:.1f}/100")
    
    with col4:
        st.metric("Culturel", f"{recommendation['cultural_score']:.1f}/100")
    
    # Décision
    st.subheader("🎯 Recommandation")
    
    decision_color = {
        "✅ FORTE RECOMMANDATION": "green",
        "✅ RECOMMANDATION POSITIVE": "blue",
        "⚠️ À CONSIDÉRER": "orange",
        "❌ NON RECOMMANDÉ": "red"
    }.get(recommendation['decision'], "gray")
    
    st.markdown(f"""
    <div style="padding: 20px; border-radius: 10px; background-color: {decision_color}20; border-left: 5px solid {decision_color};">
        <h3 style="color: {decision_color}; margin: 0;">{recommendation['decision']}</h3>
        <p><strong>Raison:</strong> {recommendation['reasoning']}</p>
        <p><strong>Urgence:</strong> {recommendation['urgency']}</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Analyse détaillée
    st.subheader("🔍 Analyse Détaillée")
    
    # Compétences techniques
    tech_analysis = results['technical_analysis']
    with st.expander("🔧 Analyse Technique"):
        st.write(f"**Score technique:** {tech_analysis['technical_score']:.1f}/100")
        st.write(f"**Adéquation avec le poste:** {tech_analysis['requirement_match']:.1f}%")
        
        if tech_analysis['detected_skills']:
            st.write("**Compétences détectées:**")
            for skill in tech_analysis['detected_skills']:
                st.write(f"- {skill['skill'].title()} (Niveau: {skill['level']}, Confiance: {skill['confidence']:.0%})")
        
        if tech_analysis['skill_gaps']:
            st.write("**Compétences à développer:**")
            for gap in tech_analysis['skill_gaps']:
                st.write(f"- {gap.title()}")
    
    # Analyse comportementale
    behavioral_analysis = results['behavioral_analysis']
    with st.expander("👥 Analyse Comportementale"):
        st.write(f"**Score comportemental:** {behavioral_analysis['behavioral_score']:.1f}/100")
        st.write(f"**Style de communication:** {behavioral_analysis['communication_style']}")
        
        if behavioral_analysis['competencies']:
            st.write("**Compétences comportementales:**")
            for comp in behavioral_analysis['competencies']:
                level_color = "green" if comp['level'] == 'élevé' else "orange" if comp['level'] == 'moyen' else "red"
                st.write(f"- {comp['competency'].title()} (Niveau: <span style='color:{level_color}'>{comp['level']}</span>)", unsafe_allow_html=True)
    
    # Analyse culturelle
    cultural_analysis = results['cultural_analysis']
    with st.expander("🏢 Analyse Culturelle"):
        st.write(f"**Adéquation culturelle:** {cultural_analysis['cultural_fit_score']:.1f}/100")
        st.write(f"**Préférence de travail:** {cultural_analysis['work_preference']}")
        
        if cultural_analysis['detected_values']:
            st.write("**Valeurs détectées:**")
            for value in cultural_analysis['detected_values']:
                st.write(f"- {value.title()}")
    
    # Suggestions d'amélioration
    if results['improvement_suggestions']:
        st.subheader("💡 Suggestions d'Amélioration")
        
        for suggestion in results['improvement_suggestions']:
            priority_color = "red" if suggestion['priority'] == 'Élevée' else "orange" if suggestion['priority'] == 'Moyenne' else "blue"
            
            st.markdown(f"""
            <div style="padding: 10px; border-radius: 5px; background-color: {priority_color}10; border-left: 3px solid {priority_color}; margin: 5px 0;">
                <strong>{suggestion['category']}</strong> - Priorité: {suggestion['priority']}<br>
                {suggestion['suggestion']}
            </div>
            """, unsafe_allow_html=True)

# Fonction utilitaire pour l'intégration
def analyze_candidate_responses(responses, job_requirements, company_profile=None):
    """
    Fonction utilitaire pour analyser les réponses d'un candidat
    
    Args:
        responses (dict): Réponses du candidat
        job_requirements (str): Exigences du poste
        company_profile (dict, optional): Profil de l'entreprise
    
    Returns:
        dict: Résultats de l'analyse
    """
    evaluator = SimpleAIEvaluator()
    return evaluator.evaluate_candidate(responses, job_requirements, company_profile)

if __name__ == "__main__":
    show_advanced_ai_evaluator()