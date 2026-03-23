"""
命令行入口 - 提供命令行接口
"""
import sys
import os
import argparse
from datetime import datetime

# 添加父目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.data_manager import DataManager
from core.excel_handler import ExcelHandler
from core.reminder_checker import ReminderChecker
from core.email_sender import EmailSender
from core.wechat_sender import WeChatSender


def cmd_check(args):
    """检查并发送提醒"""
    print(f"[{datetime.now()}] 开始检查合同到期情况...")
    
    checker = ReminderChecker()
    result = checker.check_and_send(reminder_days=args.days)
    
    print(f"\n{result['message']}")
    
    if result.get('results'):
        print("\n详细结果:")
        for r in result['results']:
            status = "✓" if r['success'] else "✗"
            print(f"  {status} {r.get('contract_name', 'Unknown')}")
    
    return 0 if result['success'] else 1


def cmd_import(args):
    """导入Excel文件"""
    print(f"正在导入Excel文件: {args.file}")
    
    if not os.path.exists(args.file):
        print(f"错误: 文件不存在: {args.file}")
        return 1
    
    # 验证Excel
    handler = ExcelHandler()
    is_valid, msg = handler.validate_excel(args.file)
    
    if not is_valid:
        print(f"Excel验证失败: {msg}")
        return 1
    
    print("Excel验证通过，正在解析...")
    
    # 解析Excel
    try:
        contracts = handler.parse_excel(args.file)
        print(f"解析成功，共找到 {len(contracts)} 条合同记录")
        
        # 保存到数据库
        db = DataManager()
        count = 0
        for contract in contracts:
            try:
                db.add_contract(contract)
                count += 1
            except Exception as e:
                print(f"保存合同失败 ({contract.get('contract_name')}): {str(e)}")
        
        print(f"\n成功导入 {count}/{len(contracts)} 条合同记录")
        return 0
    
    except Exception as e:
        print(f"解析Excel失败: {str(e)}")
        return 1


def cmd_list(args):
    """列出所有合同"""
    db = DataManager()
    contracts = db.get_all_contracts()
    
    if not contracts:
        print("没有找到合同记录")
        return 0
    
    print(f"\n共 {len(contracts)} 条合同记录:\n")
    print("-" * 100)
    print(f"{'ID':<5} {'合同名称':<30} {'对方单位':<20} {'到期日期':<12} {'联系人':<10} {'状态':<10}")
    print("-" * 100)
    
    for c in contracts:
        print(f"{c['id']:<5} {c['contract_name']:<30} {c['party_name']:<20} {c['expire_date']:<12} {c['contact_person']:<10} {c['status']:<10}")
    
    print("-" * 100)
    return 0


def cmd_expiring(args):
    """列出即将到期的合同"""
    checker = ReminderChecker()
    contracts = checker.get_expiring_contracts(args.days)
    
    if not contracts:
        print(f"没有{args.days}天内到期的合同")
        return 0
    
    print(f"\n{args.days}天内到期的合同 (共{len(contracts)}条):\n")
    print("-" * 100)
    print(f"{'ID':<5} {'合同名称':<30} {'对方单位':<20} {'到期日期':<12} {'联系人':<10}")
    print("-" * 100)
    
    for c in contracts:
        print(f"{c['id']:<5} {c['contract_name']:<30} {c['party_name']:<20} {c['expire_date']:<12} {c['contact_person']:<10}")
    
    print("-" * 100)
    return 0


def cmd_logs(args):
    """查看发送日志"""
    db = DataManager()
    logs = db.get_send_logs(limit=args.limit)
    
    if not logs:
        print("没有发送日志")
        return 0
    
    print(f"\n最近 {len(logs)} 条发送记录:\n")
    print("-" * 120)
    print(f"{'时间':<20} {'类型':<10} {'合同':<30} {'接收人':<20} {'状态':<10}")
    print("-" * 120)
    
    for log in logs:
        contract_name = log.get('contract_name', 'Unknown')[:30]
        print(f"{log['send_time'][:19]:<20} {log['reminder_type']:<10} {contract_name:<30} {log['recipient']:<20} {log['status']:<10}")
    
    print("-" * 120)
    return 0


