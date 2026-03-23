"""
Flask后端 - 提供Web界面API
"""
import sys
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import json
from datetime import datetime

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.data_manager import DataManager
from core.excel_handler import ExcelHandler
from core.reminder_checker import ReminderChecker
from core.email_sender import EmailSender
from core.wechat_sender import WeChatSender


app = Flask(__name__, static_folder='frontend/build', static_url_path='')
CORS(app, resources={r"/api/*": {"origins": "*"}})

# 数据库路径
DB_DIR = os.path.join(os.path.dirname(__file__), 'config')


@app.route('/')
def index():
    """前端入口"""
    return send_from_directory('frontend/build', 'index.html')


@app.route('/api/contracts', methods=['GET'])
def get_contracts():
    """获取所有合同"""
    db = DataManager()
    contracts = db.get_all_contracts()
    return jsonify({'success': True, 'data': contracts})


@app.route('/api/contracts/<int:contract_id>', methods=['DELETE'])
def delete_contract(contract_id):
    """删除合同"""
    db = DataManager()
    db.delete_contract(contract_id)
    return jsonify({'success': True, 'message': '删除成功'})


@app.route('/api/contracts/<int:contract_id>', methods=['GET'])
def get_contract(contract_id):
    """获取单个合同"""
    db = DataManager()
    contract = db.get_contract(contract_id)
    if contract:
        return jsonify({'success': True, 'data': contract})
    return jsonify({'success': False, 'message': '合同不存在'})


@app.route('/api/contracts/<int:contract_id>', methods=['PUT'])
def update_contract(contract_id):
    """更新合同"""
    data = request.json
    db = DataManager()
    success = db.update_contract(contract_id, data)
    if success:
        return jsonify({'success': True, 'message': '更新成功'})
    return jsonify({'success': False, 'message': '合同不存在或更新失败'})


@app.route('/api/contracts', methods=['POST'])
def create_contract():
    """创建合同"""
    data = request.json
    db = DataManager()
    try:
        contract_id = db.add_contract(data)
        return jsonify({'success': True, 'message': '创建成功', 'data': {'id': contract_id}})
    except Exception as e:
        return jsonify({'success': False, 'message': f'创建失败: {str(e)}'})


@app.route('/api/upload', methods=['POST'])
def upload_excel():
    """上传并导入Excel"""
    if 'file' not in request.files:
        return jsonify({'success': False, 'message': '未上传文件'})

    file = request.files['file']
    if file.filename == '':
        return jsonify({'success': False, 'message': '未选择文件'})

    # 保存文件
    upload_dir = os.path.join(DB_DIR, 'uploads')
    os.makedirs(upload_dir, exist_ok=True)

    filename = f"{datetime.now().strftime('%Y%m%d%H%M%S')}_{file.filename}"
    filepath = os.path.join(upload_dir, filename)
    file.save(filepath)

    # 验证并解析Excel
    handler = ExcelHandler()
    is_valid, msg = handler.validate_excel(filepath)

    if not is_valid:
        try:
            os.remove(filepath)
        except:
            pass
        return jsonify({'success': False, 'message': msg})

    # 解析并保存
    contracts = None
    try:
        contracts = handler.parse_excel(filepath)
        db = DataManager()

        insert_count = 0
        update_count = 0
        error_count = 0

        for contract in contracts:
            try:
                contract_id, action = db.upsert_contract(contract)
                if action == 'insert':
                    insert_count += 1
                else:
                    update_count += 1
            except Exception as e:
                error_count += 1
                print(f'导入合同失败: {contract.get("contract_name")} - {str(e)}')

        # 删除临时文件
        try:
            os.remove(filepath)
        except Exception as e:
            # 如果删除失败，记录警告但不影响返回结果
            print(f'警告: 临时文件删除失败 - {str(e)}')

        message_parts = []
        if insert_count > 0:
            message_parts.append(f'新增{insert_count}条')
        if update_count > 0:
            message_parts.append(f'更新{update_count}条')
        if error_count > 0:
            message_parts.append(f'失败{error_count}条')

        return jsonify({
            'success': True,
            'message': f'导入完成: {", ".join(message_parts)}',
            'inserted': insert_count,
            'updated': update_count,
            'failed': error_count,
            'total': len(contracts)
        })

    except Exception as e:
        # 删除临时文件
        try:
            os.remove(filepath)
        except:
            pass
        return jsonify({'success': False, 'message': f'导入失败: {str(e)}'})


