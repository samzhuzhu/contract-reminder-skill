---
name: contract-reminder
description: 合同到期自动提醒系统。支持Excel合同台账导入、智能去重、可视化Web管理界面，并通过邮件（SMTP）和企业微信应用消息双渠道自动推送到期提醒，适合酒店、地产等需要管理大量供应商合同的团队使用。
version: 1.0.0
author: WorkBuddy Community
tags:
  - 合同管理
  - 到期提醒
  - 企业微信
  - 邮件通知
  - Excel导入
---

# 合同到期提醒系统 (Contract Reminder)

## 功能简介

一个完整的合同到期自动提醒系统，适用于需要管理大量供应商/合作方合同的企业团队。支持：

- 📊 **Excel 合同台账导入** — 一键导入历史合同数据，智能去重（相同合同名+对方单位+到期日期自动跳过）
- ⏰ **自动到期检测** — 每天定时检查即将到期的合同，支持自定义提前提醒天数
- 📧 **邮件提醒** — 通过 SMTP 自动发送提醒，支持 QQ邮箱、163邮箱等主流邮箱
- 💬 **企业微信提醒** — 应用消息直接推送到企业微信，合同负责人和管理员同时收到
- 📊 **可视化 Web 界面** — 浏览器打开即用，合同列表、统计、配置一页搞定
- 📝 **发送日志** — 完整记录每次提醒发送记录

---

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 启动 Web 界面

```bash
cd contract-reminder-skill
python start.py
```

打开浏览器访问：**http://localhost:5000**

### 3. 配置提醒方式

在页面的"提醒配置"标签页中填写：
- 提前提醒天数（默认 30 天）
- 邮件 SMTP 信息（可选）
- 企业微信应用凭证（可选）
- 管理员邮箱/企业微信账号（可选，用于双重通知）

### 4. 导入合同数据

下载 Excel 模板 → 填写合同信息 → 上传导入

### 5. 设置定时自动检查（推荐）

使用 WorkBuddy 自动化功能，每天早上 9 点自动执行：

```bash
cd contract-reminder-skill
python core/cli.py check
```

---

## Excel 格式说明

上传的 Excel 文件必须包含以下列（列名需完全匹配）：

| 列名 | 说明 | 示例 |
|------|------|------|
| 合同名称 | 合同的完整名称 | XX酒店IT服务合同 |
| 对方单位 | 合作方/供应商名称 | 某某科技有限公司 |
| 签约日期 | 合同签订日期 | 2024-01-01 |
| 到期日期 | 合同到期日期 | 2025-12-31 |
| 联系人 | 合同负责人姓名 | 张三 |
| 相关部门联系方式 | 负责人邮箱或手机号 | zhangsan@company.com |

> 下载 Excel 模板：启动系统后访问 http://localhost:5000，点击"下载模板"按钮。

---

## 命令行使用

```bash
# 检查并发送到期提醒
python core/cli.py check

# 导入 Excel 合同台账
python core/cli.py import 合同台账.xlsx

# 查看所有合同
python core/cli.py list

# 查看即将到期的合同（默认30天内）
python core/cli.py expiring

# 查看发送日志
python core/cli.py logs

# 查看统计摘要
python core/cli.py summary

# 测试邮件连接
python core/cli.py test-email

# 测试企业微信连接
python core/cli.py test-wechat
```

---

## 提醒渠道配置

### 邮件（SMTP）

| 字段 | 说明 | QQ邮箱示例 |
|------|------|------|
| SMTP 服务器 | 邮件服务器地址 | smtp.qq.com |
| 端口 | SMTP 端口 | 587（TLS）|
| 发件人邮箱 | 发送提醒的邮箱地址 | yourname@qq.com |
| 授权码 | 邮箱 SMTP 授权码（非登录密码） | 16位授权码 |

> QQ邮箱授权码获取：登录 QQ 邮箱 → 设置 → 账户 → 开启 SMTP 服务 → 生成授权码

### 企业微信应用消息

1. 登录企业微信管理后台 → 应用管理 → 自建应用 → 创建应用
2. 获取以下三项凭证填入系统配置：
   - **企业 ID（CorpID）**：在"我的企业"页面获取
   - **应用 Secret（CorpSecret）**：在应用详情页获取
   - **应用 AgentID**：在应用详情页获取

---

## 目录结构

```
contract-reminder-skill/
├── SKILL.md              # Skill 描述文件（本文件）
├── README.md             # 详细文档
├── requirements.txt      # Python 依赖
├── start.py              # Web 服务启动入口
├── core/                 # 核心逻辑
│   ├── cli.py            # 命令行入口
│   ├── data_manager.py   # 数据库管理（SQLite）
│   ├── excel_handler.py  # Excel 导入解析
│   ├── email_sender.py   # 邮件发送
│   ├── reminder_checker.py # 到期检查调度
│   └── wechat_sender.py  # 企业微信消息发送
├── config/               # 运行时数据目录（自动创建）
│   ├── database.db       # SQLite 数据库（自动生成）
│   └── uploads/          # 上传文件临时目录（自动创建）
└── frontend/             # Web 前端（已构建）
    └── build/            # 构建产物，直接由 Flask 托管
```

---

## 技术栈

- **后端**：Python 3.8+ / Flask / Flask-CORS
- **前端**：React（已预构建，无需 Node.js 即可运行）
- **数据库**：SQLite（零配置，自动初始化）
- **Excel 处理**：openpyxl
- **通知渠道**：smtplib（邮件）/ 企业微信应用消息 API

---

## 常见问题

**Q：邮件发送失败？**  
A：确认 SMTP 配置正确，密码需填写授权码（非登录密码）。QQ 邮箱需在设置中手动开启 SMTP 服务。

**Q：企业微信收不到消息？**  
A：确认 CorpID、CorpSecret、AgentID 填写正确，并确认接收人用户名在企业通讯录中存在。

**Q：同一 Excel 上传多次会重复吗？**  
A：不会。系统会根据"合同名称 + 对方单位 + 到期日期"自动判断是否重复，重复则更新，不重复才新增。

**Q：到期日期已过的合同还会提醒吗？**  
A：不会自动提醒，但仍会保留在合同列表中，可手动查看或删除。

---

## License

MIT License
