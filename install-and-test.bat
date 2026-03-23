@echo off
chcp 65001 >nul
echo ====================================
echo 合同到期提醒系统 - 安装和测试
echo ====================================
echo.

echo [1/3] 安装Python依赖...
pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo 错误：依赖安装失败！
    pause
    exit /b 1
)

echo.
echo [2/3] 测试核心模块...
python -c "from core.data_manager import DataManager; print('✓ 数据模块正常')"
if errorlevel 1 (
    echo.
    echo 错误：核心模块测试失败！
    pause
    exit /b 1
)

python -c "from core.reminder_checker import ReminderChecker; print('✓ 提醒检查模块正常')"
if errorlevel 1 (
    echo.
    echo 错误：提醒检查模块测试失败！
    pause
    exit /b 1
)

echo.
echo [3/3] 测试命令行工具...
python core/cli.py --help
if errorlevel 1 (
    echo.
    echo 错误：命令行工具测试失败！
    pause
    exit /b 1
)

echo.
echo ====================================
echo 测试完成！
echo ====================================
echo.
echo 下一步：
echo   1. 运行: python start.py
echo   2. 访问: http://localhost:5000
echo   3. 上传Excel合同台账
echo   4. 配置邮件和企业微信
echo.
pause
