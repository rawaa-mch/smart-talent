# database_utils.py - Utilitaires de base de données thread-safe
import sqlite3
import streamlit as st

def get_db_connection():
    """Crée une connexion SQLite thread-safe"""
    return sqlite3.connect("database/db.sqlite3", check_same_thread=False)

def execute_query(query, params=(), fetch=False):
    """Exécute une requête SQL de manière thread-safe"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(query, params)
        
        if fetch:
            result = cursor.fetchall()
            conn.close()
            return result
        else:
            conn.commit()
            conn.close()
            return True
            
    except Exception as e:
        st.error(f"❌ Erreur base de données: {e}")
        return None

def get_user_data(user_id, table, columns="*", where=""):
    """Récupère des données utilisateur de manière thread-safe"""
    try:
        conn = get_db_connection()
        
        query = f"SELECT {columns} FROM {table} WHERE user_id = ?"
        if where:
            query += f" AND {where}"
            
        df = pd.read_sql_query(query, conn, params=(user_id,))
        conn.close()
        return df
        
    except Exception as e:
        st.error(f"❌ Erreur lecture données: {e}")
        return pd.DataFrame()