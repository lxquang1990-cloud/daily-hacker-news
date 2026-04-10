#!/usr/bin/env python3
"""
Database module để track bài viết đã đăng
"""
import sqlite3
import os
from datetime import datetime
from config import DATABASE_PATH


class PostDatabase:
    def __init__(self, db_path=DATABASE_PATH):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self._init_db()
    
    def _init_db(self):
        """Khởi tạo database với schema cần thiết"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS posted_articles (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    link TEXT UNIQUE NOT NULL,
                    title_en TEXT,
                    title_vn TEXT,
                    posted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    post_id TEXT,
                    success BOOLEAN DEFAULT FALSE
                )
            """)
            conn.commit()
    
    def is_posted(self, link: str) -> bool:
        """Kiểm tra bài đã được đăng chưa"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT 1 FROM posted_articles WHERE link = ?", (link,))
            return cursor.fetchone() is not None
    
    def mark_posted(self, link: str, title_en: str, title_vn: str, post_id: str = None, success: bool = True):
        """Đánh dấu bài đã được đăng"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO posted_articles (link, title_en, title_vn, post_id, success, posted_at)
                VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            """, (link, title_en, title_vn, post_id, success))
            conn.commit()
    
    def get_recent_posts(self, days: int = 7) -> list:
        """Lấy danh sách bài đã đăng trong N ngày gần đây"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT link, title_vn, posted_at, success 
                FROM posted_articles 
                WHERE posted_at >= datetime('now', '-{} days')
                ORDER BY posted_at DESC
            """.format(days))
            return cursor.fetchall()
    
    def get_stats(self) -> dict:
        """Lấy thống kê tổng quan"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT 
                    COUNT(*) as total,
                    SUM(CASE WHEN success = TRUE THEN 1 ELSE 0 END) as success,
                    SUM(CASE WHEN success = FALSE THEN 1 ELSE 0 END) as failed
                FROM posted_articles
            """)
            row = cursor.fetchone()
            return {
                "total": row[0],
                "success": row[1] or 0,
                "failed": row[2] or 0
            }