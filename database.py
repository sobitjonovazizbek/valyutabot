"""
Database module for storing alerts and subscriptions
"""

import sqlite3
import logging
from typing import List, Dict, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class Database:
    """SQLite database handler for alerts and subscriptions"""
    
    def __init__(self, db_path: str = 'bot_database.db'):
        self.db_path = db_path
        self.conn: Optional[sqlite3.Connection] = None
    
    def get_connection(self) -> sqlite3.Connection:
        """Get or create database connection"""
        if self.conn is None:
            self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
            self.conn.row_factory = sqlite3.Row
        return self.conn
    
    def init_db(self):
        """Initialize database tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Create alerts table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                currency_pair TEXT NOT NULL,
                threshold REAL NOT NULL,
                direction TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create subscriptions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS subscriptions (
                user_id INTEGER PRIMARY KEY,
                subscribed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create conversion history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS conversion_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                amount REAL NOT NULL,
                from_currency TEXT NOT NULL,
                to_currency TEXT NOT NULL,
                result REAL NOT NULL,
                rate REAL NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create favorites table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS favorites (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                currency_pair TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(user_id, currency_pair)
            )
        ''')
        
        # Create user statistics table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_stats (
                user_id INTEGER PRIMARY KEY,
                total_conversions INTEGER DEFAULT 0,
                total_alerts INTEGER DEFAULT 0,
                first_use TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        logger.info("Database tables initialized")
    
    def add_alert(self, user_id: int, currency_pair: str, threshold: float, direction: str):
        """Add a new alert"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO alerts (user_id, currency_pair, threshold, direction)
            VALUES (?, ?, ?, ?)
        ''', (user_id, currency_pair, threshold, direction))
        
        conn.commit()
        logger.info(f"Alert added for user {user_id}: {currency_pair} {direction} {threshold}")
    
    def get_user_alerts(self, user_id: int) -> List[Dict]:
        """Get all active alerts for a user"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, currency_pair, threshold, direction
            FROM alerts
            WHERE user_id = ?
            ORDER BY created_at DESC
        ''', (user_id,))
        
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    
    def get_all_alerts(self) -> List[Dict]:
        """Get all active alerts"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, user_id, currency_pair, threshold, direction
            FROM alerts
            ORDER BY created_at DESC
        ''')
        
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    
    def remove_alert(self, alert_id: int):
        """Remove an alert by ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM alerts WHERE id = ?', (alert_id,))
        conn.commit()
        logger.info(f"Alert {alert_id} removed")
    
    def subscribe_user(self, user_id: int):
        """Subscribe a user to daily reports"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO subscriptions (user_id, subscribed_at)
            VALUES (?, CURRENT_TIMESTAMP)
        ''', (user_id,))
        
        conn.commit()
        logger.info(f"User {user_id} subscribed to daily reports")
    
    def unsubscribe_user(self, user_id: int):
        """Unsubscribe a user from daily reports"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM subscriptions WHERE user_id = ?', (user_id,))
        conn.commit()
        logger.info(f"User {user_id} unsubscribed from daily reports")
    
    def get_subscribers(self) -> List[int]:
        """Get list of all subscribed user IDs"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT user_id FROM subscriptions')
        rows = cursor.fetchall()
        return [row['user_id'] for row in rows]
    
    def is_subscribed(self, user_id: int) -> bool:
        """Check if user is subscribed"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT 1 FROM subscriptions WHERE user_id = ?', (user_id,))
        return cursor.fetchone() is not None
    
    def add_conversion_history(self, user_id: int, amount: float, from_currency: str, 
                              to_currency: str, result: float, rate: float):
        """Add conversion to history"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO conversion_history 
            (user_id, amount, from_currency, to_currency, result, rate)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (user_id, amount, from_currency, to_currency, result, rate))
        
        # Update statistics
        cursor.execute('''
            INSERT OR REPLACE INTO user_stats (user_id, total_conversions, last_activity)
            VALUES (?, 
                COALESCE((SELECT total_conversions FROM user_stats WHERE user_id = ?), 0) + 1,
                CURRENT_TIMESTAMP
            )
        ''', (user_id, user_id))
        
        conn.commit()
    
    def get_conversion_history(self, user_id: int, limit: int = 10) -> List[Dict]:
        """Get user's conversion history"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT amount, from_currency, to_currency, result, rate, created_at
            FROM conversion_history
            WHERE user_id = ?
            ORDER BY created_at DESC
            LIMIT ?
        ''', (user_id, limit))
        
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    
    def add_favorite(self, user_id: int, currency_pair: str):
        """Add currency pair to favorites"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO favorites (user_id, currency_pair)
                VALUES (?, ?)
            ''', (user_id, currency_pair))
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
    
    def remove_favorite(self, user_id: int, currency_pair: str):
        """Remove currency pair from favorites"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            DELETE FROM favorites 
            WHERE user_id = ? AND currency_pair = ?
        ''', (user_id, currency_pair))
        conn.commit()
    
    def get_favorites(self, user_id: int) -> List[str]:
        """Get user's favorite currency pairs"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT currency_pair FROM favorites
            WHERE user_id = ?
            ORDER BY created_at DESC
        ''', (user_id,))
        
        rows = cursor.fetchall()
        return [row['currency_pair'] for row in rows]
    
    def is_favorite(self, user_id: int, currency_pair: str) -> bool:
        """Check if currency pair is in favorites"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 1 FROM favorites 
            WHERE user_id = ? AND currency_pair = ?
        ''', (user_id, currency_pair))
        return cursor.fetchone() is not None
    
    def get_user_stats(self, user_id: int) -> Optional[Dict]:
        """Get user statistics"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT total_conversions, total_alerts, first_use, last_activity
            FROM user_stats
            WHERE user_id = ?
        ''', (user_id,))
        
        row = cursor.fetchone()
        if row:
            return dict(row)
        return None
    
    def update_user_activity(self, user_id: int):
        """Update user's last activity time"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO user_stats (user_id, last_activity, first_use)
            VALUES (?, CURRENT_TIMESTAMP, 
                COALESCE((SELECT first_use FROM user_stats WHERE user_id = ?), CURRENT_TIMESTAMP)
            )
        ''', (user_id, user_id))
        conn.commit()
    
    def increment_alert_count(self, user_id: int):
        """Increment alert count in statistics"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO user_stats (user_id, total_alerts)
            VALUES (?, 
                COALESCE((SELECT total_alerts FROM user_stats WHERE user_id = ?), 0) + 1
            )
        ''', (user_id, user_id))
        conn.commit()

