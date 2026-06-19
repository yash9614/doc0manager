# core/analytics.py
# Tracks user activity and reading progress

from datetime import datetime
from db.database import get_connection

class AnalyticsService:
    
    def record_page_visit(self, document_id, page_number):
        """Record when user views a specific page"""
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO page_visits (document_id, page_number, timestamp)
            VALUES (?, ?, ?)
        """, (document_id, page_number, datetime.now().isoformat()))
        
        conn.commit()
        conn.close()

    def get_unique_pages_viewed(self, document_id):
        """Count how many unique pages user has read"""
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT COUNT(DISTINCT page_number) 
            FROM page_visits 
            WHERE document_id = ?
        """, (document_id,))
        
        result = cursor.fetchone()[0]
        conn.close()
        return result if result else 0

    def record_app_visit(self, event_type):
        """Record general app actions (upload, search, etc.)"""
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO app_visits (event_type, timestamp)
            VALUES (?, ?)
        """, (event_type, datetime.now().isoformat()))
        
        conn.commit()
        conn.close()

    def get_app_visits(self):
        """Get summary of app usage"""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT event_type, COUNT(*) FROM app_visits GROUP BY event_type")
        data = cursor.fetchall()
        conn.close()
        return data

    def reset_analytics(self):
        """Clear all analytics data"""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM page_visits")
        cursor.execute("DELETE FROM app_visits")
        conn.commit()
        conn.close()