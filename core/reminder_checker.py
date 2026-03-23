"""
合同到期检查器 - 检查到期合同并触发提醒
"""
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from .data_manager import DataManager
from .email_sender import EmailSender
from .wechat_sender import WeChatSender


class ReminderChecker:
    """合同到期提醒检查器"""
    
    def __init__(self, db_path: str = None):
        """初始化检查器"""
        self.db = DataManager(db_path)
        self.email_sender = None
        self.wechat_sender = None
    
    def load_email_config(self) -> bool:
        """加载邮箱配置"""
        settings = self.db.get_all_settings()
        
        required_keys = [
            'smtp_server', 'smtp_port', 'email_sender', 
            'email_password', 'email_enabled'
        ]
        
        if not all(settings.get(k) for k in required_keys):
            return False
        
        if settings.get('email_enabled') != 'true':
            return False
        
        try:
            use_tls = settings.get('email_use_tls', 'true') == 'true'
            port = int(settings.get('smtp_port', 587))
            
            self.email_sender = EmailSender(
                smtp_server=settings.get('smtp_server'),
                port=port,
                sender_email=settings.get('email_sender'),
                sender_password=settings.get('email_password'),
                use_tls=use_tls
            )
            return True
        except Exception as e:
            print(f"加载邮箱配置失败: {str(e)}")
            return False
    
    def load_wechat_config(self) -> bool:
        """加载企业微信配置"""
        settings = self.db.get_all_settings()
        
        required_keys = ['wechat_corpid', 'wechat_corpsecret', 
                          'wechat_agentid', 'wechat_enabled']
        
        if not all(settings.get(k) for k in required_keys):
            return False
        
        if settings.get('wechat_enabled') != 'true':
            return False
        
        try:
            self.wechat_sender = WeChatSender(
                corpid=settings.get('wechat_corpid'),
                corpsecret=settings.get('wechat_corpsecret'),
                agentid=int(settings.get('wechat_agentid'))
            )
            return True
        except Exception as e:
            print(f"加载企业微信配置失败: {str(e)}")
            return False
    
    def check_and_send(self, reminder_days: int = None) -> Dict:
        """
        检查并发送提醒
        
        Args:
            reminder_days: 提前几天提醒（默认从配置读取）
            
        Returns:
            结果统计字典
        """
        # 获取提醒天数
        if reminder_days is None:
            reminder_days = int(self.db.get_setting('reminder_days', 30))
        
        # 加载发送器配置
        email_enabled = self.load_email_config()
        wechat_enabled = self.load_wechat_config()
        
        if not email_enabled and not wechat_enabled:
            return {
                'success': False,
                'message': '未配置任何提醒方式（邮件/企业微信）',
                'results': []
            }
        
        # 获取即将到期的合同
        expiring_contracts = self.db.get_expiring_contracts(reminder_days)
        
        if not expiring_contracts:
            return {
                'success': True,
                'message': f'没有{reminder_days}天内到期的合同',
                'results': []
            }
        
        # 逐个发送提醒
        results = []
        success_count = 0
        failed_count = 0
        
        for contract in expiring_contracts:
            result = self._send_contract_reminder(contract)
            results.append(result)
            
            if result['success']:
                success_count += 1
                # 更新提醒状态
                self.db.update_contract_reminder_status(contract['id'], sent=True)
            else:
                failed_count += 1
        
        return {
            'success': True,
            'message': f'检查完成：成功{success_count}条，失败{failed_count}条',
            'total': len(expiring_contracts),
            'success_count': success_count,
            'failed_count': failed_count,
            'results': results
        }
    
    def _send_contract_reminder(self, contract: Dict) -> Dict:
        """
        发送单个合同提醒
        
        Args:
            contract: 合同信息
            
        Returns:
            发送结果字典
        """
        results = []
        
        # 发送邮件
        if self.email_sender:
            # 从合同信息中提取邮箱或使用默认收件人
            recipients = self._extract_recipients(contract, 'email')
            
            if recipients:
                success, msg = self.email_sender.send_reminder(contract, recipients)
                self.db.log_send(
                    contract_id=contract['id'],
                    reminder_type='email',
                    recipient=', '.join(recipients),
                    status='success' if success else 'failed',
                    message=msg
                )
                results.append({
                    'type': 'email',
                    'success': success,
                    'message': msg
                })
        
        # 发送企业微信
        if self.wechat_sender:
            user_ids = self._extract_recipients(contract, 'wechat_userid')
            
            if user_ids:
                success, msg = self.wechat_sender.send_reminder(
                    contract=contract,
                    user_ids=user_ids
                )
                self.db.log_send(
                    contract_id=contract['id'],
                    reminder_type='wechat',
                    recipient=', '.join(user_ids),
                    status='success' if success else 'failed',
                    message=msg
                )
                results.append({
                    'type': 'wechat',
                    'success': success,
                    'message': msg
                })
        
        # 如果没有发送任何消息
        if not results:
            return {
                'success': False,
                'message': '未配置收件人信息'
            }
        
        # 判断是否全部成功
        all_success = all(r['success'] for r in results)
        
        return {
            'success': all_success,
            'contract_name': contract['contract_name'],
            'expire_date': contract['expire_date'],
            'results': results
        }
    
    def _extract_recipients(self, contract: Dict, rtype: str) -> List[str]:
        """
        从合同信息中提取收件人（包括合同负责人和管理员）

        Args:
            contract: 合同信息
            rtype: 收件人类型 ('email' 或 'wechat_userid')

        Returns:
            收件人列表
        """
        recipients = []
        seen = set()  # 避免重复

        # 1. 优先提取合同负责人信息
        if rtype == 'email':
            manager_email = contract.get('manager_email', '')
            if manager_email and '@' in manager_email:
                recipients.append(manager_email)
                seen.add(manager_email)
        elif rtype == 'wechat_userid':
            manager_wechat = contract.get('manager_wechat', '')
            if manager_wechat:
                recipients.append(manager_wechat)
                seen.add(manager_wechat)

        # 2. 尝试从联系方式中提取（兼容旧数据）
        contact = contract.get('department_contact', '')

        if rtype == 'email':
            # 检查是否是邮箱格式
            if '@' in contact and contact not in seen:
                recipients.append(contact)
                seen.add(contact)
            # 检查是否有逗号分隔的多个邮箱
            if ',' in contact:
                for e in contact.split(','):
                    e = e.strip()
                    if '@' in e and e not in seen:
                        recipients.append(e)
                        seen.add(e)

        elif rtype == 'wechat_userid':
            # 如果联系方式是企业微信用户ID格式
            if contact and not ('@' in contact or 'http' in contact) and contact not in seen:
                recipients.append(contact)
                seen.add(contact)

        # 3. 添加管理员（你）- 从配置读取
        if rtype == 'email':
            admin_email = self.db.get_setting('admin_email', '')
            if admin_email and '@' in admin_email and admin_email not in seen:
                recipients.append(admin_email)
                seen.add(admin_email)
        elif rtype == 'wechat_userid':
            admin_wechat = self.db.get_setting('admin_wechat', '')
            if admin_wechat and admin_wechat not in seen:
                recipients.append(admin_wechat)
                seen.add(admin_wechat)

        return recipients
    
    def get_expiring_contracts(self, days: int) -> List[Dict]:
        """
        获取即将到期的合同列表
        
        Args:
            days: 天数
            
        Returns:
            合同列表
        """
        return self.db.get_expiring_contracts(days)
    
    def get_contracts_summary(self) -> Dict:
        """
        获取合同概况统计
        
        Returns:
            统计信息字典
        """
        all_contracts = self.db.get_all_contracts()
        
        total = len(all_contracts)
        
        # 统计不同状态
        active = sum(1 for c in all_contracts if c['status'] == 'active')
        expired = sum(1 for c in all_contracts if c['status'] == 'expired')
        
        # 统计即将到期的
        reminder_days = int(self.db.get_setting('reminder_days', 30))
        expiring = len(self.db.get_expiring_contracts(reminder_days))
        
        return {
            'total': total,
            'active': active,
            'expired': expired,
            'expiring': expiring,
            'reminder_days': reminder_days
        }
