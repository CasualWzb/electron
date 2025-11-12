from time import sleep
from datetime import datetime
from pywinauto import Application, findwindows
from sendEmail import send_text_email
from pywinauto.keyboard import send_keys
from config import MAIN_WINDOW_CLASS
def input_date(element, date_text):
    """输入日期到时间选择器"""
    try:
        element.click_input()
        sleep(0.5)
        # 分解日期
        year, month, day = date_text.split('-')
        # 确保年份是4位数
        if len(year) != 4:
            raise ValueError("年份必须是4位数")
        # 输入年份
        send_keys('{LEFT}')
        send_keys('{LEFT}')
        send_keys(year)
        print(f"输入年份: {year}")
        sleep(0.5)
        # 输入月份
        send_keys('{RIGHT}')
        month = str(int(month))  # 移除前导零
        send_keys(month)
        print(f"输入月份: {month}")
        sleep(0.5)
        # 输入日期
        send_keys('{RIGHT}')
        day = str(int(day))  # 移除前导零
        send_keys(day)
        print(f"输入日期: {day}")
        sleep(0.5)
        # 按回车确认
        send_keys('{ENTER}')
        print(f"成功输入日期: {year}-{month}-{day}")
    except Exception as e:
        print(f"输入日期时出错: {str(e)}")

def find_element_by_auto_id(ctrl, target, key_type='auto_id', path=None):
    # 打印当前控件子元素数量
    try:
        child_count = len(ctrl.children())
    except Exception as e:
        print(f"获取子元素数量时出错: {e}")
    # 递归查找auto_id或name为target的控件，并打印路径
    if path is None:
        path = []
    try:
        if hasattr(ctrl, 'element_info'):
            if key_type == 'auto_id' and ctrl.element_info.automation_id == target:
                print(f"找到元素 {target}，路径为: {path}")
                return ctrl
            elif key_type == 'name' and ctrl.element_info.name == target:
                print(f"找到元素 {target}，路径为: {path}")
                return ctrl
            elif key_type == 'class_name' and ctrl.element_info.class_name == target:
                print(f"找到元素 {target}，路径为: {path}")
                return ctrl
        for idx, child in enumerate(ctrl.children()):
            result = find_element_by_auto_id(child, target, key_type, path + [idx])
            if result:
                return result
    except Exception as e:
        pass
    return None

def get_by_path(ctrl, path):
    for idx in path:
        ctrl = ctrl.children()[idx]
    return ctrl

def handle_popup_dialog(self, dialog_title="操作提示", timeout=5, auto_close=True):
    """
    统一的弹窗处理方法
    Args:
        dialog_title: 弹窗标题，可以是字符串或字符串列表
        timeout: 等待超时时间（秒）
        auto_close: 是否自动关闭弹窗
    Returns:
        tuple: (是否找到弹窗, 弹窗文本内容, 匹配的标题)
    """
    import time
    
    # 将 dialog_title 统一转换为列表
    if isinstance(dialog_title, str):
        dialog_titles = [dialog_title]
    elif isinstance(dialog_title, list):
        dialog_titles = dialog_title
    else:
        dialog_titles = [str(dialog_title)]
    
    def wait_for_popup_recursive(start_time, max_timeout, check_interval=0.5):
        """
        递归等待弹窗出现
        Args:
            start_time: 开始等待的时间戳
            max_timeout: 最大等待时间（秒）
            check_interval: 检查间隔（秒）
        Returns:
            tuple: (popup对象或None, 匹配的标题或None)
        """
        # 检查是否超时
        if time.time() - start_time > max_timeout:
            print(f"等待弹窗超时: {max_timeout}秒，查找标题: {dialog_titles}")
            return None, None
        
        # 遍历所有可能的弹窗标题
        for title in dialog_titles:
            # 方法1: 在当前窗口查找
            popup = find_element_by_auto_id(self.dlg, title, "name")
            
            # 方法2: 在所有窗口中查找
            if popup is None:
                try:
                    for win in self.app.windows():
                        if win.element_info.name == title:
                            popup = win
                            break
                except:
                    pass
            
            if popup:
                print(f"找到弹窗: {title}")
                return popup, title
        
        # 所有标题都没找到，短暂等待后递归调用
        sleep(check_interval)
        return wait_for_popup_recursive(start_time, max_timeout, check_interval)
    
    try:
        input_log(f"开始递归查找弹窗: {dialog_titles}")
        start_time = time.time()
        
        # 使用递归函数等待弹窗出现
        popup, matched_title = wait_for_popup_recursive(start_time, timeout)
        
        if popup and matched_title:
            popup.set_focus()
            # 获取弹窗文本内容
            text_content = ""
            try:
                text_element = find_element_by_auto_id(popup, '65535', 'auto_id')
                if text_element:
                    text_content = text_element.window_text()
            except:
                # 备用方法获取文本
                text_content = popup.window_text()
            input_log(f"检测到弹窗: {matched_title}, 内容: {text_content}")
            
            if auto_close:
                # 尝试点击确定按钮
                try:
                    confirm_btn = find_element_by_auto_id(popup, '确定', 'name')
                    if confirm_btn:
                        confirm_btn.click_input()
                    else:
                        # 备用方法：按回车键
                        send_keys('{ENTER}')
                except:
                    send_keys('{ENTER}')
                
                input_log(f"已关闭弹窗: {matched_title}")
            
            return True, text_content, matched_title
        else:
            return False, "", None
            
    except Exception as e:
        input_log(f"处理弹窗时出错: {str(e)}")
        return False, "", None