def cmd_summary(args):
    """查看统计信息"""
    checker = ReminderChecker()
    summary = checker.get_contracts_summary()
    
    print("\n合同概况统计:\n")
    print(f"  总合同数: {summary['total']}")
    print(f"  生效中: {summary['active']}")
    print(f"  已过期: {summary['expired']}")
    print(f"  即将到期({summary['reminder_days']}天内): {summary['expiring']}")
    print()
    return 0


def cmd_test_email(args):
    """测试邮件发送"""
    db = DataManager()
    settings = db.get_all_settings()
    
    required = ['smtp_server', 'smtp_port', 'email_sender', 'email_password']
    missing = [k for k in required if not settings.get(k)]
    
    if missing:
        print(f"缺少邮件配置: {', '.join(missing)}")
        return 1
    
    sender = EmailSender(
        smtp_server=settings['smtp_server'],
        port=int(settings['smtp_port']),
        sender_email=settings['email_sender'],
        sender_password=settings['email_password'],
        use_tls=settings.get('email_use_tls', 'true') == 'true'
    )
    
    print("正在测试邮件发送...")
    success, msg = sender.test_connection()
    
    if success:
        print(f"✓ {msg}")
        return 0
    else:
        print(f"✗ {msg}")
        return 1


def cmd_test_wechat(args):
    """测试企业微信连接"""
    db = DataManager()
    settings = db.get_all_settings()
    
    required = ['wechat_corpid', 'wechat_corpsecret', 'wechat_agentid']
    missing = [k for k in required if not settings.get(k)]
    
    if missing:
        print(f"缺少企业微信配置: {', '.join(missing)}")
        return 1
    
    sender = WeChatSender(
        corpid=settings['wechat_corpid'],
        corpsecret=settings['wechat_corpsecret'],
        agentid=int(settings['wechat_agentid'])
    )
    
    print("正在测试企业微信连接...")
    success, msg = sender.test_connection()
    
    if success:
        print(f"✓ 连接成功，access_token已获取")
        return 0
    else:
        print(f"✗ {msg}")
        return 1


def main():
    parser = argparse.ArgumentParser(description='合同到期提醒系统')
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # check命令
    parser_check = subparsers.add_parser('check', help='检查并发送提醒')
    parser_check.add_argument('-d', '--days', type=int, default=None, help='提醒天数')
    parser_check.set_defaults(func=cmd_check)
    
    # import命令
    parser_import = subparsers.add_parser('import', help='导入Excel文件')
    parser_import.add_argument('file', help='Excel文件路径')
    parser_import.set_defaults(func=cmd_import)
    
    # list命令
    parser_list = subparsers.add_parser('list', help='列出所有合同')
    parser_list.set_defaults(func=cmd_list)
    
    # expiring命令
    parser_expiring = subparsers.add_parser('expiring', help='列出即将到期的合同')
    parser_expiring.add_argument('-d', '--days', type=int, default=30, help='天数')
    parser_expiring.set_defaults(func=cmd_expiring)
    
    # logs命令
    parser_logs = subparsers.add_parser('logs', help='查看发送日志')
    parser_logs.add_argument('-l', '--limit', type=int, default=50, help='显示条数')
    parser_logs.set_defaults(func=cmd_logs)
    
    # summary命令
    parser_summary = subparsers.add_parser('summary', help='查看统计信息')
    parser_summary.set_defaults(func=cmd_summary)
    
    # test-email命令
    parser_test_email = subparsers.add_parser('test-email', help='测试邮件连接')
    parser_test_email.set_defaults(func=cmd_test_email)
    
    # test-wechat命令
    parser_test_wechat = subparsers.add_parser('test-wechat', help='测试企业微信连接')
    parser_test_wechat.set_defaults(func=cmd_test_wechat)
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    return args.func(args)


if __name__ == '__main__':
    sys.exit(main())
