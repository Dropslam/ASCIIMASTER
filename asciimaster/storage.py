"""데이터 저장소 - SQLite + JSON/CSV 내보내기"""

import sqlite3
import json
import csv
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


class DataStorage:
    def __init__(self, config: Dict):
        self.config = config
        self.db_path = config["db_path"]
        self.dump_dir = Path(config["dump_dir"])
        self.dump_dir.mkdir(parents=True, exist_ok=True)

        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self):
        """데이터베이스 초기화"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # 메인 테이블
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT UNIQUE NOT NULL,
                title TEXT,
                content TEXT NOT NULL,
                language_code TEXT,
                language_name TEXT,
                language_confidence REAL,
                category TEXT,
                category_confidence REAL,
                is_copyright_safe BOOLEAN,
                copyright_confidence REAL,
                timestamp DATETIME,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # 메타데이터 테이블
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS metadata (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                document_id INTEGER NOT NULL,
                key TEXT NOT NULL,
                value TEXT,
                FOREIGN KEY (document_id) REFERENCES documents(id),
                UNIQUE(document_id, key)
            )
        """)

        # 통계 테이블
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                stat_date DATE,
                total_documents INTEGER,
                by_language JSON,
                by_category JSON,
                by_copyright_status JSON,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.commit()
        conn.close()

    def save_document(
        self,
        url: str,
        title: str,
        content: str,
        language_info: Dict,
        category_info: Dict,
        copyright_info: Dict,
        metadata: Dict,
    ) -> Optional[int]:
        """문서 저장"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute("""
                INSERT OR REPLACE INTO documents
                (url, title, content, language_code, language_name,
                 language_confidence, category, category_confidence,
                 is_copyright_safe, copyright_confidence, timestamp)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                url,
                title,
                content,
                language_info.get("language_code"),
                language_info.get("language_name"),
                language_info.get("confidence"),
                category_info.get("category"),
                category_info.get("confidence"),
                copyright_info.get("is_safe"),
                copyright_info.get("confidence"),
                datetime.now().isoformat(),
            ))

            document_id = cursor.lastrowid

            # 메타데이터 저장
            for key, value in metadata.items():
                cursor.execute("""
                    INSERT OR REPLACE INTO metadata
                    (document_id, key, value)
                    VALUES (?, ?, ?)
                """, (document_id, key, json.dumps(value)))

            conn.commit()
            conn.close()
            return document_id
        except sqlite3.IntegrityError:
            logger.warning(f"Document already exists: {url}")
            return None
        except Exception as e:
            logger.error(f"Error saving document {url}: {e}")
            return None

    def get_document(self, url: str) -> Optional[Dict]:
        """URL로 문서 조회"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM documents WHERE url = ?", (url,))
        row = cursor.fetchone()
        conn.close()

        return row

    def get_documents(
        self,
        language: Optional[str] = None,
        category: Optional[str] = None,
        copyright_safe: Optional[bool] = None,
        limit: int = 100,
    ) -> List[Dict]:
        """필터링된 문서 조회"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        query = "SELECT * FROM documents WHERE 1=1"
        params = []

        if language:
            query += " AND language_code = ?"
            params.append(language)
        if category:
            query += " AND category = ?"
            params.append(category)
        if copyright_safe is not None:
            query += " AND is_copyright_safe = ?"
            params.append(copyright_safe)

        query += " LIMIT ?"
        params.append(limit)

        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()

        return [dict(row) for row in rows]

    def get_stats(self) -> Dict:
        """통계 조회"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # 총 문서 수
        cursor.execute("SELECT COUNT(*) FROM documents")
        total = cursor.fetchone()[0]

        # 언어별
        cursor.execute("""
            SELECT language_code, language_name, COUNT(*) as count
            FROM documents GROUP BY language_code
        """)
        by_language = {row[0]: {"name": row[1], "count": row[2]}
                      for row in cursor.fetchall()}

        # 카테고리별
        cursor.execute("""
            SELECT category, COUNT(*) as count
            FROM documents GROUP BY category
        """)
        by_category = {row[0]: row[1] for row in cursor.fetchall()}

        # 저작권 상태별
        cursor.execute("""
            SELECT is_copyright_safe, COUNT(*) as count
            FROM documents GROUP BY is_copyright_safe
        """)
        by_copyright = {row[0]: row[1] for row in cursor.fetchall()}

        conn.close()

        return {
            "total_documents": total,
            "by_language": by_language,
            "by_category": by_category,
            "by_copyright_status": by_copyright,
        }

    def export_json(self, filename: str = "export.json",
                   language: Optional[str] = None,
                   category: Optional[str] = None) -> str:
        """JSON으로 내보내기"""
        documents = self.get_documents(
            language=language,
            category=category,
            copyright_safe=True,
            limit=10000,
        )

        output_path = self.dump_dir / filename
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(documents, f, ensure_ascii=False, indent=2)

        logger.info(f"Exported {len(documents)} documents to {output_path}")
        return str(output_path)

    def export_csv(self, filename: str = "export.csv",
                  language: Optional[str] = None,
                  category: Optional[str] = None) -> str:
        """CSV로 내보내기"""
        documents = self.get_documents(
            language=language,
            category=category,
            copyright_safe=True,
            limit=10000,
        )

        if not documents:
            logger.warning("No documents to export")
            return ""

        output_path = self.dump_dir / filename
        with open(output_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=documents[0].keys())
            writer.writeheader()
            writer.writerows(documents)

        logger.info(f"Exported {len(documents)} documents to {output_path}")
        return str(output_path)

    def cleanup_old_documents(self, days: int = 30):
        """오래된 문서 삭제"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            DELETE FROM documents
            WHERE created_at < datetime('now', '-' || ? || ' days')
        """, (days,))

        deleted = cursor.rowcount
        conn.commit()
        conn.close()

        logger.info(f"Deleted {deleted} documents older than {days} days")
        return deleted