def aleart_handle(self, sleeptime=5, dialog_title="操作提示"):
    """保持向后兼容的弹窗处理方法"""
    found, text_content, matched_title = handle_popup_dialog(
        self,
        [dialog_title, "操作提示"] if dialog_title != "操作提示" else dialog_title,
        timeout=sleeptime,
        auto_close=True
    )
    if found:
        error_aleart_opt(self, text_content)
        return text_content
    else:
        return False

def click_confirmOrCancel(self):
    try:
        windows = self.app.windows()
        print(f"当前所有窗口数量：{len(windows)}")
        for idx, win in enumerate(windows):
            if win.window_text() == '操作提示':
                 win.set_focus()
                 cancel_btn = find_element_by_auto_id(win, '取消', 'name')
                 if cancel_btn is None:
                    # 按Esc键
                    send_keys('{ESC}')
                    # 关闭回执单窗口
                    close_receipt_window(self)
                   
                 else:
                    cancel_btn.click_input()
                    # 关闭回执单窗口
                    close_receipt_window(self)
    except Exception as e:
        print(f"获取窗口列表时出错: {e}")
def close_receipt_window(self):
    sleep(10)
    """
    关闭回执单窗口（如存在）。
    """
    try:
        windows = self.app.windows()
        for win in windows:
            print(win.window_text())
            # 回执单窗口通常标题包含"回执单"
            if "回执单" in win.window_text():
                print(f"检测到回执单窗口: {win.window_text()}")
                input_log(f"检测到回执单窗口: {win.window_text()}")
                win.set_focus()
                # 点击关闭按钮
                find_element_by_auto_id(win, '关闭', 'name').click_input()
                # get_by_path(self.dlg, [1,3]).click_input()
                print("已点击回执单窗口的关闭按钮")
                input_log('已点击回执单窗口的关闭按钮')
                return True
        print("未检测到回执单窗口")
        return False
    except Exception as e:
        print(f"关闭回执单窗口时出错: {e}")
        input_log(f"关闭回执单窗口时出错: {e}")
        return False

def activate_tax_window(self, window_name="FrmMain"):
    print("激活税务软件窗口")
    # 打印所有窗口标题
    # for win in self.app.windows():
    #     print("窗口标题:", win.window_text())
    try:
        hwnds = findwindows.find_windows(class_name=MAIN_WINDOW_CLASS)
        if hwnds:
            main_hwnds = ''
            for item in hwnds:
                temp_app = Application(backend="uia").connect(handle=item)
                temp_dlg = temp_app.window(handle=item)
                if temp_dlg.element_info.automation_id == window_name:
                # if temp_dlg.element_info.automation_id == 'FrmLogin':
                    main_hwnds = item
            self.app = Application(backend="uia").connect(handle=main_hwnds)
            self.dlg = self.app.window(handle=main_hwnds)
            self.dlg.set_focus()
            print("窗口已激活")
            return True
        else:
            print("未找到目标窗口")
            return False
    except Exception as e:
        print(f"激活窗口时出错: {str(e)}")
        return False

def input_log(text, filename="log.txt"):
    print(text)
    try:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(filename, "a", encoding="utf-8") as f:
            f.write(f"{now} {text}\n")
    except Exception as e:
        print(f"写入日志时出错: {str(e)}")


def error_aleart_opt(self, text):
    print(text)
    if "未登录或会话已超时" in text:
        input_log("检测到未登录或会话已超时，尝试重新登录")
        relogin(self, text)
    if "解析返回对象失败" in text:
        input_log("解析返回对象失败, 30分钟后重启")
        objectFail()

