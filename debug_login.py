# debug_login.py
import streamlit as st
import sqlite3
import hashlib

def debug_login_system():
    st.header("🐛 Debug du Système de Login")
    
    # 1. Vérifier la base de données
    st.subheader("1. Vérification de la base de données")
    try:
        conn = sqlite3.connect("database/db.sqlite3")
        c = conn.cursor()
        
        # Vérifier les tables
        c.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [table[0] for table in c.fetchall()]
        
        st.write("📋 Tables trouvées:", tables)
        
        # Vérifier la table Users
        if 'Users' in tables:
            c.execute("SELECT * FROM Users LIMIT 5")
            users = c.fetchall()
            st.write("👥 Utilisateurs dans la base:", users)
        else:
            st.error("❌ Table Users manquante!")
        
        conn.close()
        st.success("✅ Connexion BD réussie")
        
    except Exception as e:
        st.error(f"❌ Erreur BD: {e}")
    
    # 2. Test de hash
    st.subheader("2. Test du hash de mot de passe")
    test_password = "password123"
    hashed = hashlib.sha256(test_password.encode()).hexdigest()
    st.write(f"Mot de passe test: {test_password}")
    st.write(f"Hash généré: {hashed}")
    
    # 3. Test de connexion manuel
    st.subheader("3. Test de connexion manuel")
    
    with st.form("manual_login_test"):
        email = st.text_input("Email")
        password = st.text_input("Mot de passe", type="password")
        
        if st.form_submit_button("Tester la connexion"):
            if email and password:
                test_manual_login(email, password)
            else:
                st.error("Veuillez remplir tous les champs")

def test_manual_login(email, password):
    """Test manuel du login"""
    try:
        conn = sqlite3.connect("database/db.sqlite3")
        c = conn.cursor()
        
        hashed_password = hashlib.sha256(password.encode()).hexdigest()
        
        st.write(f"🔍 Recherche: email={email}, hash={hashed_password[:10]}...")
        
        c.execute("SELECT * FROM Users WHERE email = ? AND password = ?", 
                 (email, hashed_password))
        user = c.fetchone()
        
        if user:
            st.success(f"✅ Connexion réussie! Utilisateur: {user[1]}")
            st.write("Données utilisateur:", user)
        else:
            st.error("❌ Aucun utilisateur trouvé avec ces identifiants")
            
            # Vérifier si l'email existe
            c.execute("SELECT * FROM Users WHERE email = ?", (email,))
            if c.fetchone():
                st.warning("⚠️ Email existe mais mauvais mot de passe")
            else:
                st.warning("⚠️ Email n'existe pas")
        
        conn.close()
        
    except Exception as e:
        st.error(f"❌ Erreur: {e}")

if __name__ == "__main__":
    debug_login_system()