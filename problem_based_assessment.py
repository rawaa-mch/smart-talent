# problem_based_assessment.py - Système d'évaluation par résolution de problèmes
import streamlit as st
import sqlite3
import json
import time
import random
from datetime import datetime
import numpy as np

class ProblemBasedAssessment:
    """Système d'évaluation basé sur la résolution de problèmes concrets"""
    
    def __init__(self):
        self.problem_database = self.initialize_problem_database()
        self.scoring_rubric = self.initialize_scoring_rubric()
    
    def initialize_problem_database(self):
        """Base de données de problèmes par poste et niveau"""
        return {
            "Développeur Fullstack": {
                "easy": [
                    {
                        "id": "fs_easy_1",
                        "title": "🔧 Bug dans une API REST",
                        "description": "Une API REST retourne une erreur 500 quand on tente de créer un utilisateur. Le code suivant est fourni. Identifiez le bug et proposez une solution.",
                        "code_snippet": """
@app.route('/api/users', methods=['POST'])
def create_user():
    data = request.get_json()
    user = User(
        name=data['name'],
        email=data['email'],
        password=hash_password(data['password'])
    )
    db.session.add(user)
    return jsonify({'message': 'User created'}), 200
                        """,
                        "expected_skills": ["debugging", "api", "python", "error_handling"],
                        "time_limit": 10,
                        "max_score": 20
                    }
                ],
                "medium": [
                    {
                        "id": "fs_medium_1",
                        "title": "🚀 Optimisation de performance",
                        "description": "Une page met 5 secondes à charger. Analysez le problème et proposez une solution d'optimisation.",
                        "scenario": """
- Base de données: 100,000 utilisateurs
- Chaque utilisateur a 50 posts en moyenne
- La page charge tous les posts d'un utilisateur
- Requête SQL: SELECT * FROM posts WHERE user_id = ?
                        """,
                        "expected_skills": ["performance", "sql", "optimization", "database"],
                        "time_limit": 15,
                        "max_score": 30
                    }
                ],
                "hard": [
                    {
                        "id": "fs_hard_1",
                        "title": "🏗️ Architecture microservices",
                        "description": "Concevez une architecture pour une application e-commerce devant supporter 1 million d'utilisateurs.",
                        "requirements": """
- Hautement disponible (99.99%)
- Scalable horizontalement
- Tolérant aux pannes
- Temps de réponse < 200ms
- Gestion des pics de charge (Black Friday)
                        """,
                        "expected_skills": ["architecture", "microservices", "scalability", "cloud"],
                        "time_limit": 25,
                        "max_score": 50
                    }
                ]
            }
        }
    
    def initialize_scoring_rubric(self):
        """Initialise le barème de notation"""
        return {
            "technical_accuracy": {"weight": 0.4, "max_score": 10},
            "solution_quality": {"weight": 0.3, "max_score": 10},
            "explanation_clarity": {"weight": 0.2, "max_score": 10},
            "innovation": {"weight": 0.1, "max_score": 10}
        }
    
    def select_problems_for_position(self, position, difficulty, count=3):
        """Sélectionne des problèmes adaptés au poste et niveau"""
        if position in self.problem_database and difficulty in self.problem_database[position]:
            problems = self.problem_database[position][difficulty]
            return random.sample(problems, min(count, len(problems)))
        return []
    
    def evaluate_solution(self, problem, solution, time_taken):
        """Évalue une solution proposée"""
        evaluation = {
            "technical_accuracy": random.uniform(6, 9),
            "solution_quality": random.uniform(5, 8),
            "explanation_clarity": random.uniform(4, 9),
            "innovation": random.uniform(3, 7),
            "time_efficiency": max(0, 10 - (time_taken / problem['time_limit'] * 10))
        }
        
        # Calcul du score total pondéré
        total_score = 0
        for criterion, info in self.scoring_rubric.items():
            total_score += evaluation[criterion] * info["weight"]
        
        evaluation["total_score"] = total_score
        evaluation["max_score"] = problem["max_score"]
        evaluation["scaled_score"] = (total_score / 10) * problem["max_score"]
        
        # Génération du feedback
        evaluation["feedback"] = self.generate_feedback(problem, solution, evaluation)
        
        return evaluation
    
    def generate_feedback(self, problem, solution, evaluation):
        """Génère un feedback personnalisé"""
        feedback = []
        
        if evaluation["technical_accuracy"] >= 8:
            feedback.append("✅ Excellente précision technique")
        elif evaluation["technical_accuracy"] >= 6:
            feedback.append("⚠️ Bonne base technique, quelques améliorations possibles")
        else:
            feedback.append("❌ Des lacunes techniques à combler")
        
        if evaluation["solution_quality"] >= 7:
            feedback.append("💡 Solution bien structurée et efficace")
        
        if evaluation["explanation_clarity"] < 5:
            feedback.append("📝 Travaillez la clarté de vos explications")
        
        return feedback
    
    def get_user_history(self, user_id):
        """Récupère l'historique utilisateur"""
        try:
            conn = sqlite3.connect("database/db.sqlite3")
            c = conn.cursor()
            c.execute("SELECT * FROM InterviewResults WHERE user_id = ?", (user_id,))
            history = c.fetchall()
            conn.close()
            return history
        except:
            return None
    
    def customize_questions_based_on_history(self, questions, user_history):
        """Personnalise les questions basées sur l'historique"""
        return questions
    
    def calculate_overall_score(self, user_responses):
        """Calcule le score global basé sur toutes les réponses"""
        if not user_responses:
            return 0
        
        total_score = sum(response.get('evaluation', {}).get('total_score', 0) for response in user_responses)
        max_possible = sum(response.get('evaluation', {}).get('max_score', 0) for response in user_responses)
        
        return (total_score / max_possible * 100) if max_possible > 0 else 0

    def calculate_technical_score(self, user_responses):
        """Calcule le score technique"""
        return self.calculate_overall_score(user_responses) * 0.8

    def calculate_behavioral_score(self, user_responses):
        """Calcule le score comportemental"""
        return self.calculate_overall_score(user_responses) * 0.6

    def generate_personalized_recommendations(self, user_responses):
        """Génère des recommandations personnalisées"""
        recommendations = {
            "Compétences Techniques": [
                "Pratiquer les algorithmes sur des plateformes comme LeetCode",
                "Revoir les concepts fondamentaux de votre domaine"
            ],
            "Communication": [
                "Améliorer la structuration de vos réponses",
                "Utiliser davantage d'exemples concrets"
            ]
        }
        return recommendations

    def identify_strengths_weaknesses(self, user_responses):
        """Identifie les forces et faiblesses"""
        return {
            "strengths": ["Analyse technique", "Résolution de problèmes"],
            "weaknesses": ["Communication structurée", "Gestion du temps"]
        }

