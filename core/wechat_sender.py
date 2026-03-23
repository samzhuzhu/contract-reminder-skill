"""
企业微信应用消息发送模块
"""
import requests
import json
from typing import List, Optional, Dict


class WeChatSender:
    """企业微信消息发送类"""
    
    def __init__(self, corpid: str, corpsecret: str, agentid: int):
        """
        初始化企业微信发送器
        
        Args:
            corpid: 企业ID
            corpsecret: 应用的Secret
            agentid: 应用的AgentId
        """
        self.corpid = corpid
        self.corpsecret = corpsecret
        self.agentid = agentid
        self.access_token = None
        self.base_url = "https://qyapi.weixin.qq.com/cgi-bin"
    
    def get_access_token(self) -> tuple[bool, str]:
        """
        获取access_token
        
        Returns:
            (是否成功, access_token或错误信息)
        """
        url = f"{self.base_url}/gettoken"
        params = {
            'corpid': self.corpid,
            'corpsecret': self.corpsecret
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            result = response.json()
            
            if result.get('errcode') == 0:
                self.access_token = result.get('access_token')
                return True, self.access_token
            else:
                return False, f"获取access_token失败: {result.get('errmsg')}"
        
        except Exception as e:
            return False, f"请求失败: {str(e)}"
    
    def send_reminder(self, contract: dict, user_ids: List[str] = None, 
                      department_ids: List[int] = None, touser: str = None) -> tuple[bool, str]:
        """
        发送合同到期提醒（文本消息）
        
        Args:
            contract: 合同信息字典
            user_ids: 用户ID列表（企业微信用户ID）
            department_ids: 部门ID列表
            touser: 指定接收人（user_id1|user_id2|user_id3）
            
        Returns:
            (是否成功, 错误信息)
        """
        # 获取access_token
        if not self.access_token:
            success, msg = self.get_access_token()
            if not success:
                return False, msg
        
        # 构建接收人
        if not touser:
            if user_ids:
                touser = '|'.join(user_ids)
            else:
                return False, "未指定接收人"
        
        # 构建消息内容
        message = self._generate_message(contract)
        
        # 发送消息
        url = f"{self.base_url}/message/send?access_token={self.access_token}"
        data = {
            "touser": touser,
            "msgtype": "text",
            "agentid": self.agentid,
            "text": {
                "content": message
            },
            "safe": 0
        }
        
        if department_ids:
            data["toparty"] = '|'.join(map(str, department_ids))
        
        try:
            response = requests.post(url, json=data, timeout=10)
            result = response.json()
            
            if result.get('errcode') == 0:
                return True, "消息发送成功"
            else:
                return False, f"发送失败: {result.get('errmsg')} (错误码: {result.get('errcode')})"
        
        except Exception as e:
            return False, f"请求失败: {str(e)}"
    
    def send_markdown_reminder(self, contract: dict, user_ids: List[str] = None,
                               department_ids: List[int] = None) -> tuple[bool, str]:
        """
        发送合同到期提醒（Markdown消息）
        
        Args:
            contract: 合同信息字典
            user_ids: 用户ID列表
            department_ids: 部门ID列表
            
        Returns:
            (是否成功, 错误信息)
        """
        # 获取access_token
        if not self.access_token:
            success, msg = self.get_access_token()
            if not success:
                return False, msg
        
        # 构建接收人
        touser = '|'.join(user_ids) if user_ids else None
        toparty = '|'.join(map(str, department_ids)) if department_ids else None
        
        if not touser and not toparty:
            return False, "未指定接收人"
        
        # 构建Markdown消息内容
        message = self._generate_markdown_message(contract)
        
        # 发送消息
        url = f"{self.base_url}/message/send?access_token={self.access_token}"
        data = {
            "touser": touser,
            "toparty": toparty,
            "msgtype": "markdown",
            "agentid": self.agentid,
            "markdown": {
                "content": message
            }
        }
        
        try:
            response = requests.post(url, json=data, timeout=10)
            result = response.json()
            
            if result.get('errcode') == 0:
                return True, "消息发送成功"
            else:
                return False, f"发送失败: {result.get('errmsg')}"
        
        except Exception as e:
            return False, f"请求失败: {str(e)}"
    
    def _generate_message(self, contract: dict) -> str:
        """生成文本消息内容"""
        # 提取合同负责人信息
        manager_info = []
        if contract.get('contract_manager'):
            manager_info.append(f"合同负责人：{contract['contract_manager']}")
        if contract.get('contract_department'):
            manager_info.append(f"相关部门：{contract['contract_department']}")

        manager_section = '\n'.join(manager_info) if manager_info else ''

        return f"""
【合同到期提醒】

合同名称：{contract['contract_name']}
对方单位：{contract['party_name']}
到期日期：{contract['expire_date']}
{manager_section}
联系人：{contract['contact_person'] or '（未填写）'}
联系方式：{contract['department_contact'] or '（未填写）'}

请及时处理续签或更换供应商事宜。
"""
    
    def _generate_markdown_message(self, contract: dict) -> str:
        """生成Markdown消息内容"""
        # 提取合同负责人信息
        manager_info = []
        if contract.get('contract_manager'):
            manager_info.append(f"> **合同负责人**：{contract['contract_manager']}")
        if contract.get('contract_department'):
            manager_info.append(f"> **相关部门**：{contract['contract_department']}")

        manager_section = '\n'.join(manager_info) if manager_info else ''

        return f"""
# 📢 合同到期提醒

## 合同信息
> **合同名称**：{contract['contract_name']}
> **对方单位**：{contract['party_name']}
> **到期日期**：<font color="warning">{contract['expire_date']}</font>
{manager_section}
> **联系人**：{contract['contact_person'] or '（未填写）'}
> **联系方式**：{contract['department_contact'] or '（未填写）'}

---
请提前做好续签或更换供应商的准备。
"""
    
    def test_connection(self) -> tuple[bool, str]:
        """
        测试连接（尝试获取access_token）
        
        Returns:
            (是否成功, 错误信息)
        """
        success, msg = self.get_access_token()
        return success, msg
    
    def get_department_list(self) -> List[Dict]:
        """
        获取部门列表
        
        Returns:
            部门列表
        """
        if not self.access_token:
            success, msg = self.get_access_token()
            if not success:
                return []
        
        url = f"{self.base_url}/department/list?access_token={self.access_token}"
        
        try:
            response = requests.get(url, timeout=10)
            result = response.json()
            
            if result.get('errcode') == 0:
                return result.get('department', [])
            else:
                return []
        
        except Exception as e:
            return []
