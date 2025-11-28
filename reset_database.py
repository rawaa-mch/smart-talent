# reset_database.py
import sqlite3
import os
import hashlib

def reset_database():
    """Réinitialise complètement la base de données"""
    
    # Supprimer l'ancienne base
    if os.path.exists("database/db.sqlite3"):
        os.remove("database/db.sqlite3")
        print("🗑️ Ancienne base de données supprimée")
    
    # Recréer la structure
    from db_setup import setup_database
    if setup_database():
        print("✅ Nouvelle base de données créée")
        
        # Ajouter des utilisateurs de test
        add_test_users()
    else:
        print("❌ Erreur lors de la création")

def add_test_users():
    """Ajoute des utilisateurs de test"""
    conn = sqlite3.connect("database/db.sqlite3")
    c = conn.cursor()
    
    # Mot de passe hashé pour "password123"
    hashed_password = hashlib.sha256("password123".encode()).hexdigest()
    
    # Utilisateurs de test
    test_users = [
        ("Alice Martin", "alice@email.com", hashed_password, "candidat"),
        ("Bob Wilson", "bob@email.com", hashed_password, "candidat"),
        ("TechCorp", "contact@techcorp.com", hashed_password, "entreprise"),
        ("Admin", "admin@smarttalent.com", hashed_password, "candidat")
    ]
    
    for name, email, password, role in test_users:
        c.execute("""
            INSERT INTO Users (name, email, password, role, created_date, last_login)
            VALUES (?, ?, ?, ?, datetime('now'), datetime('now'))
        """, (name, email, password, role))
    
    conn.commit()
    conn.close()
    print("👤 Utilisateurs de test ajoutés")
    print("📧 Email: alice@email.com | bob@email.com | contact@techcorp.com")
    print("🔒 Mot de passe: password123")

if __name__ == "__main__":
    reset_database()