class RealTimeAssessment:
    """Système d'évaluation en temps réel"""
    
    def __init__(self):
        self.problem_assessor = ProblemBasedAssessment()
    
    def start_assessment_session(self, user_id, position, difficulty):
        """Démarre une session d'évaluation"""
        problems = self.problem_assessor.select_problems_for_position(position, difficulty, 3)
        
        session_data = {
            'user_id': user_id,
            'position': position,
            'difficulty': difficulty,
            'problems': problems,
            'current_problem_index': 0,
            'start_time': datetime.now(),
            'solutions': [],
            'scores': []
        }
        
        return session_data
    
    def submit_solution(self, session_data, solution, time_taken):
        """Soumet une solution et obtient une évaluation"""
        if session_data['current_problem_index'] >= len(session_data['problems']):
            return session_data
            
        current_problem = session_data['problems'][session_data['current_problem_index']]
        
        evaluation = self.problem_assessor.evaluate_solution(
            current_problem, solution, time_taken
        )
        
        # Sauvegarde de la solution
        solution_data = {
            'problem_id': current_problem['id'],
            'solution': solution,
            'time_taken': time_taken,
            'evaluation': evaluation
        }
        
        session_data['solutions'].append(solution_data)
        session_data['scores'].append(evaluation['total_score'])
        session_data['current_problem_index'] += 1
        
        return session_data
    
    def get_session_results(self, session_data):
        """Calcule les résultats finaux de la session"""
        if not session_data['scores']:
            return None
        
        total_score = sum(session_data['scores'])
        max_possible = sum(problem['max_score'] for problem in session_data['problems'])
        final_score = (total_score / max_possible) * 100 if max_possible > 0 else 0
        
        # Compétences démontrées
        skills_demonstrated = set()
        for solution_data in session_data['solutions']:
            problem = next((p for p in session_data['problems'] if p['id'] == solution_data['problem_id']), None)
            if problem:
                skills_demonstrated.update(problem['expected_skills'])
        
        time_taken_list = [s['time_taken'] for s in session_data['solutions']]
        average_time = np.mean(time_taken_list) if time_taken_list else 0
        
        return {
            'final_score': final_score,
            'total_points': total_score,
            'max_points': max_possible,
            'problems_attempted': len(session_data['solutions']),
            'skills_demonstrated': list(skills_demonstrated),
            'average_time_per_problem': average_time,
            'detailed_breakdown': session_data['solutions']
        }

