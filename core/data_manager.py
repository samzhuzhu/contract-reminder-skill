"""
数据存储模块 - 使用SQLite存储合同数据和配置
"""
import sqlite3
import json
import os
from datetime import datetime
from typing import List, Dict, Optional


class DataManager:
    def __init__(self, db_path: str = None):
        """初始化数据库连接"""
        if db_path is None:
            db_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config')
            os.makedirs(db_dir, exist_ok=True)
            db_path = os.path.join(db_dir, 'database.db')
        
        self.db_path = db_path
        self._init_db()
    
    def _init_db(self):
        """初始化数据库表结构"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # 合同表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS contracts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    contract_name TEXT NOT NULL,
                    party_name TEXT NOT NULL,
                    sign_date TEXT,
                    expire_date TEXT NOT NULL,
                    contact_person TEXT,
                    department_contact TEXT,
                    contract_department TEXT,
                    contract_manager TEXT,
                    manager_email TEXT,
                    manager_wechat TEXT,
                    status TEXT DEFAULT 'active',
                    reminder_sent INTEGER DEFAULT 0,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 发送记录表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS send_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    contract_id INTEGER,
                    reminder_type TEXT,
                    recipient TEXT,
                    send_time TEXT DEFAULT CURRENT_TIMESTAMP,
                    status TEXT,
                    message TEXT,
                    FOREIGN KEY (contract_id) REFERENCES contracts (id)
                )
            ''')
            
            # 配置表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS settings (
                    key TEXT PRIMARY KEY,
                    value TEXT,
                    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 插入默认配置
            default_settings = {
                'reminder_days': '30',
                'email_enabled': 'false',
                'wechat_enabled': 'false',
            }
            
            for key, value in default_settings.items():
                cursor.execute('''
                    INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)
                ''', (key, value))
            
            conn.commit()
    
    def add_contract(self, contract: Dict) -> int:
        """添加或更新合同"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO contracts 
                (contract_name, party_name, sign_date, expire_date, contact_person, department_contact,
                 contract_department, contract_manager, manager_email, manager_wechat)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                contract.get('contract_name'),
                contract.get('party_name'),
                contract.get('sign_date'),
                contract.get('expire_date'),
                contract.get('contact_person'),
                contract.get('department_contact'),
                contract.get('contract_department'),
                contract.get('contract_manager'),
                contract.get('manager_email'),
                contract.get('manager_wechat')
            ))
            
            conn.commit()
            return cursor.lastrowid
    
    def get_contract(self, contract_id: int) -> Optional[Dict]:
        """获取单个合同"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM contracts WHERE id = ?', (contract_id,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def update_contract(self, contract_id: int, contract: Dict) -> bool:
        """更新合同"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE contracts SET
                    contract_name = ?,
                    party_name = ?,
                    sign_date = ?,
                    expire_date = ?,
                    contact_person = ?,
                    department_contact = ?,
                    contract_department = ?,
                    contract_manager = ?,
                    manager_email = ?,
                    manager_wechat = ?,
                    updated_at = ?
                WHERE id = ?
            ''', (
                contract.get('contract_name'),
                contract.get('party_name'),
                contract.get('sign_date'),
                contract.get('expire_date'),
                contract.get('contact_person'),
                contract.get('department_contact'),
                contract.get('contract_department'),
                contract.get('contract_manager'),
                contract.get('manager_email'),
                contract.get('manager_wechat'),
                datetime.now().isoformat(),
                contract_id
            ))
            conn.commit()
            return cursor.rowcount > 0
    
    def get_all_contracts(self) -> List[Dict]:
        """获取所有合同"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM contracts ORDER BY expire_date')
            return [dict(row) for row in cursor.fetchall()]

    def find_duplicate_contract(self, contract: Dict) -> Optional[int]:
        """
        查找重复合同（基于合同名称+对方单位+到期日期）

        Args:
            contract: 合同信息

        Returns:
            重复合同的ID，如果没有重复返回None
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id FROM contracts
                WHERE contract_name = ?
                  AND party_name = ?
                  AND expire_date = ?
                ORDER BY created_at DESC
                LIMIT 1
            ''', (
                contract.get('contract_name'),
                contract.get('party_name'),
                contract.get('expire_date')
            ))
            row = cursor.fetchone()
            return row[0] if row else None

    def upsert_contract(self, contract: Dict) -> tuple[int, str]:
        """
        添加或更新合同（智能判断）

        Args:
            contract: 合同信息

        Returns:
            (合同ID, 操作类型: 'insert' 或 'update')
        """
        # 查找是否存在重复
        existing_id = self.find_duplicate_contract(contract)

        if existing_id:
            # 更新现有合同
            self.update_contract(existing_id, contract)
            return existing_id, 'update'
        else:
            # 新增合同
            new_id = self.add_contract(contract)
            return new_id, 'insert'
    
    def get_expiring_contracts(self, days: int) -> List[Dict]:
        """获取即将到期的合同"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM contracts 
                WHERE date(expire_date) BETWEEN date('now') AND date('now', '+' || ? || ' days')
                AND status = 'active'
                ORDER BY expire_date
            ''', (days,))
            return [dict(row) for row in cursor.fetchall()]
    
    def update_contract_reminder_status(self, contract_id: int, sent: bool = True):
        """更新合同提醒发送状态"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE contracts 
                SET reminder_sent = ?, updated_at = ?
                WHERE id = ?
            ''', (1 if sent else 0, datetime.now().isoformat(), contract_id))
            conn.commit()
    
    def log_send(self, contract_id: int, reminder_type: str, recipient: str, 
                 status: str, message: str = ""):
        """记录发送日志"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO send_logs 
                (contract_id, reminder_type, recipient, status, message)
                VALUES (?, ?, ?, ?, ?)
            ''', (contract_id, reminder_type, recipient, status, message))
            conn.commit()
    
    def get_send_logs(self, limit: int = 100) -> List[Dict]:
        """获取发送日志"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute('''
                SELECT l.*, c.contract_name 
                FROM send_logs l
                LEFT JOIN contracts c ON l.contract_id = c.id
                ORDER BY l.send_time DESC
                LIMIT ?
            ''', (limit,))
            return [dict(row) for row in cursor.fetchall()]
    
    def set_setting(self, key: str, value: str):
        """保存配置"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR REPLACE INTO settings (key, value, updated_at)
                VALUES (?, ?, ?)
            ''', (key, value, datetime.now().isoformat()))
            conn.commit()
    
    def get_setting(self, key: str, default: str = None) -> Optional[str]:
        """获取配置"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT value FROM settings WHERE key = ?', (key,))
            row = cursor.fetchone()
            return row[0] if row else default
    
    def get_all_settings(self) -> Dict:
        """获取所有配置"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT key, value FROM settings')
            return {row[0]: row[1] for row in cursor.fetchall()}
    
    def delete_contract(self, contract_id: int):
        """删除合同"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM contracts WHERE id = ?', (contract_id,))
            conn.commit()
