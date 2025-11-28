# interview_simulator.py - Version améliorée avec IA
import streamlit as st
import sqlite3
import random
from datetime import datetime
import time
import numpy as np

class AdvancedAISimulator:
    def __init__(self):
        self.interview_profiles = {
            "technique_rigoureux": {
                "name": "Dr. TechExpert",
                "style": "Précis et technique",
                "difficulty": "Élevé",
                "personality": "Analytique et exigeant",
                "questions_depth": "Avancé"
            },
            "comportemental_empathique": {
                "name": "Sarah Relationnel", 
                "style": "Orienté soft skills",
                "difficulty": "Moyen",
                "personality": "Empathique et encourageant",
                "questions_depth": "Comportemental"
            },
            "mixte_equilibre": {
                "name": "Michael Équilibré",
                "style": "Balance technique/comportemental",
                "difficulty": "Variable",
                "personality": "Professionnel et équilibré",
                "questions_depth": "Complet"
            }
        }
        
        self.response_analyzer = RealTimeResponseAnalyzer()

    def start_ai_simulation(self, profile_type, user_id):
        """Démarre une simulation d'entretien avec IA avancée"""
        
        profile = self.interview_profiles[profile_type]
        
        st.session_state.simulation = {
            'profile': profile,
            'current_question': 0,
            'user_responses': [],
            'start_time': datetime.now(),
            'real_time_feedback': [],
            'user_id': user_id
        }
        
        # Génération de questions intelligentes
        questions = self.generate_contextual_questions(profile_type, user_id)
        st.session_state.simulation['questions'] = questions
        
        return questions[0] if questions else "Commencez par vous présenter"

    def generate_contextual_questions(self, profile_type, user_id):
        """Génère des questions contextuelles basées sur le profil utilisateur"""
        
        base_questions = {
            "technique_rigoureux": [
                "Expliquez en détail votre approche pour optimiser une requête SQL complexe",
                "Comment gérez-vous les conflits de dépendances dans un projet?",
                "Décrivez votre expérience avec les architectures microservices", 
                "Quelle est votre méthode pour assurer la qualité du code?"
            ],
            "comportemental_empathique": [
                "Parlez-moi d'une situation où vous avez dû gérer un conflit d'équipe",
                "Comment motivez-vous vos collègues lors d'un projet difficile?",
                "Décrivez comment vous gérez les échéances serrées",
                "Quelle est votre approche pour donner du feedback négatif?"
            ],
            "mixte_equilibre": [
                "Comment équilibrez-vous qualité technique et délais de livraison?",
                "Décrivez un projet où vous avez dû apprendre rapidement de nouvelles technologies",
                "Comment collaborez-vous avec des équipes non-techniques?",
                "Quelle est votre plus grande réussite technique et pourquoi?"
            ]
        }
        
        return base_questions.get(profile_type, ["Parlez-moi de vous et de votre parcours professionnel"])

    def process_user_response(self, response_text, response_audio=None):
        """Traite la réponse utilisateur avec analyse en temps réel"""
        
        if not st.session_state.get('simulation'):
            return None
        
        # Analyse de la réponse texte
        text_analysis = self.analyze_response_text(response_text)
        
        # Feedback en temps réel
        real_time_feedback = self.response_analyzer.generate_feedback(
            response_text, text_analysis, {}
        )
        
        # Sauvegarde de la réponse
        current_q_index = st.session_state.simulation['current_question']
        st.session_state.simulation['user_responses'].append({
            'question_index': current_q_index,
            'text': response_text,
            'text_analysis': text_analysis,
            'timestamp': datetime.now(),
            'feedback': real_time_feedback
        })
        
        st.session_state.simulation['real_time_feedback'].append(real_time_feedback)
        
        # Prochaine question ou fin de simulation
        st.session_state.simulation['current_question'] += 1
        
        next_question = self.get_next_question()
        return next_question

    def analyze_response_text(self, response_text):
        """Analyse avancée du texte de réponse"""
        
        return {
            'length_score': min(len(response_text) / 100, 10),
            'structure_score': self.analyze_structure(response_text),
            'keyword_score': self.analyze_keywords(response_text),
            'complexity_score': self.analyze_complexity(response_text)
        }

    def analyze_structure(self, text):
        """Analyse la structure de la réponse"""
        if not text.strip():
            return 0
            
        sentences = [s.strip() for s in text.split('.') if s.strip()]
        if len(sentences) == 0:
            return 0
            
        # Score basé sur le nombre de phrases et leur longueur moyenne
        avg_sentence_length = sum(len(sentence.split()) for sentence in sentences) / len(sentences)
        structure_score = min(len(sentences) * 1.5 + avg_sentence_length * 0.5, 10)
        
        return round(structure_score, 1)

    def analyze_keywords(self, text):
        """Analyse les mots-clés pertinents"""
        technical_keywords = ['python', 'javascript', 'sql', 'api', 'framework', 'algorithme', 'architecture', 
                             'développement', 'optimisation', 'performance', 'test', 'déploiement', 'cloud']
        matches = sum(1 for keyword in technical_keywords if keyword in text.lower())
        return min(10, matches * 2)

    def analyze_complexity(self, text):
        """Analyse la complexité du vocabulaire"""
        words = text.split()
        if len(words) == 0:
            return 0
        long_words = sum(1 for word in words if len(word) > 6)
        complexity = min(10, (long_words / len(words)) * 20)
        return round(complexity, 1)

    def get_next_question(self):
        """Récupère la prochaine question"""
        simulation = st.session_state.simulation
        if simulation['current_question'] < len(simulation['questions']):
            return simulation['questions'][simulation['current_question']]
        return None

    def get_simulation_results(self):
        """Génère un rapport détaillé de la simulation"""
        
        if not st.session_state.get('simulation'):
            return None
        
        simulation = st.session_state.simulation
        
        # Analyse globale
        overall_score = self.calculate_overall_score(simulation['user_responses'])
        technical_score = self.calculate_technical_score(simulation['user_responses'])
        behavioral_score = self.calculate_behavioral_score(simulation['user_responses'])
        
        # Recommandations personnalisées
        recommendations = self.generate_personalized_recommendations(simulation['user_responses'])
        
        # Points forts et faibles
        strengths_weaknesses = self.identify_strengths_weaknesses(simulation['user_responses'])
        
        return {
            'overall_score': overall_score,
            'technical_score': technical_score,
            'behavioral_score': behavioral_score,
            'recommendations': recommendations,
            'strengths_weaknesses': strengths_weaknesses,
            'detailed_analysis': simulation['user_responses'],
            'duration': (datetime.now() - simulation['start_time']).total_seconds() / 60
        }

    def calculate_overall_score(self, user_responses):
        """Calcule le score global"""
        if not user_responses:
            return 0
        scores = [resp['feedback']['overall_rating'] for resp in user_responses if 'feedback' in resp]
        if not scores:
            return 0
        return np.mean(scores) * 10

    def calculate_technical_score(self, user_responses):
        """Calcule le score technique"""
        if not user_responses:
            return 0
        # Pondere davantage les réponses techniques
        scores = []
        for resp in user_responses:
            if 'text_analysis' in resp:
                tech_score = (resp['text_analysis']['keyword_score'] + resp['text_analysis']['complexity_score']) / 2
                scores.append(tech_score)
        return np.mean(scores) if scores else 0

    def calculate_behavioral_score(self, user_responses):
        """Calcule le score comportemental"""
        if not user_responses:
            return 0
        # Pondere davantage la structure et la longueur pour les réponses comportementales
        scores = []
        for resp in user_responses:
            if 'text_analysis' in resp:
                behavior_score = (resp['text_analysis']['structure_score'] + resp['text_analysis']['length_score']) / 2
                scores.append(behavior_score)
        return np.mean(scores) if scores else 0

    def generate_personalized_recommendations(self, user_responses):
        """Génère des recommandations personnalisées basées sur l'analyse des réponses"""
        recommendations = {
            'Communication': [],
            'Contenu Technique': [],
            'Présentation': []
        }
        
        if not user_responses:
            return recommendations
            
        # Analyser les patterns dans toutes les réponses
        avg_length = np.mean([r['text_analysis']['length_score'] for r in user_responses])
        avg_structure = np.mean([r['text_analysis']['structure_score'] for r in user_responses])
        avg_keywords = np.mean([r['text_analysis']['keyword_score'] for r in user_responses])
        
        if avg_length < 6:
            recommendations['Communication'].append('Développez davantage vos explications avec des exemples concrets')
        elif avg_length > 8:
            recommendations['Communication'].append('Excellent niveau de détail, continuez ainsi!')
            
        if avg_structure < 6:
            recommendations['Présentation'].append('Utilisez la méthode STAR (Situation, Tâche, Action, Résultat) pour structurer vos réponses')
            
        if avg_keywords < 5:
            recommendations['Contenu Technique'].append('Intégrez plus de mots-clés techniques spécifiques à votre domaine')
        elif avg_keywords > 7:
            recommendations['Contenu Technique'].append('Très bon usage du vocabulaire technique, excellent!')
            
        return recommendations

    def identify_strengths_weaknesses(self, user_responses):
        """Identifie les forces et faiblesses basées sur l'analyse"""
        strengths = []
        weaknesses = []
        
        if not user_responses:
            return {'strengths': ['Potentiel à développer'], 'weaknesses': ['Pratique nécessaire']}
            
        # Analyser les scores moyens
        avg_scores = {
            'length': np.mean([r['text_analysis']['length_score'] for r in user_responses]),
            'structure': np.mean([r['text_analysis']['structure_score'] for r in user_responses]),
            'keywords': np.mean([r['text_analysis']['keyword_score'] for r in user_responses]),
            'complexity': np.mean([r['text_analysis']['complexity_score'] for r in user_responses])
        }
        
        # Déterminer les forces
        if avg_scores['keywords'] >= 7:
            strengths.append('Maîtrise du vocabulaire technique')
        if avg_scores['structure'] >= 7:
            strengths.append('Bonne structure des réponses')
        if avg_scores['length'] >= 7:
            strengths.append('Réponses détaillées et complètes')
            
        # Déterminer les faiblesses
        if avg_scores['keywords'] < 5:
            weaknesses.append('Vocabulaire technique à enrichir')
        if avg_scores['structure'] < 5:
            weaknesses.append('Structure des réponses à améliorer')
        if avg_scores['length'] < 5:
            weaknesses.append('Réponses trop concises')
            
        # Valeurs par défaut si nécessaire
        if not strengths:
            strengths.append('Capacité d\'apprentissage et d\'adaptation')
        if not weaknesses:
            weaknesses.append('Poursuite de la pratique recommandée')
            
        return {
            'strengths': strengths,
            'weaknesses': weaknesses
        }

    def save_simulation_results(self, results):
        """Sauvegarde les résultats de la simulation avec gestion d'erreurs"""
        try:
            import os
            os.makedirs("database", exist_ok=True)
            
            conn = sqlite3.connect("database/db.sqlite3")
            c = conn.cursor()
            
            # Créer la table si elle n'existe pas
            c.execute("""
                CREATE TABLE IF NOT EXISTS InterviewResults (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL,
                    job_position TEXT,
                    score REAL,
                    technical_score REAL,
                    behavioral_score REAL,
                    job_fit_score REAL,
                    hiring_decision TEXT,
                    feedback TEXT,
                    interview_date TEXT,
                    status TEXT
                )
            """)
            
            # Vérifier que user_id existe
            user_id = st.session_state.get('user_id')
            if not user_id:
                user_id = f"demo_{int(time.time())}"
            
            c.execute("""
                INSERT INTO InterviewResults 
                (user_id, job_position, score, technical_score, behavioral_score, 
                 job_fit_score, hiring_decision, feedback, interview_date, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                user_id,
                'Simulation IA',
                results.get('overall_score', 0),
                results.get('technical_score', 0),
                results.get('behavioral_score', 0),
                results.get('job_fit_score', 75),
                'SIMULATION TERMINÉE',
                'Simulation d\'entretien avec feedback IA',
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'Terminé'
            ))
            
            conn.commit()
            conn.close()
            return True
            
        except Exception as e:
            st.error(f"Erreur sauvegarde: {e}")
            return False

class RealTimeResponseAnalyzer:
    """Analyseur de réponses en temps réel"""
    
    def generate_feedback(self, response_text, text_analysis, voice_analysis):
        """Génère un feedback en temps réel"""
        
        feedback_points = []
        
        # Feedback sur la longueur
        if text_analysis['length_score'] < 4:
            feedback_points.append("🕒 Réponse trop courte - développez davantage avec des exemples")
        elif text_analysis['length_score'] < 6:
            feedback_points.append("📏 Longueur correcte - vous pourriez ajouter plus de détails")
        elif text_analysis['length_score'] >= 8:
            feedback_points.append("🎯 Réponse très complète - excellent niveau de détail")
        
        # Feedback sur la structure
        if text_analysis['structure_score'] < 5:
            feedback_points.append("📝 Structure à améliorer - utilisez des phrases plus claires et organisées")
        elif text_analysis['structure_score'] >= 7:
            feedback_points.append("🏗️ Bonne structure - réponses bien organisées")
        
        # Feedback sur les mots-clés
        if text_analysis['keyword_score'] < 4:
            feedback_points.append("🔑 Intégrez plus de mots-clés techniques pertinents")
        elif text_analysis['keyword_score'] >= 7:
            feedback_points.append("💡 Excellent usage du vocabulaire technique")
        
        # Feedback sur la complexité
        if text_analysis['complexity_score'] < 4:
            feedback_points.append("📚 Enrichissez votre vocabulaire avec des termes plus précis")
        elif text_analysis['complexity_score'] >= 7:
            feedback_points.append("🧠 Vocabulaire riche et précis - excellent")

        return {
            'immediate_feedback': feedback_points[:3],  # Limiter à 3 feedbacks maximum
            'overall_rating': min(10, sum([
                text_analysis['length_score'] * 0.25,
                text_analysis['structure_score'] * 0.30,
                text_analysis['keyword_score'] * 0.25,
                text_analysis['complexity_score'] * 0.20
            ])),
            'improvement_tips': self.generate_improvement_tips(text_analysis, voice_analysis)
        }

    def generate_improvement_tips(self, text_analysis, voice_analysis):
        """Génère des conseils d'amélioration personnalisés"""
        tips = []
        
        if text_analysis['structure_score'] < 6:
            tips.append("Utilisez la méthode STAR (Situation, Tâche, Action, Résultat) pour structurer vos réponses")
        
        if text_analysis['keyword_score'] < 5:
            tips.append("Incluez des termes techniques spécifiques à votre domaine d'expertise")
        
        if text_analysis['length_score'] < 5:
            tips.append("Développez davantage vos explications avec des exemples concrets et des résultats mesurables")
        
        if text_analysis['complexity_score'] < 5:
            tips.append("Enrichissez votre vocabulaire avec des termes plus précis et techniques")
            
        # Ajouter des conseils généraux si peu de conseils spécifiques
        if len(tips) < 2:
            tips.extend([
                "Pratiquez régulièrement pour améliorer votre aisance à l'oral",
                "Préparez des exemples concrets de vos réalisations passées"
            ])
            
        return tips[:3]  # Limiter à 3 conseils maximum

# Interface Streamlit améliorée
def show_advanced_simulator():
    """Interface du simulateur d'entretien avancé"""
    
    st.header("🎭 Simulateur d'Entretien Intelligent")
    
    # Initialisation du simulateur
    if 'advanced_simulator' not in st.session_state:
        st.session_state.advanced_simulator = AdvancedAISimulator()
    
    # Configuration de la simulation
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("⚙️ Configuration de la Simulation")
        
        # Vérifier que les profils existent
        profile_options = list(st.session_state.advanced_simulator.interview_profiles.keys())
        if not profile_options:
            st.error("Aucun profil d'interview disponible")
            return
            
        profile_type = st.selectbox(
            "Profil du Recruteur:",
            options=profile_options,
            format_func=lambda x: f"{st.session_state.advanced_simulator.interview_profiles[x]['name']} - {st.session_state.advanced_simulator.interview_profiles[x]['style']}"
        )
        
        enable_voice = st.checkbox("🎤 Activer l'analyse vocale (bientôt disponible)", disabled=True)
        real_time_feedback = st.checkbox("📊 Feedback en temps réel", value=True)
        
        # Gestion sécurisée du user_id
        user_id = st.session_state.get('user_id', 'demo_user')
        if not user_id:
            user_id = f"user_{int(time.time())}"
        
        if st.button("🚀 Démarrer la Simulation", type="primary"):
            try:
                first_question = st.session_state.advanced_simulator.start_ai_simulation(
                    profile_type, user_id
                )
                st.session_state.current_question = first_question
                st.success("Simulation démarrée avec succès!")
                time.sleep(1)
                st.rerun()
            except Exception as e:
                st.error(f"Erreur lors du démarrage de la simulation: {e}")
    
    with col2:
        if st.session_state.get('simulation'):
            profile = st.session_state.simulation['profile']
            st.info(f"""
            **Simulation en cours avec:**
            🎯 **{profile['name']}**
            📊 Style: {profile['style']}
            ⚡ Difficulté: {profile['difficulty']}
            🎭 Personnalité: {profile['personality']}
            """)

    # Interface de simulation
    if st.session_state.get('simulation'):
        show_simulation_interface(enable_voice, real_time_feedback)

def show_simulation_interface(enable_voice, real_time_feedback):
    """Affiche l'interface de simulation en cours avec gestion d'erreurs"""
    
    st.markdown("---")
    st.subheader("💬 Simulation en Cours")
    
    # Vérification de l'état de la simulation
    if 'simulation' not in st.session_state:
        st.error("❌ Aucune simulation en cours")
        return
        
    # Vérifier que current_question existe
    if 'current_question' not in st.session_state:
        st.session_state.current_question = 0
        
    current_q = st.session_state.get('current_question', '')
    if not current_q:
        st.warning("⚠️ Aucune question disponible")
        return
        
    st.write(f"**Question:** {current_q}")
    
    # Zone de réponse
    response_text = st.text_area("Votre réponse:", height=150, 
                               placeholder="Tapez votre réponse ici...",
                               key="response_input")
    
    # Boutons d'action
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        if st.button("📨 Envoyer la réponse", type="primary", use_container_width=True):
            if response_text.strip():
                try:
                    next_question = st.session_state.advanced_simulator.process_user_response(
                        response_text, None
                    )
                    
                    if next_question:
                        st.session_state.current_question = next_question
                        st.success("✅ Réponse enregistrée!")
                        # Réinitialiser le champ de réponse
                        st.session_state.response_input = ""
                        time.sleep(1)
                        st.rerun()
                    else:
                        # Fin de la simulation
                        show_simulation_results()
                except Exception as e:
                    st.error(f"Erreur lors du traitement de la réponse: {e}")
            else:
                st.warning("⚠️ Veuillez saisir votre réponse")
    
    with col2:
        if st.button("⏭️ Question suivante", use_container_width=True):
            # Passer à la question suivante sans réponse
            next_question = st.session_state.advanced_simulator.get_next_question()
            if next_question:
                st.session_state.current_question = next_question
                st.session_state.simulation['current_question'] += 1
                st.rerun()
            else:
                show_simulation_results()
    
    with col3:
        if st.button("⏹️ Terminer", use_container_width=True):
            show_simulation_results()
    
    # Feedback en temps réel
    if (real_time_feedback and 
        st.session_state.simulation.get('real_time_feedback') and 
        len(st.session_state.simulation['real_time_feedback']) > 0):
        
        latest_feedback = st.session_state.simulation['real_time_feedback'][-1]
        
        st.subheader("📊 Feedback Immédiat")
        
        col_f1, col_f2 = st.columns([1, 2])
        
        with col_f1:
            st.metric("Note actuelle", f"{latest_feedback['overall_rating']:.1f}/10")
        
        with col_f2:
            if latest_feedback['immediate_feedback']:
                st.write("**Conseils immédiats:**")
                for feedback in latest_feedback['immediate_feedback']:
                    st.write(f"💡 {feedback}")

def show_simulation_results():
    """Affiche les résultats détaillés de la simulation"""
    
    try:
        results = st.session_state.advanced_simulator.get_simulation_results()
        
        if not results:
            st.error("Aucun résultat disponible pour cette simulation")
            return
        
        st.header("📊 Résultats de la Simulation")
        
        # Métriques principales
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Score Global", f"{results['overall_score']:.1f}/100")
        with col2:
            st.metric("Score Technique", f"{results['technical_score']:.1f}/100")
        with col3:
            st.metric("Score Comportemental", f"{results['behavioral_score']:.1f}/100")
        with col4:
            st.metric("Durée", f"{results['duration']:.1f} min")
        
        # Analyse détaillée
        st.subheader("🔍 Analyse Détaillée des Réponses")
        
        if not results['detailed_analysis']:
            st.info("Aucune réponse analysée")
        else:
            for i, response in enumerate(results['detailed_analysis']):
                with st.expander(f"Question {i+1} - Note: {response['feedback']['overall_rating']:.1f}/10", expanded=i==0):
                    st.write(f"**Votre réponse:** {response['text']}")
                    
                    if response['feedback']['immediate_feedback']:
                        st.write("**Feedback:**")
                        for feedback in response['feedback']['immediate_feedback']:
                            st.write(f"- {feedback}")
                    
                    if response['feedback']['improvement_tips']:
                        st.write("**Conseils d'amélioration:**")
                        for tip in response['feedback']['improvement_tips']:
                            st.write(f"- 💡 {tip}")
        
        # Recommandations
        st.subheader("💡 Plan d'Amélioration Personnalisé")
        
        for category, actions in results['recommendations'].items():
            with st.expander(f"**{category}**"):
                for action in actions:
                    st.write(f"- {action}")
        
        # Points forts et faibles
        st.subheader("🎯 Points Forts et Axes d'Amélioration")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**✅ Vos Points Forts:**")
            for strength in results['strengths_weaknesses']['strengths']:
                st.write(f"- 🟢 {strength}")
        
        with col2:
            st.write("**📈 Axes d'Amélioration:**")
            for weakness in results['strengths_weaknesses']['weaknesses']:
                st.write(f"- 🔴 {weakness}")
        
        # Boutons d'action
        st.markdown("---")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("💾 Sauvegarder les résultats", type="primary", use_container_width=True):
                if st.session_state.advanced_simulator.save_simulation_results(results):
                    st.success("✅ Résultats sauvegardés dans votre historique!")
                else:
                    st.error("❌ Erreur lors de la sauvegarde")
        
        with col2:
            if st.button("📊 Voir l'historique", use_container_width=True):
                st.info("Redirection vers l'historique...")
        
        with col3:
            if st.button("🔄 Nouvelle simulation", use_container_width=True):
                # Nettoyer la session
                for key in ['simulation', 'current_question', 'response_input']:
                    if key in st.session_state:
                        del st.session_state[key]
                st.rerun()
                
    except Exception as e:
        st.error(f"Erreur lors de l'affichage des résultats: {e}")

# Point d'entrée principal
if __name__ == "__main__":
    show_advanced_simulator()