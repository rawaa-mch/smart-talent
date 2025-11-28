# situational_assessment.py - Évaluation situationnelle
import streamlit as st
import random

def show_situational_evaluation():
    st.header("🎭 Évaluation Situationnelle")
    
    st.info("""
    **Évaluez vos réactions face à des situations professionnelles courantes.**
    Choisissez la réponse qui correspond le mieux à votre approche.
    """)
    
    situations = [
        {
            "question": "Un collègue critique votre travail devant toute l'équipe. Vous:",
            "options": [
                "Le confrontez immédiatement pour défendre votre travail",
                "L'ignorez et continuez votre travail sans réagir", 
                "Demandez une discussion privée pour comprendre ses préoccupations",
                "Présentez des données et faits pour soutenir votre travail"
            ],
            "best_answer": 2
        },
        {
            "question": "Vous avez un délai serré et votre manager ajoute une nouvelle tâche urgente. Vous:",
            "options": [
                "Acceptez la tâche et travaillez plus tard pour tout terminer",
                "Refusez catégoriquement la nouvelle tâche",
                "Priorisez les tâches et discutez des délais réalistes avec votre manager",
                "Déléguez certaines tâches moins importantes à des collègues"
            ],
            "best_answer": 2
        },
        {
            "question": "Vous découvrez une erreur critique dans un projet important. Vous:",
            "options": [
                "Corrigez l'erreur discrètement sans en informer personne",
                "Informez immédiatement votre manager et proposez un plan de correction",
                "Attendez la prochaine réunion d'équipe pour en parler",
                "Cherchez un collègue à blâmer pour l'erreur"
            ],
            "best_answer": 1
        },
        {
            "question": "Un client est mécontent du produit livré. Vous:",
            "options": [
                "Expliquez que le client n'a pas bien compris les spécifications",
                "Écoutez ses préoccupations et proposez des solutions concrètes",
                "Transférez immédiatement l'appel à votre manager",
                "Promettez des corrections sans engagement concret"
            ],
            "best_answer": 1
        }
    ]
    
    user_answers = []
    
    for i, situation in enumerate(situations):
        st.subheader(f"Situation {i+1}")
        st.write(situation["question"])
        
        answer = st.radio(
            f"Choisissez votre réponse:",
            situation["options"],
            key=f"situation_{i}"
        )
        
        user_answers.append({
            "question": situation["question"],
            "user_answer": answer,
            "best_answer": situation["options"][situation["best_answer"]]
        })
    
    if st.button("📋 Évaluer mes réponses", type="primary"):
        show_situational_results(user_answers)

def show_situational_results(user_answers):
    st.header("📊 Résultats de l'Évaluation Situationnelle")
    
    score = 0
    total = len(user_answers)
    
    for i, answer in enumerate(user_answers):
        st.subheader(f"Situation {i+1}")
        st.write(f"**Question:** {answer['question']}")
        st.write(f"**Votre réponse:** {answer['user_answer']}")
        st.write(f"**Réponse recommandée:** {answer['best_answer']}")
        
        if answer['user_answer'] == answer['best_answer']:
            st.success("✅ Excellente approche!")
            score += 1
        else:
            st.warning("💡 Il existe une meilleure approche pour cette situation")
        
        st.divider()
    
    final_score = (score / total) * 100
    st.metric("Score Final", f"{final_score:.1f}%")
    
    # Recommandations
    if final_score >= 80:
        st.success("🎉 Excellentes compétences interpersonnelles et professionnelles!")
        st.info("""
        **Points forts:**
        - Excellente gestion des situations conflictuelles
        - Bonne communication professionnelle
        - Approche constructive face aux défis
        """)
    elif final_score >= 60:
        st.info("📈 Bonnes bases, quelques améliorations possibles dans la communication")
        st.info("""
        **Conseils d'amélioration:**
        - Développez davantage votre écoute active
        - Pratiquez la communication non-violente
        - Anticipez les situations difficiles
        """)
    else:
        st.warning("💪 Des opportunités d'amélioration dans la gestion des situations professionnelles")
        st.info("""
        **Priorités d'amélioration:**
        - Travaillez sur la gestion des conflits
        - Développez votre assertivité
        - Améliorez votre communication sous pression
        """)
    
    # Bouton pour recommencer
    if st.button("🔄 Refaire l'évaluation", use_container_width=True):
        st.rerun()

if __name__ == "__main__":
    show_situational_evaluation()