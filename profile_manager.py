# Remplacer le fichier profile_manager.py complet :
import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime

class ProfileManager:
    def __init__(self, user_id):
        self.user_id = user_id
    
    def get_connection(self):
        """Crée une nouvelle connexion thread-safe"""
        return sqlite3.connect("database/db.sqlite3")
    
    def get_user_info(self):
        """Récupère les informations utilisateur"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT name, email, phone, location, linkedin, github, 
                       about_me, availability, job_type 
                FROM UserProfiles 
                WHERE user_id = ?
            """, (self.user_id,))
            
            result = cursor.fetchone()
            conn.close()
            
            if result:
                return {
                    'name': result[0],
                    'email': result[1],
                    'phone': result[2],
                    'location': result[3],
                    'linkedin': result[4],
                    'github': result[5],
                    'about_me': result[6],
                    'availability': result[7],
                    'job_type': result[8]
                }
        except Exception as e:
            st.error(f"Erreur get_user_info: {e}")
        
        # Retourner les valeurs par défaut
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT name, email FROM Users WHERE id = ?", (self.user_id,))
            user = cursor.fetchone()
            conn.close()
            
            return {
                'name': user[0] if user else '',
                'email': user[1] if user else '',
                'phone': '',
                'location': '',
                'linkedin': '',
                'github': '',
                'about_me': '',
                'availability': 'À discuter',
                'job_type': 'CDI'
            }
        except Exception as e:
            st.error(f"Erreur get_user_info fallback: {e}")
            return {}
    
    def save_personal_info(self, info):
        """Sauvegarde les informations personnelles"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Vérifier si le profil existe déjà
            cursor.execute("SELECT 1 FROM UserProfiles WHERE user_id = ?", (self.user_id,))
            
            if cursor.fetchone():
                # Mise à jour
                cursor.execute("""
                    UPDATE UserProfiles 
                    SET name=?, email=?, phone=?, location=?, linkedin=?, github=?,
                        about_me=?, availability=?, job_type=?, updated_at=?
                    WHERE user_id=?
                """, (
                    info['name'], info['email'], info['phone'], info['location'],
                    info['linkedin'], info['github'], info['about_me'],
                    info['availability'], info['job_type'], datetime.now().strftime("%Y-%m-%d %H:%M:%S"), self.user_id
                ))
            else:
                # Insertion
                cursor.execute("""
                    INSERT INTO UserProfiles 
                    (user_id, name, email, phone, location, linkedin, github,
                     about_me, availability, job_type, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    self.user_id, info['name'], info['email'], info['phone'],
                    info['location'], info['linkedin'], info['github'],
                    info['about_me'], info['availability'], info['job_type'],
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S"), datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                ))
            
            # Mettre à jour également la table Users
            cursor.execute("""
                UPDATE Users SET name=?, email=? WHERE id=?
            """, (info['name'], info['email'], self.user_id))
            
            conn.commit()
            conn.close()
            st.success("✅ Profil sauvegardé avec succès!")
            
        except Exception as e:
            st.error(f"❌ Erreur lors de la sauvegarde: {e}")
    
    def show_profile_page(self):
        """Affiche la page de gestion du profil"""
        st.header("👤 Gestion du Profil")
        
        # Récupérer les informations actuelles
        user_info = self.get_user_info()
        
        with st.form("profile_form"):
            st.subheader("Informations Personnelles")
            
            col1, col2 = st.columns(2)
            
            with col1:
                name = st.text_input("Nom complet*", value=user_info.get('name', ''))
                email = st.text_input("Email*", value=user_info.get('email', ''))
                phone = st.text_input("Téléphone", value=user_info.get('phone', ''))
                location = st.text_input("Localisation", value=user_info.get('location', ''))
            
            with col2:
                linkedin = st.text_input("LinkedIn", value=user_info.get('linkedin', ''))
                github = st.text_input("GitHub", value=user_info.get('github', ''))
                availability = st.selectbox(
                    "Disponibilité",
                    ["À discuter", "Immédiate", "1 mois", "2 mois", "3 mois+"],
                    index=["À discuter", "Immédiate", "1 mois", "2 mois", "3 mois+"].index(user_info.get('availability', 'À discuter'))
                )
                job_type = st.selectbox(
                    "Type de poste recherché",
                    ["CDI", "CDD", "Freelance", "Stage", "Alternance"],
                    index=["CDI", "CDD", "Freelance", "Stage", "Alternance"].index(user_info.get('job_type', 'CDI'))
                )
            
            about_me = st.text_area(
                "À propos de moi", 
                value=user_info.get('about_me', ''),
                placeholder="Décrivez votre parcours, vos compétences et vos aspirations professionnelles...",
                height=150
            )
            
            submitted = st.form_submit_button("💾 Sauvegarder le profil", use_container_width=True)
            
            if submitted:
                if not name or not email:
                    st.error("❌ Les champs nom et email sont obligatoires")
                else:
                    updated_info = {
                        'name': name,
                        'email': email,
                        'phone': phone,
                        'location': location,
                        'linkedin': linkedin,
                        'github': github,
                        'about_me': about_me,
                        'availability': availability,
                        'job_type': job_type
                    }
                    self.save_personal_info(updated_info)