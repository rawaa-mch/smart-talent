import streamlit as st
import sqlite3
import pandas as pd

def show_dashboard():
    st.header("🏢 Dashboard Entreprise")
    
    try:
        conn = sqlite3.connect("database/db.sqlite3")
        
        # Statistiques des candidats
        st.subheader("📈 Statistiques des Candidats")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            # Nombre total de candidats
            total_candidates = pd.read_sql_query(
                "SELECT COUNT(DISTINCT user_id) as total FROM InterviewResults", 
                conn
            )
            st.metric("👥 Candidats Total", total_candidates.iloc[0]['total'])
        
        with col2:
            # Score moyen
            avg_score = pd.read_sql_query(
                "SELECT AVG(score) as avg_score FROM InterviewResults", 
                conn
            )
            st.metric("📊 Score Moyen", f"{avg_score.iloc[0]['avg_score'] or 0:.1f}")
        
        with col3:
            # Entretiens ce mois
            monthly_interviews = pd.read_sql_query("""
                SELECT COUNT(*) as count FROM InterviewResults 
                WHERE interview_date >= date('now', '-30 days')
            """, conn)
            st.metric("📅 Entretiens (30j)", monthly_interviews.iloc[0]['count'])
        
        with col4:
            # Taux d'embauche
            hiring_rate = pd.read_sql_query("""
                SELECT COUNT(*) as hired FROM InterviewResults 
                WHERE hiring_decision LIKE '%EMBAUCHÉ%'
            """, conn)
            total = total_candidates.iloc[0]['total']
            rate = (hiring_rate.iloc[0]['hired'] / total * 100) if total > 0 else 0
            st.metric("✅ Taux Embauche", f"{rate:.1f}%")
        
        # Derniers candidats
        st.subheader("🎯 Derniers Candidats")
        candidates = pd.read_sql_query("""
            SELECT u.name, ir.job_position, ir.score, ir.interview_date, ir.hiring_decision
            FROM InterviewResults ir
            JOIN Users u ON ir.user_id = u.id
            ORDER BY ir.interview_date DESC
            LIMIT 10
        """, conn)
        
        if not candidates.empty:
            for _, candidate in candidates.iterrows():
                col1, col2, col3 = st.columns([3, 1, 1])
                
                with col1:
                    st.write(f"**{candidate['name']}**")
                    st.write(f"💼 {candidate['job_position']}")
                    st.write(f"📅 {candidate['interview_date'][:10]}")
                
                with col2:
                    score_color = "green" if candidate['score'] > 80 else "orange" if candidate['score'] > 60 else "red"
                    st.markdown(f"<h3 style='color: {score_color};'>{candidate['score']:.1f}</h3>", unsafe_allow_html=True)
                
                with col3:
                    decision = candidate['hiring_decision']
                    if "EMBAUCHÉ" in str(decision):
                        st.success("✅")
                    elif "RÉSERVE" in str(decision):
                        st.warning("📊")
                    else:
                        st.error("❌")
                
                st.divider()
        else:
            st.info("📝 Aucun candidat n'a passé d'entretien pour le moment.")
        
        conn.close()
        
    except Exception as e:
        st.error(f"❌ Erreur lors du chargement des données: {e}")
        st.info("💡 Assurez-vous que la base de données est correctement initialisée.")