# 有问题
def objectFail():
    input_log('objectFail')
    config = get_file_content('retry_count.txt')
    retry_count = config.get('retry_count', 15)
    input_log(f'当前重试次数: {retry_count}')
    
    if retry_count > 0:
        input_log('解析返回对象失败，等待30分钟后重新启动')
        new_retry_count = retry_count - 1
        config['retry_count'] = new_retry_count
        save_file_content('retry_count.txt', config)  # 持久化保存重试次数
        sleep(30 * 60)  # 30分钟
        os.system("shutdown /r /t 0")
    else:
        send_email('guanzuoyin@yunupay.com', '税务软件解析返回对象失败', f'解析返回对象失败，已重试3次，请人工介入')

def relogin(self, text):
    input_log(f"开始重新登录")
    # 查询当前是否有弹窗，有的话关闭所有弹窗
    try:
        # 海关已核验弹窗关闭按钮
        get_by_path(self.dlg, [0,2,7]).click_input()
        input_log(f"关闭海关弹窗成功")
    except Exception as e:
         input_log(f"关闭海关弹窗错误")
    activate_tax_window(self)
    head2 = self.dlg.child_window(auto_id="PanlHead2")
    head2.child_window(auto_id="LblExitSystem").click_input()
    self.dlg.child_window(title="确定").click_input()
    sleep(3)
    from main import Main
    try:
        Main().main()
        input_log(f"重新登录成功")
    except Exception as e:
        input_log(f"重新登录失败: {str(e)}")
        send_text_email(
            smtp_server='smtp.qq.com',
            port=465,
            sender_email='1013620102@qq.com',
            sender_password='cgczrhddrfcvbeba',
            receiver_email='guanzuoyin@yunupay.com',
            subject='登录失败通知',
            body=f"重新登录失败: {str(e)}"
        )

def get_file_content(file_name):
    """从文件读取配置数据（字典格式）"""
    try:
        retry_file = os.path.join(os.path.dirname(__file__), file_name)
        with open(retry_file, 'r', encoding='utf-8') as f:
            content = f.read().strip()
            if content:
                import json
                return json.loads(content)
            else:
                # 如果文件为空，返回默认配置
                return get_default_config()
    except Exception as e:
        input_log(f'获取文件内容失败: {str(e)}')
        return get_default_config()

