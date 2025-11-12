import sys
from playwright.sync_api import sync_playwright, TimeoutError
import re


def get_sms_code() -> str | None:
    """获取短信验证码，返回验证码字符串或 None。"""
    try:
        with sync_playwright() as p:
            # 如需无头运行可改为 headless=True
            browser = p.chromium.launch(headless=False)
            context = browser.new_context()
            page = context.new_page()

            # 打开路由器或短信平台页面
            page.goto("http://192.168.8.1/#/login", wait_until="domcontentloaded")

            # 登录
            page.wait_for_selector("#login_password", timeout=10000)
            page.fill("#login_password", '12345678')
            page.click("#login_btn")
            page.wait_for_timeout(2000)

            # 进入工具菜单并等待短信列表渲染
            page.click("#first_menu_tools")
            page.wait_for_selector("#sms_allSmsTableList", timeout=15000)

            # 读取短信文本
            sms_content = page.locator("#sms_allSmsTableList").inner_text()
            sms_lines = [line.strip() for line in sms_content.splitlines() if line.strip()]

            # 提取验证码：匹配“验证码：123456”或“验证码是：123456”等常见格式
            for sms in sms_lines:
                match = re.search(r"验证码[：: ]?(?:是[：: ]?)?(\d+)", sms)
                if match:
                    code = match.group(1)
                    print("提取到验证码：", code)
                    return code
            print("未找到验证码")
            return None
    except TimeoutError as te:
        print(f"获取短信验证码超时: {te}")
        return None
    except Exception as e:
        print(f"获取短信验证码时出错: {e}")
        return None


def search_baidu(query: str = "123456") -> None:
    """使用 Playwright 打开百度并搜索指定关键词。"""
    print(f"启动浏览器，准备搜索：{query}")
    with sync_playwright() as p:
        # 使用内置 Chromium 浏览器；如果需要使用 Edge，可改为 channel="msedge"
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()

        # 打开百度首页并等待加载
        # 等待直到 DOMContentLoaded 事件触发（即初始 HTML 文档加载完成，不等待图片、样式等外部资源）
        page.goto("http://192.168.8.1/#/login", wait_until="domcontentloaded")
        
        # 输入登录密码
        page.wait_for_selector("#login_password", timeout=10000)
        page.fill("#login_password", '12345678')
        # 点击登录按钮
        page.click("#login_btn")
        page.wait_for_timeout(2000)
        # if page.locator('#popDialog_close_btn').count() > 0:
        #     page.click('#popDialog_close_btn')
        page.click("#first_menu_tools")
        # 等待页面加载完成，确保 sms_allSmsTableList 表格已渲染
        page.wait_for_selector("#sms_allSmsTableList", timeout=15000)
        # 获取表格内所有文本内容
        sms_content = page.locator("#sms_allSmsTableList").inner_text()
        # 将短信内容按行拆分，每一行视为一条短信
        sms_lines = [line.strip() for line in sms_content.splitlines() if line.strip()]
        for sms in sms_lines:
            if sms.startswith("123660"):
                    print("处理短信：", sms)
                    # 可在此提取验证码等后续逻辑
                    match = re.search(r"验证码是：(\d+)", sms)
                    if match:
                        code = match.group(1)
                        print("提取到验证码：", code)
                    break
        else:
            print("未找到验证码")


if __name__ == "__main__":
    # 兼容现有命令行入口；优先尝试获取验证码
    code = get_sms_code()
    if code:
        print(f"验证码：{code}")
    else:
        # 回退到原有示例逻辑
        q = "123456"
        if len(sys.argv) > 1:
            q = sys.argv[1]
        # 为了兼容，保留原函数调用
        # search_baidu(q)
        print("未获取到验证码，示例函数已跳过")