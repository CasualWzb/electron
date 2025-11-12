import os
from time import sleep
from tool import activate_tax_window, input_log, aleart_handle

def login(self, username, password, pin):
    """登录税务软件（pywinauto版）"""
    try:
        input_log("开始登录")
        # 选择RadioButton2
        radio_button = self.dlg.child_window(auto_id="RadioButton2", control_type="RadioButton")
        radio_button.click_input()
        # 输入用户名
        username_input = self.dlg.child_window(auto_id="TxtName")
        username_input.set_edit_text(username)
        input_log("已输入用户名")

        # 输入密码
        password_input = self.dlg.child_window(auto_id="TxtMm")
        password_input.set_edit_text(password)
        input_log("已输入密码")

        # 输入PIN码
        pin_input = self.dlg.child_window(auto_id="TxtPinCode")
        pin_input.set_edit_text(pin)
        input_log("已输入PIN码")
        # 点击登录按钮
        login_click(self)
        loging = True
        while loging:
            for idx, win in enumerate(self.app.windows()):
                if win.element_info.automation_id == 'FrmMain':
                    input_log('登录完成')
                    loging = False
                    activate_tax_window(self)
                    self.dlg.child_window(auto_id="PicShouYe").click_input()
            aleart_content = aleart_handle(self)
            if aleart_content  != False:
                handle_warning_dialog(self, aleart_content)
                loging = False
            sleep(1)
            print('登录中')

    except Exception as e:
        print(f"登录时出错: {str(e)}")
        raise

def login_click(self):
    """点击登录按钮（pywinauto版）"""
    try:
        login_button = self.dlg.child_window(auto_id="BtnLogin", control_type="Button")
        login_button.click_input()
        print("已点击登录按钮")
        # 等待加载状态LblStatus出现
        self.dlg.child_window(auto_id="LblStatus")
        # 可加等待逻辑
        print("加载状态出现")
    except Exception as e:
        print(f"点击登录按钮时出错: {str(e)}")
        raise
# 登录错误弹窗处理
def handle_warning_dialog(self, aleart_content):
    input_log('登录中发现错误弹窗')
    if "您的密码过于简单" in aleart_content:
        input_log('密码过于简单5秒后重新登录')
        sleep(5)
        login(self, 'ADMIN', '123456', '66666666')

    # aleart_text = find_element_by_auto_id(self.dlg, "65535", "auto_id").window_text()
    # if "您的密码过于简单" in aleart_text:
    #     self.child_window(title="确定", control_type="Button").click_input()
        