@app.route('/api/settings', methods=['GET'])
def get_settings():
    """获取配置"""
    db = DataManager()
    settings = db.get_all_settings()
    return jsonify({'success': True, 'data': settings})


@app.route('/api/settings', methods=['POST'])
def save_settings():
    """保存配置"""
    data = request.json
    db = DataManager()
    
    for key, value in data.items():
        if value is not None:
            db.set_setting(key, str(value))
    
    return jsonify({'success': True, 'message': '配置已保存'})


@app.route('/api/summary', methods=['GET'])
def get_summary():
    """获取统计信息"""
    checker = ReminderChecker()
    summary = checker.get_contracts_summary()
    return jsonify({'success': True, 'data': summary})


@app.route('/api/expiring', methods=['GET'])
def get_expiring():
    """获取即将到期的合同"""
    days = request.args.get('days', 30, type=int)
    checker = ReminderChecker()
    contracts = checker.get_expiring_contracts(days)
    return jsonify({'success': True, 'data': contracts})


@app.route('/api/logs', methods=['GET'])
def get_logs():
    """获取发送日志"""
    limit = request.args.get('limit', 50, type=int)
    db = DataManager()
    logs = db.get_send_logs(limit)
    return jsonify({'success': True, 'data': logs})


@app.route('/api/check', methods=['POST'])
def check_reminders():
    """手动检查并发送提醒"""
    data = request.json or {}
    days = data.get('days')
    
    checker = ReminderChecker()
    result = checker.check_and_send(reminder_days=days)
    
    return jsonify(result)


@app.route('/api/test/email', methods=['POST'])
def test_email():
    """测试邮件连接"""
    db = DataManager()
    settings = db.get_all_settings()
    
    required = ['smtp_server', 'smtp_port', 'email_sender', 'email_password']
    missing = [k for k in required if not settings.get(k)]
    
    if missing:
        return jsonify({'success': False, 'message': f"缺少配置: {', '.join(missing)}"})
    
    sender = EmailSender(
        smtp_server=settings['smtp_server'],
        port=int(settings['smtp_port']),
        sender_email=settings['email_sender'],
        sender_password=settings['email_password'],
        use_tls=settings.get('email_use_tls', 'true') == 'true'
    )
    
    success, msg = sender.test_connection()
    return jsonify({'success': success, 'message': msg})


@app.route('/api/test/wechat', methods=['POST'])
def test_wechat():
    """测试企业微信连接"""
    db = DataManager()
    settings = db.get_all_settings()
    
    required = ['wechat_corpid', 'wechat_corpsecret', 'wechat_agentid']
    missing = [k for k in required if not settings.get(k)]
    
    if missing:
        return jsonify({'success': False, 'message': f"缺少配置: {', '.join(missing)}"})
    
    sender = WeChatSender(
        corpid=settings['wechat_corpid'],
        corpsecret=settings['wechat_corpsecret'],
        agentid=int(settings['wechat_agentid'])
    )
    
    success, msg = sender.test_connection()
    return jsonify({'success': success, 'message': msg})


@app.route('/api/template', methods=['GET'])
def download_template():
    """下载Excel模板"""
    handler = ExcelHandler()
    template_path = os.path.join(DB_DIR, 'template.xlsx')
    
    handler.export_template(template_path)
    
    return send_from_directory(DB_DIR, 'template.xlsx', as_attachment=True)


if __name__ == '__main__':
    # 确保目录存在
    os.makedirs(DB_DIR, exist_ok=True)
    
    print("=" * 50)
    print("合同到期提醒系统 - Web界面")
    print("=" * 50)
    print("\n访问地址: http://localhost:5000")
    print("按 Ctrl+C 停止服务\n")
    
    app.run(host='0.0.0.0', port=5000, debug=True)