def get_default_config():
    """获取默认配置"""
    from datetime import datetime
    return {
        "retry_count": 15,
        "last_update_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

def save_file_content(file_name, content):
    """保存配置数据到文件（字典格式）"""
    try:
        retry_file = os.path.join(os.path.dirname(__file__), file_name)
        import json
        with open(retry_file, 'w', encoding='utf-8') as f:
            json.dump(content, f, ensure_ascii=False, indent=2)
    except Exception as e:
        input_log(f'保存文件内容失败: {str(e)}')

# ===== 截图相关工具函数（新增） =====

def get_largest_document(self):
    """在当前窗口中查找面积最大的 Document 控件。"""
    try:
        docs = self.dlg.descendants(control_type="Document")
        if not docs:
            return None
        def area(ctrl):
            r = ctrl.rectangle()
            return max(0, r.width() * r.height())
        doc = max(docs, key=area)
        r = doc.rectangle()
        input_log(f"选用最大Document: bbox=({r.left},{r.top},{r.right},{r.bottom}) area={r.width()*r.height()}")
        return doc.wrapper_object()
    except Exception as e:
        input_log(f"查找最大Document失败: {e}")
        return None


def screenshot_document_screen(self, path: str | None = None, margin: int = 0) -> str | None:
    """基于屏幕坐标对 Document 可视区域截图（Pillow ImageGrab）。
    可捕获GPU合成层/覆盖层中的内容。
    """
    try:
        # 优先选择面积最大的 Document
        doc = get_largest_document(self)
        if doc is None:
            doc = self.dlg.child_window(control_type="Document").wrapper_object()
        r = doc.rectangle()
        left, top, right, bottom = r.left, r.top, r.right, r.bottom
        left = max(0, left - margin)
        top = max(0, top - margin)
        right = right + margin
        bottom = bottom + margin
        from PIL import ImageGrab
        img = ImageGrab.grab(bbox=(left, top, right, bottom))
        if path is None:
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            path = f"screenshots/document_screen_{ts}.png"
        img.save(path)
        input_log(f"已保存Document屏幕截图: {path} bbox=({left},{top},{right},{bottom})")
        return path
    except Exception as e:
        input_log(f"Document屏幕截图失败(ImageGrab): {e}")
        return None


def screenshot_document_screen_mss(self, path: str | None = None, margin: int = 0) -> str | None:
    """使用 mss 对 Document 可视区域进行屏幕级截图（优先推荐）。
    对叠加层/硬件加速渲染兼容更好。
    """
    try:
        import mss
        import mss.tools
        # 优先选择面积最大的 Document
        doc = get_largest_document(self)
        if doc is None:
            doc = self.dlg.child_window(control_type="Document").wrapper_object()
        r = doc.rectangle()
        left, top, right, bottom = r.left, r.top, r.right, r.bottom
        left = max(0, int(left - margin))
        top = max(0, int(top - margin))
        width = int(right - left + margin)
        height = int(bottom - top + margin)
        with mss.mss() as sct:
            monitor = {"left": left, "top": top, "width": width, "height": height}
            img = sct.grab(monitor)
            if path is None:
                ts = datetime.now().strftime("%Y%m%d_%H%M%S")
                path = f"document_screen_{ts}.png"
            mss.tools.to_png(img.rgb, img.size, output=path)
            input_log(f"已保存Document屏幕截图(mss): {path} bbox=({left},{top},{left+width},{top+height})")
            return path
    except Exception as e:
        input_log(f"Document屏幕截图失败(mss): {e}")
        return None


def screenshot_el_dialog(self, save_path: str | None = None) -> tuple[str | None, str | None]:
    """截取内嵌网页中的 el-dialog（对话框）区域。
    步骤：
    1) 先对 Document 做屏幕级截图（mss优先，失败回退到 ImageGrab）。
    2) 用 OpenCV 在截图中检测中心的大面积白色矩形作为对话框区域并裁剪保存。
    3) 若 OpenCV 不可用或识别失败，则用 Pillow 做中心区域的启发式裁剪回退。
    返回 (el_dialog路径, Document屏幕截图路径)，失败返回 (None, None)。
    """
    # 先拿到一张屏幕级截图
    tmp_path = screenshot_document_screen_mss(self, path=None, margin=8)
    if not tmp_path:
        tmp_path = screenshot_document_screen(self, path=None)
    if not tmp_path:
        input_log("无法获得Document屏幕截图，el-dialog截取失败")
        return (None, None)
    # 用 OpenCV 检测并裁剪
    try:
        import cv2
        import numpy as np
        img = cv2.imread(tmp_path)
        if img is None:
            raise RuntimeError("cv2.imread失败")
        h, w = img.shape[:2]
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        # 阈值分割白色区域（对话框通常是白底）
        _, th = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY)
        kernel = np.ones((5, 5), np.uint8)
        th = cv2.morphologyEx(th, cv2.MORPH_CLOSE, kernel, iterations=2)
        contours, _ = cv2.findContours(th, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cx, cy = w // 2, h // 2
        best = None
        best_score = -1
        total_area = w * h
        for cnt in contours:
            x, y, ww, hh = cv2.boundingRect(cnt)
            area = ww * hh
            if area < total_area * 0.05:  # 过滤太小的区域
                continue
            # 纵横比约束（对话框通常不是极端细长）
            ar = ww / max(1, hh)
            if ar < 0.4 or ar > 3.0:
                continue
            # 越靠近中心、面积越大越好
            rect_cx = x + ww // 2
            rect_cy = y + hh // 2
            dist = abs(rect_cx - cx) / w + abs(rect_cy - cy) / h
            score = area - dist * total_area
            if score > best_score:
                best_score = score
                best = (x, y, ww, hh)
        if best:
            x, y, ww, hh = best
            crop = img[y:y + hh, x:x + ww]
            if save_path is None:
                save_path = f"screenshots/el_dialog_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            import cv2 as cv2_alias
            cv2_alias.imwrite(save_path, crop)
            input_log(f"已保存el-dialog截图: {save_path} from {tmp_path} rect=({x},{y},{ww},{hh})")
            return (save_path, tmp_path)
        else:
            raise RuntimeError("未检测到符合条件的对话框区域")
    except Exception as e:
        input_log(f"OpenCV检测el-dialog失败，回退中心裁剪: {e}")
        # Pillow 回退：对中心区域进行启发式裁剪
        try:
            from PIL import Image
            img = Image.open(tmp_path)
            W, H = img.size
            # 以中心区域为 el-dialog，大致 60% 宽、50% 高，并向上偏移一些以包含标题
            cw = int(W * 0.6)
            ch = int(H * 0.5)
            left = max(0, (W - cw) // 2)
            top = max(0, int(H * 0.2))
            right = min(W, left + cw)
            bottom = min(H, top + ch)
            if save_path is None:
                save_path = f"screenshots/el_dialog_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            img.crop((left, top, right, bottom)).save(save_path)
            input_log(f"已保存el-dialog中心裁剪: {save_path} bbox=({left},{top},{right},{bottom}) from {tmp_path}")
            return (save_path, tmp_path)
        except Exception as e2:
            input_log(f"Pillow中心裁剪失败: {e2}")
            return (None, tmp_path)
