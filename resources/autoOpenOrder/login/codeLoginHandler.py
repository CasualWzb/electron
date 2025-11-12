from time import sleep
from tool import activate_tax_window, find_element_by_auto_id, input_log
from tool import screenshot_el_dialog
# 新增：使用 OpenCV 读取 el-dialog 截图，并用 discriminate 计算拖动距离
import cv2 as cv
from .discriminate import get_pos
from .getCode import get_sms_code
from pywinauto.keyboard import send_keys
import os
import glob

def login(self, username, password, pin):
    """登录税务软件（pywinauto版）"""
    try:
        input_log("开始登录")

        # 输入用户名
        username_input = self.dlg.child_window(auto_id="TxtName")
        username_input.set_edit_text(username)
        input_log("已输入用户名")

        # 输入密码
        password_input = self.dlg.child_window(auto_id="TxtMm")
        password_input.set_edit_text(password)
        input_log("已输入密码")

        # 选择RadioButton1
        radio_button = self.dlg.child_window(auto_id="RadioButton1", control_type="RadioButton")
        radio_button.click_input()
        input_log("已点击RadioButton1")

        # 点击登录按钮
        login_click(self)
        # AutomationId	FrmWebViewKX
        sleep(3)
        print('开始查找元素')
        # 切换至窗口FrmWebViewKX
        activate_tax_window(self ,"FrmWebViewKX")
        # 打印当前窗口的autoid
        print("当前窗口的AutoId:", self.dlg.automation_id())
        sleep(1)
        doc = self.dlg.child_window(control_type="Document").wrapper_object()
        credit_code_input = find_element_by_auto_id(doc, "统一社会信用代码/纳税人识别号", 'name')
        # credit_code_input.set_edit_text("912101033408592259")
        credit_code_input.set_edit_text("123456")
        id_mobile_input = find_element_by_auto_id(doc, "居民身份证号码/手机号码/用户名", 'name')
        # id_mobile_input.set_edit_text("13644990566")
        id_mobile_input.set_edit_text("123456")
        user_password_input = find_element_by_auto_id(doc, "个人用户密码", 'name')
        # user_password_input.set_edit_text("yunu123456")
        user_password_input.set_edit_text("123456")
        login_button = find_element_by_auto_id(doc, "登录", 'name')
        login_button.click_input()
        sleep(1)
        
        # 记录待清理的临时文件路径与模式（统一在登录成功后删除）
        deferred_cleanup_paths = []
        deferred_overlay_patterns = []
        
        # 然后尝试截取 el-dialog，并用 discriminate 计算滑动距离（带重试，拖动后判断是否消失）
        max_attempts = 5
        attempt = 0
        while attempt < max_attempts:
            el_path, doc_path = screenshot_el_dialog(self, save_path=None)
            print('el-dialog 截图路径:', el_path, 'document 截图路径:', doc_path)
            if doc_path:
                deferred_cleanup_paths.append(doc_path)
            if el_path:
                base = os.path.splitext(el_path)[0]
                deferred_cleanup_paths.append(el_path)
                deferred_overlay_patterns.append(base + "_overlay_*")
            if not el_path:
                print("未获取到 el-dialog 截图，视为失败，关闭并重新唤起")
                try:
                    send_keys('{ESC}')
                except Exception as e:
                    print(f"发送 ESC 关闭滑块失败: {e}")
                sleep(0.8)
                try:
                    login_button.click_input()
                    print("已点击登录以重新唤起滑块验证")
                except Exception as e:
                    print(f"重新唤起滑块验证失败，尝试重新定位登录按钮: {e}")
                    try:
                        login_button = find_element_by_auto_id(doc, "登录", 'name')
                        login_button.click_input()
                    except Exception as e2:
                        print(f"重新定位登录按钮失败: {e2}")
                attempt += 1
                continue

            img = cv.imread(el_path)
            if img is None:
                print("el-dialog 图像读取失败，视为失败，关闭并重新唤起")
                try:
                    send_keys('{ESC}')
                except Exception as e:
                    print(f"发送 ESC 关闭滑块失败: {e}")
                sleep(0.8)
                try:
                    login_button.click_input()
                    print("已点击登录以重新唤起滑块验证")
                except Exception as e:
                    print(f"重新唤起滑块验证失败，尝试重新定位登录按钮: {e}")
                    try:
                        login_button = find_element_by_auto_id(doc, "登录", 'name')
                        login_button.click_input()
                    except Exception as e2:
                        print(f"重新定位登录按钮失败: {e2}")
                attempt += 1
                continue

            x = get_pos(img)
            if x is None:
                # 若无法识别距离，仍尝试默认拖动距离，由拖动后是否消失来判定成功
                x = 200
                print("未识别到拖动距离，使用默认拖动距离 x=200 继续校验")
            else:
                x = int(x) + 5
            print(f"discriminate.get_pos 返回 x = {x}")

            slider = find_element_by_auto_id(doc, "slide-verify-slider-mask-item", 'class_name')
            if not slider:
                print("未找到滑块控件，尝试重新唤起")
                try:
                    login_button.click_input()
                except Exception as e:
                    print(f"点击登录唤起滑块失败: {e}")
                attempt += 1
                continue

            # 点击并按识别结果向右滑动 x 像素（绝对坐标）
            slider.click_input()
            drag_x = slider.rectangle().left + max(1, int(x))
            drag_y = slider.rectangle().top + slider.rectangle().height() // 2
            slider.drag_mouse_input(dst=(drag_x, drag_y), absolute=True)
            sleep(1)

            # 关键判定：拖动后若滑块元素仍存在则视为失败（弹窗/图片未消失）
            still_there = find_element_by_auto_id(doc, "slide-verify-slider-mask-item", 'class_name')
            if still_there:
                print("滑块拖动后仍存在，视为失败，关闭并重新唤起进行校验")
                try:
                    send_keys('{ESC}')
                except Exception as e:
                    print(f"发送 ESC 关闭滑块失败: {e}")
                sleep(0.8)
                try:
                    login_button.click_input()
                    print("已点击登录以重新唤起滑块验证")
                except Exception as e:
                    print(f"重新唤起滑块验证失败，尝试重新定位登录按钮: {e}")
                    try:
                        login_button = find_element_by_auto_id(doc, "登录", 'name')
                        login_button.click_input()
                    except Exception as e2:
                        print(f"重新定位登录按钮失败: {e2}")
                attempt += 1
                continue
            else:
                print("滑块拖动后弹窗消失，校验通过，退出重试循环")
                break

        if attempt >= max_attempts:
            print("滑块校验连续失败，建议检查截图与识别参数或增大默认拖动距离")
        else:
            # 滑块操作成功删除截图
            try:
                for p in set(deferred_cleanup_paths):
                    if p and os.path.exists(p):
                        os.remove(p)
                        print(f"已统一删除滑块截图: {p}")
                for pat in set(deferred_overlay_patterns):
                    for fp in glob.glob(pat):
                        try:
                            os.remove(fp)
                            print(f"已统一删除识别产物: {fp}")
                        except Exception as de:
                            print(f"删除识别产物失败: {de}")
            except Exception as e:
                print(f"统一清理截图失败: {e}")

        # sleep(1)
        # root_web_area = self.dlg.child_window(auto_id="RootWebArea").wrapper_object()
        # sleep(1)
        # find_element_by_auto_id(root_web_area, "短信验证", 'name').click_input()
        # subDoc = self.dlg.child_window(control_type="Document").wrapper_object()
        # 点击“获取验证码”后自动从短信平台获取验证码并填入
        # find_element_by_auto_id(subDoc, "获取验证码", 'name').click_input()
        # sms_code = get_sms_code()
        # if sms_code:
        #     print(f"自动填入短信验证码: {sms_code}")
        #     code_input = find_element_by_auto_id(subDoc, "请输入短信验证码", 'name')
        #     code_input.set_edit_text(sms_code)
        #     find_element_by_auto_id(subDoc, "登录", 'name').click_input()
        #     find_element_by_auto_id(subDoc, "确认", 'name').click_input()
        # else:
        #     print("未获取到短信验证码，跳过自动填充")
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
def handle_warning_dialog(self, aleart):
    input_log('登录中发现错误弹窗')
    find_element_by_auto_id(aleart, "确定", "name").click_input()
    sleep(300)
    login(self, 'ADMIN', '123456', '66666666')
    # aleart_text = find_element_by_auto_id(self.dlg, "65535", "auto_id").window_text()
    # if "您的密码过于简单" in aleart_text:
    #     self.child_window(title="确定", control_type="Button").click_input()
        