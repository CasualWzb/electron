@echo off
echo 启动税务退款自动化程序...
echo.
cd /d "%~dp0"
if exist "dist\TaxRefundAutoOrder.exe" (
    echo 运行程序: TaxRefundAutoOrder.exe
    "dist\TaxRefundAutoOrder.exe"
) else (
    echo 错误: 找不到 TaxRefundAutoOrder.exe 文件
    echo 请确保程序已正确打包
)
echo.
echo 程序已结束，按任意键退出...
pause >nul