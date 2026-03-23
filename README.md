# 合同到期提醒系统

一个完整的合同到期自动提醒系统，支持Excel导入、邮件和企业微信双重提醒。

## 功能特性

- ✅ **Excel合同台账导入** - 一键导入历史合同数据
- ⏰ **自动到期检测** - 每天自动检查即将到期的合同
- 📧 **邮件提醒** - SMTP邮箱自动发送提醒
- 💬 **企业微信提醒** - 应用消息推送到企业微信
- 📊 **可视化界面** - 直观的Web管理界面
- 📝 **发送日志** - 完整的提醒发送记录
- ⚙️ **灵活配置** - 支持自定义提醒天数和提醒方式

## 快速开始

### 1. 安装依赖

```bash
# 安装Python依赖
pip install -r requirements.txt

# 安装前端依赖（可选，如需开发前端）
cd frontend
npm install
```

### 2. 启动Web界面

```bash
python start.py
```

访问 http://localhost:5000 打开管理界面

### 3. 配置提醒

在"提醒配置"页面设置：
- 提前提醒天数
- 邮件SMTP信息
- 企业微信应用信息

### 4. 导入合同数据

下载Excel模板，填写合同信息后上传。

### 5. 设置自动化

使用WorkBuddy自动化功能，每天定时执行：

```bash
python core/cli.py check
```

## Excel格式

Excel文件必须包含以下列：

| 列名 | 说明 | 示例 |
|------|------|------|
| 合同名称 | 合同的名称 | XX酒店IT服务合同 |
| 对方单位 | 合作方名称 | 某某科技有限公司 |
| 签约日期 | 合同签订日期 | 2024-01-01 |
| 到期日期 | 合同到期日期 | 2025-12-31 |
| 联系人 | 负责人姓名 | 张三 |
| 相关部门联系方式 | 部门电话或邮箱 | 138xxxx1234 |

## 企业微信配置

1. 登录企业微信管理后台
2. 进入"应用管理" → "自建应用" → 创建应用
3. 获取以下信息并配置到系统中：
   - 企业ID (CorpID)
   - 应用Secret (CorpSecret)
   - 应用AgentID

## 命令行使用

```bash
# 检查并发送提醒
python core/cli.py check

# 导入Excel
python core/cli.py import 合同台账.xlsx

# 列出所有合同
python core/cli.py list

# 查看即将到期的合同（默认30天）
python core/cli.py expiring

# 查看发送日志
python core/cli.py logs

# 查看统计信息
python core/cli.py summary

# 测试邮件连接
python core/cli.py test-email

# 测试企业微信连接
python core/cli.py test-wechat
```

## 目录结构

```
contract-reminder-skill/
├── SKILL.md              # Skill文档
├── README.md             # 本文件
├── requirements.txt      # Python依赖
├── start.py             # Web服务启动文件
├── core/                # 核心逻辑
│   ├── __init__.py
│   ├── cli.py          # 命令行入口
│   ├── data_manager.py # 数据存储
│   ├── excel_handler.py # Excel处理
│   ├── email_sender.py  # 邮件发送
│   ├── reminder_checker.py # 到期检查
│   └── wechat_sender.py # 企业微信发送
├── config/              # 配置和数据目录
│   ├── database.db     # SQLite数据库
│   └── settings.json   # 配置文件（可选）
└── frontend/            # React前端
    ├── src/
    ├── public/
    └── package.json
```

## 技术栈

- **后端**: Python + Flask
- **前端**: React
- **数据库**: SQLite
- **Excel处理**: openpyxl
- **邮件发送**: smtplib
- **企业微信API**: requests

## 开发

### 前端开发

```bash
cd frontend
npm install
npm start
```

### 后端开发

```bash
python start.py
```

### 构建

```bash
# 构建前端
cd frontend
npm run build

# 然后启动后端即可
python start.py
```

## 部署

1. **本地部署**: 直接运行 `python start.py`
2. **服务器部署**: 配置反向代理（Nginx）+ 进程管理（PM2）
3. **Docker部署**: 可编写Dockerfile容器化部署

## 常见问题

### Q: 如何查看已发送的提醒？
A: 在Web界面的"发送日志"页面查看所有发送记录。

### Q: 邮件发送失败怎么办？
A: 检查SMTP配置是否正确，使用"测试连接"功能验证。部分邮箱需要使用授权码而非登录密码。

### Q: 企业微信收不到消息？
A: 确认企业微信应用配置正确，且接收人在企业中有权限接收应用消息。

### Q: 如何修改提醒天数？
A: 在Web界面的"提醒配置"页面修改"提前提醒天数"。

## 许可证

MIT License

## 作者

WorkBuddy Community Skill