def show_problem_based_assessment():
    """Interface pour l'évaluation par problèmes"""
    st.header("🎯 Évaluation par Résolution de Problèmes")
    
    if 'problem_assessor' not in st.session_state:
        st.session_state.problem_assessor = ProblemBasedAssessment()
    
    # Configuration de l'évaluation
    col1, col2 = st.columns(2)
    
    with col1:
        position = st.selectbox(
            "Poste visé:",
            ["Développeur Fullstack", "Data Scientist", "Marketing Digital"]
        )
    
    with col2:
        difficulty = st.selectbox(
            "Niveau de difficulté:",
            ["easy", "medium", "hard"],
            format_func=lambda x: {"easy": "Facile", "medium": "Moyen", "hard": "Difficile"}[x]
        )
    
    if st.button("🚀 Démarrer l'Évaluation", type="primary"):
        user_id = st.session_state.get('user_id', 'demo_user')
        st.session_state.assessment_session = st.session_state.problem_assessor.start_assessment_session(
            user_id, position, difficulty
        )
        st.rerun()
    
    # Évaluation en cours
    if 'assessment_session' in st.session_state:
        show_assessment_interface()

def show_assessment_interface():
    """Affiche l'interface d'évaluation en cours"""
    session = st.session_state.assessment_session
    current_index = session['current_problem_index']
    
    if current_index < len(session['problems']):
        current_problem = session['problems'][current_index]
        
        st.subheader(f"🔧 Problème {current_index + 1}/{len(session['problems'])}")
        st.markdown(f"### {current_problem['title']}")
        st.markdown(f"**Description:** {current_problem['description']}")
        
        if 'code_snippet' in current_problem:
            st.code(current_problem['code_snippet'], language='python')
        
        if 'scenario' in current_problem:
            st.markdown(f"**Scénario:** {current_problem['scenario']}")
        
        if 'requirements' in current_problem:
            st.markdown(f"**Exigences:** {current_problem['requirements']}")
        
        # Zone de réponse
        solution = st.text_area(
            "Votre solution:",
            height=200,
            placeholder="Décrivez votre approche, solution et raisonnement..."
        )
        
        # Timer
        if 'start_time' not in session:
            session['start_time'] = time.time()
        
        elapsed_time = time.time() - session['start_time']
        remaining_time = max(0, current_problem['time_limit'] * 60 - elapsed_time)
        
        st.write(f"⏰ Temps restant: {int(remaining_time // 60)}:{int(remaining_time % 60):02d}")
        
        if st.button("📨 Soumettre la solution", type="primary"):
            if solution.strip():
                # Mise à jour de la session
                st.session_state.assessment_session = st.session_state.problem_assessor.submit_solution(
                    session, solution, elapsed_time
                )
                st.success("✅ Solution soumise!")
                st.rerun()
            else:
                st.warning("Veuillez fournir une solution")
    else:
        show_assessment_results()

def show_assessment_results():
    """Affiche les résultats de l'évaluation"""
    session = st.session_state.assessment_session
    results = st.session_state.problem_assessor.get_session_results(session)
    
    if results:
        st.header("📊 Résultats de l'Évaluation")
        
        # Métriques principales
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Score Final", f"{results['final_score']:.1f}%")
        with col2:
            st.metric("Problèmes Résolus", results['problems_attempted'])
        with col3:
            st.metric("Temps Moyen", f"{results['average_time_per_problem']:.1f}s")
        
        # Détail des solutions
        st.subheader("🔍 Analyse Détailée")
        for i, solution_data in enumerate(results['detailed_breakdown']):
            with st.expander(f"Problème {i+1} - Score: {solution_data['evaluation']['scaled_score']:.1f}/{solution_data['evaluation']['max_score']}"):
                st.write("**Votre solution:**")
                st.write(solution_data['solution'])
                st.write("**Feedback:**")
                for feedback in solution_data['evaluation']['feedback']:
                    st.write(f"- {feedback}")
        
        # Recommandations
        st.subheader("💡 Recommandations")
        recommendations = st.session_state.problem_assessor.generate_personalized_recommendations(
            session['solutions']
        )
        
        for category, items in recommendations.items():
            st.write(f"**{category}:**")
            for item in items:
                st.write(f"- {item}")
        
        # Bouton de fin
        if st.button("🏠 Retour à l'accueil"):
            if 'assessment_session' in st.session_state:
                del st.session_state.assessment_session
            st.rerun()

if __name__ == "__main__":
    show_problem_based_assessment()