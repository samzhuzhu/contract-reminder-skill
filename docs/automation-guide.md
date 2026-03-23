# WorkBuddy 自动化配置指南

本指南说明如何在 WorkBuddy 中配置自动化，每天自动检查合同到期并发送提醒。

## 方法一：使用 WorkBuddy 自动化功能（推荐）

1. **打开自动化配置**
   - 在 WorkBuddy 中找到自动化/任务功能
   - 创建新的自动化任务

2. **配置自动化参数**
   ```toml
   name = "合同到期提醒"
   prompt = "cd contract-reminder-skill && python core/cli.py check"
   rrule = "FREQ=DAILY;BYHOUR=9;BYMINUTE=0"
   cwds = ["c:/Users/sam.zhu.SAM/WorkBuddy/Claw/contract-reminder-skill"]
   status = "ACTIVE"
   ```

3. **参数说明**
   - `name`: 自动化任务名称
   - `prompt`: 要执行的命令
   - `rrule`: 执行频率（RRULE格式）
     - `FREQ=DAILY`: 每天执行
     - `BYHOUR=9;BYMINUTE=0`: 每天上午9点
   - `cwds`: 工作目录
   - `status`: `ACTIVE` 表示启用

## 方法二：使用系统定时任务

### Windows 任务计划程序

1. 打开"任务计划程序"
2. 创建基本任务
3. 设置触发器：每天上午9点
4. 设置操作：
   - 程序：`python`
   - 参数：`core\cli.py check`
   - 起始于：`c:\Users\sam.zhu.SAM\WorkBuddy\Claw\contract-reminder-skill`

### Linux/Mac Cron

```bash
# 编辑 crontab
crontab -e

# 添加定时任务（每天上午9点执行）
0 9 * * * cd /path/to/contract-reminder-skill && python core/cli.py check
```

## 执行频率自定义

根据需要调整执行频率：

### 每天
```
FREQ=DAILY;BYHOUR=9;BYMINUTE=0
```

### 每周一早上9点
```
FREQ=WEEKLY;BYDAY=MO;BYHOUR=9;BYMINUTE=0
```

### 每天早上8点和下午5点
```
FREQ=DAILY;BYHOUR=8,17;BYMINUTE=0
```

### 每小时
```
FREQ=HOURLY;INTERVAL=1
```

## 查看执行结果

自动化执行后，可以通过以下方式查看结果：

1. **Web界面日志**: 在"发送日志"页面查看发送记录
2. **命令行**: 运行 `python core/cli.py logs` 查看历史记录
3. **统计信息**: 运行 `python core/cli.py summary` 查看概况

## 故障排查

### 自动化未执行

1. 检查自动化状态是否为 `ACTIVE`
2. 检查执行时间是否已过
3. 查看自动化执行日志

### 提醒未发送

1. 运行 `python core/cli.py test-email` 测试邮件配置
2. 运行 `python core/cli.py test-wechat` 测试企业微信配置
3. 检查合同数据是否正确（到期日期格式）
4. 检查配置的提醒天数是否合适

### 权限问题

Windows下可能需要使用绝对路径：
```
c:\Users\sam.zhu.SAM\WorkBuddy\Claw\contract-reminder-skill\core\cli.py check
```

## 示例配置

### 完整自动化配置示例

```toml
name = "合同到期每日检查"
prompt = """
cd c:/Users/sam.zhu.SAM/WorkBuddy/Claw/contract-reminder-skill
python core/cli.py check
"""
rrule = "FREQ=DAILY;BYHOUR=9;BYMINUTE=0"
cwds = ["c:/Users/sam.zhu.SAM/WorkBuddy/Claw/contract-reminder-skill"]
status = "ACTIVE"
```

### 测试用配置（每分钟执行，用于调试）

```toml
name = "合同到期提醒测试"
prompt = "cd c:/Users/sam.zhu.SAM/WorkBuddy/Claw/contract-reminder-skill && python core/cli.py check"
rrule = "FREQ=HOURLY;INTERVAL=1"
cwds = ["c:/Users/sam.zhu.SAM/WorkBuddy/Claw/contract-reminder-skill"]
status = "PAUSED"
```

## 注意事项

1. **首次配置**：建议先手动执行一次检查，确认配置正确后再设置自动化
2. **提醒天数**：在Web界面配置合理的提醒天数（建议30天）
3. **收件人配置**：确保合同数据中的联系方式包含邮箱或企业微信用户ID
4. **日志监控**：定期查看发送日志，确保提醒正常发送
