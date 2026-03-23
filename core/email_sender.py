"""
邮件发送模块 - 使用SMTP发送合同到期提醒邮件
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.header import Header
from typing import List, Optional
import socket


class EmailSender:
    """邮件发送类"""
    
    def __init__(self, smtp_server: str, port: int, sender_email: str, 
                 sender_password: str, use_tls: bool = True):
        """
        初始化邮件发送器
        
        Args:
            smtp_server: SMTP服务器地址
            port: SMTP端口
            sender_email: 发件人邮箱
            sender_password: 发件人密码或授权码
            use_tls: 是否使用TLS加密
        """
        self.smtp_server = smtp_server
        self.port = port
        self.sender_email = sender_email
        self.sender_password = sender_password
        self.use_tls = use_tls
    
    def send_reminder(self, contract: dict, recipients: List[str]) -> tuple[bool, str]:
        """
        发送合同到期提醒邮件
        
        Args:
            contract: 合同信息字典
            recipients: 收件人列表
            
        Returns:
            (是否成功, 错误信息)
        """
        if not recipients:
            return False, "收件人列表为空"
        
        try:
            # 创建邮件
            msg = MIMEMultipart()
            msg['From'] = self.sender_email
            msg['To'] = ', '.join(recipients)
            msg['Subject'] = Header(f'【合同到期提醒】{contract["contract_name"]}', 'utf-8')
            
            # 邮件正文
            body = self._generate_email_body(contract)
            msg.attach(MIMEText(body, 'plain', 'utf-8'))
            
            # 发送邮件
            if self.use_tls:
                server = smtplib.SMTP(self.smtp_server, self.port)
                server.starttls()
            else:
                server = smtplib.SMTP_SSL(self.smtp_server, self.port)
            
            server.login(self.sender_email, self.sender_password)
            server.sendmail(self.sender_email, recipients, msg.as_string())
            server.quit()
            
            return True, "邮件发送成功"
        
        except smtplib.SMTPAuthenticationError:
            return False, "邮箱认证失败，请检查邮箱和密码/授权码"
        except smtplib.SMTPConnectError:
            return False, "无法连接到SMTP服务器，请检查服务器地址和端口"
        except socket.error:
            return False, "网络连接失败"
        except Exception as e:
            return False, f"邮件发送失败: {str(e)}"
    
    def _generate_email_body(self, contract: dict) -> str:
        """生成邮件正文"""
        # 提取合同负责人信息
        manager_info = []
        if contract.get('contract_manager'):
            manager_info.append(f"合同负责人：{contract['contract_manager']}")
        if contract.get('contract_department'):
            manager_info.append(f"相关部门：{contract['contract_department']}")

        manager_section = '\n'.join(manager_info) if manager_info else '（未填写）'

        return f"""
您好，

以下合同即将到期，请及时处理：

━━━━━━━━━━━━━━━━━━━━━━
合同名称：{contract['contract_name']}
对方单位：{contract['party_name']}
签约日期：{contract['sign_date']}
到期日期：{contract['expire_date']}
━━━━━━━━━━━━━━━━━━━━━━
{manager_section}
━━━━━━━━━━━━━━━━━━━━━━
联系人：{contract['contact_person'] or '（未填写）'}
联系方式：{contract['department_contact'] or '（未填写）'}
━━━━━━━━━━━━━━━━━━━━━━

请提前做好续签或更换供应商的准备。

此邮件由合同提醒系统自动发送，请勿直接回复。
"""
    
    def test_connection(self) -> tuple[bool, str]:
        """
        测试SMTP连接
        
        Returns:
            (是否成功, 错误信息)
        """
        try:
            if self.use_tls:
                server = smtplib.SMTP(self.smtp_server, self.port)
                server.starttls()
            else:
                server = smtplib.SMTP_SSL(self.smtp_server, self.port)
            
            server.login(self.sender_email, self.sender_password)
            server.quit()
            
            return True, "连接测试成功"
        
        except smtplib.SMTPAuthenticationError:
            return False, "邮箱认证失败"
        except smtplib.SMTPConnectError:
            return False, "无法连接到SMTP服务器"
        except Exception as e:
            return False, f"连接失败: {str(e)}"


def get_smtp_config(email: str) -> dict:
    """
    根据邮箱地址获取常用SMTP配置
    
    Args:
        email: 邮箱地址
        
    Returns:
        SMTP配置字典
    """
    domain = email.split('@')[-1]
    
    smtp_configs = {
        'qq.com': {
            'smtp_server': 'smtp.qq.com',
            'port': 587,
            'use_tls': True,
            'name': 'QQ邮箱'
        },
        '163.com': {
            'smtp_server': 'smtp.163.com',
            'port': 465,
            'use_tls': False,
            'name': '163邮箱'
        },
        '126.com': {
            'smtp_server': 'smtp.126.com',
            'port': 465,
            'use_tls': False,
            'name': '126邮箱'
        },
        'gmail.com': {
            'smtp_server': 'smtp.gmail.com',
            'port': 587,
            'use_tls': True,
            'name': 'Gmail'
        },
        'outlook.com': {
            'smtp_server': 'smtp.office365.com',
            'port': 587,
            'use_tls': True,
            'name': 'Outlook'
        }
    }
    
    return smtp_configs.get(domain, {
        'smtp_server': f'smtp.{domain}',
        'port': 587,
        'use_tls': True,
        'name': '其他邮箱'
    })
