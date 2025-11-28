# debug_auth.py
import sqlite3
import streamlit as st

def debug_database():
    """Fonction de debug pour vérifier l'état de la base"""
    st.header("🔧 Debug Base de Données")
    
    try:
        conn = sqlite3.connect("database/db.sqlite3")
        c = conn.cursor()
        
        # Vérifier les tables
        c.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = c.fetchall()
        
        st.subheader("📋 Tables existantes:")
        for table in tables:
            st.write(f"- {table[0]}")
            
            # Compter les enregistrements
            try:
                c.execute(f"SELECT COUNT(*) FROM {table[0]}")
                count = c.fetchone()[0]
                st.write(f"  📊 {count} enregistrement(s)")
                
                # Afficher les données pour Users
                if table[0] == 'Users':
                    c.execute("SELECT id, name, email, role FROM Users")
                    users = c.fetchall()
                    st.write("  👥 Utilisateurs:")
                    for user in users:
                        st.write(f"    - ID: {user[0]}, Nom: {user[1]}, Email: {user[2]}, Rôle: {user[3]}")
                        
            except Exception as e:
                st.write(f"  ❌ Erreur: {e}")
        
        conn.close()
        st.success("✅ Connexion à la base de données réussie!")
        
    except Exception as e:
        st.error(f"❌ Erreur de connexion: {e}")

def test_login():
    """Tester la fonction de login"""
    st.subheader("🧪 Test de Login")
    
    test_cases = [
        {"email": "rawaamch@gmail.com", "password": "admin123", "should_work": True},
        {"email": "jean.dupont@email.com", "password": "pass123", "should_work": True},
        {"email": "test@test.com", "password": "wrong", "should_work": False}
    ]
    
    for test in test_cases:
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            st.write(f"**Email:** {test['email']}")
        with col2:
            st.write(f"**Password:** {test['password']}")
        with col3:
            if st.button("Tester", key=f"test_{test['email']}"):
                from auth import login_user
                user = login_user(test['email'], test['password'])
                if user and test['should_work']:
                    st.success("✅ Test réussi!")
                elif not user and not test['should_work']:
                    st.success("✅ Test réussi (échec attendu)")
                else:
                    st.error("❌ Test échoué!")

if __name__ == "__main__":
    debug_database()
    test_login()