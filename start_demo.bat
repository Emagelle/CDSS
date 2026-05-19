@echo off
echo ===================================
echo 智能CDSS系统 - DEMO启动脚本
echo ===================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到Python，请先安装Python 3.8+
    pause
    exit /b 1
)

echo [1/4] 检查Python版本...
python --version

echo.
echo [2/4] 安装依赖包...
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

echo.
echo [3/4] 检查配置...
if not exist "config\.env" (
    echo 首次运行，创建配置文件...
    copy "config\.env.example" "config\.env"
    echo 请编辑 config\.env 文件配置系统参数
)

echo.
echo [4/4] 启动Web服务器...
echo.
echo ===================================
echo DEMO系统即将启动...
echo.
echo 提示: 首次运行将自动安装依赖
echo.
echo 访问地址: http://localhost:5000
echo 按 Ctrl+C 停止服务器
echo ===================================
echo.

cd src
python main_demo.py

pause
