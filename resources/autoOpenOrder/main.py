from time import sleep
from pywinauto import Application, findwindows, Desktop
from login.loginHandler import login
# from login.codeLoginHandler import login
from tool import activate_tax_window, find_element_by_auto_id, aleart_handle,input_log
from applyOrder import apply_order, save_pdf, print_pdf, goods_info
from config import AGENT_SOFTWARE_PATH, USERNAME, PASSWORD, PIN_CODE
import sys
import json
import subprocess

voucherId = None
orderJson = None

class Main():
    def __init__(self):
        self.app = None
        self.dlg = None
    
    def is_tax_running(self):
        try:
            output = subprocess.check_output('tasklist', shell=True).decode('gbk')
            return 'ProjectLjts_Ddsd.exe' in output
        except Exception as e:
            print(f"检查进程时出错: {str(e)}")
            return False
    
    def open_tax_window(self):
        exe_path = AGENT_SOFTWARE_PATH
        if self.is_tax_running():
            print("税务软件已经在运行，尝试激活窗口...")
            if not activate_tax_window(self):
                print("无法激活窗口")
                return
        else:
            print("税务软件未运行，准备启动...")
            try:
                self.app = Application(backend="uia").start(exe_path)
                self.dlg = self.app.top_window()
                self.dlg.wait('visible', timeout=30)
                self.dlg.set_focus()
                login(self, USERNAME, PASSWORD, PIN_CODE)
                print("税务软件已成功启动")
            except Exception as e:
                print(f"启动税务软件时出错: {str(e)}")
                return
    def check_login_status(self):
        find_element_by_auto_id(self.dlg, "PicChaXunTongJi").click_input()
        return True
        """校验登录是否过期，点击 AutomationId 为 PicChaXunTongJi 的控件"""
        try:
            find_element_by_auto_id(self.dlg, "PicChaXunTongJi").click_input()
            find_element_by_auto_id(self.dlg, "BtSearch").click_input()
            aleart_content = aleart_handle(self, 1)
            if isinstance(aleart_content, str) and "会话已超时" in aleart_content:
                print("登录已过期，需重新登录")
                return False
            else:
                print("登录状态正常")
                return True
        except Exception as e:
            print(f"校验登录状态时出错: {str(e)}")
            return False
    def main(self):
        global voucherId  
        global orderJson
        # print(json.dumps({"voucherNo":  '', "status": '0',"voucherId": ''}))
        # return 
        self.open_tax_window()
        # aleart_content = aleart_handle(self)
        
        # save_pdf(self, '', '')
        # print_pdf(self, r"C:\Users\yunu\Desktop\autoPdf\退税申请单_20251030_162526.pdf")
        # return
        if self.check_login_status():
            # 完成申请单录入与打印预览
            orderJson = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}
            # orderJson = json.loads('{"passPort":{"idType":"PASSPORT","firstName":"SARANCHULUUN","lastName":"OTGON","idNo":"PD0000386","nationality":"MNG"},"invoices":[{"invoiceId":"1169795402174566400","invoiceNo":"12321313123123123123","detailArr":[{"detailName":"*服装*服装","detailQuantity":"1","detailPrice":"981.42"},{"detailName":"*服装*服装","detailQuantity":"1","detailPrice":"849.56"},{"detailName":"*服装*服装","detailQuantity":"1","detailPrice":"1167.26"}]}],"userInfo":{"entryDate":"2025-10-12","contact":"123123123123","email":"123123@qq.com"}}')
            # orderJson = json.loads('{"passPort":{"idType":"PASSPORT","firstName":"SARANCHULUUN","lastName":"OTGON","idNo":"PD0000386","nationality":"MNG"},"invoices":[{"invoiceId":"1169795402174566400","invoiceNo":"12321313123123123123","detailArr":[{"detailName":"*服装*服装","detailQuantity":"1","discountedAmount":"981.42"}]}],"userInfo":{"entryDate":"2025-10-30","contact":"123123123123","email":"123123@qq.com"}}')
       
            input_log(f"params: {orderJson}")
            # 从params中获取idNo
            voucherId = orderJson.get('voucherId', '')
            input_log(f"voucherId: {voucherId}")
            apply_order(self, orderJson, voucherId)

if __name__ == "__main__":
    main = Main()
    status = 'success'
    try:
        main.main()
        print("程序执行完成")
    except Exception as e:
        print(f"程序运行出错: {str(e)}")
        print(json.dumps({"voucherNo":  '', "status": '0',"voucherId": voucherId, "orderJson": orderJson}))
        hwnds = findwindows.find_windows(class_name='Chrome_WidgetWin_1')
        # 激活所有找到的税务窗口句柄
        for hwnd in hwnds:
            try:
                Desktop(backend="uia").window(handle=hwnd).set_focus()
            except Exception as e:
                print(f"激活窗口句柄 {hwnd} 失败: {str(e)}")

 
