from pydoc import classname
from sendEmail import send_email
from tool import aleart_handle, find_element_by_auto_id, activate_tax_window, input_log
import os
from config import DESKTOP_PATH
from pywinauto import timings, findwindows, Desktop
from datetime import datetime
from time import sleep
from pywinauto.keyboard import send_keys
import subprocess
import json
import re

def goods_info(self, index, goodsInfo):

    """录入一行商品信息到 DataGridView1"""
    gridView = self.dlg.child_window(auto_id="DataGridView1")
    row_name = gridView.child_window(title=f"行 {index}")

    # 商品类别
    # category = row_name.child_window(title=f"商品类别 行 {index}, 未排序。")
    # category.click_input(coords=(category.rectangle().width() - 5, 10))
    # category.children()[0].select(goodsInfo['category'])

    # 税率
    # shuilv = row_name.child_window(title=f"税率编辑 行 {index}, 未排序。")
    # shuilv.click_input(coords=(shuilv.rectangle().width() - 5, 10))
    # shuilv.children()[0].select(goodsInfo['tax_rate'])

    # 其它字段
    row_name.child_window(title=f"购物发票号码 行 {index}, 未排序。").double_click_input()
    row_name.child_window(title=f"购物发票号码 行 {index}, 未排序。").set_edit_text(goodsInfo['invoice_no'])
    # row_name.child_window(title=f"购物发票号码 行 {index}, 未排序。").set_edit_text('25217200000000230837')
    
    
    # row_name.child_window(title=f"商品名称 行 {index}, 未排序。").set_edit_text(goodsInfo['product_name'])
    product_name_cell = row_name.child_window(title=f"商品名称 行 {index}, 未排序。")
    product_name_cell.click_input()
    product_name_cell.double_click_input()
    # row_name.child_window(title=f"计量单位 行 {index}, 未排序。").set_edit_text(goodsInfo['unit'])
    # 商品名称通过AutomationId录入
    product_name_edit = self.dlg.child_window(auto_id="txtSpmc")
    # 使用正则提取商品名称中间部分作为商品分类
    match = re.search(r'\*(.*?)\*', goodsInfo['product_name'])
    category = match.group(1) if match else goodsInfo['product_name']
    product_name_edit.set_edit_text(category)
    # product_name_edit.set_edit_text(goodsInfo['product_name'])
    # 点击“搜索”按钮
    # self.dlg.child_window(auto_id="btnSearch").click_input()
    # 查找 ControlType=CheckBox(50002) 并点击第0个
    self.dlg.child_window(control_type="CheckBox", found_index=0).click_input()
    self.dlg.child_window(auto_id="btnOK").click_input()

    # 含税模式录入弹窗
    row_name.child_window(title=f"含税模式录入 行 {index}").click_input()
    self.dlg.child_window(auto_id="TxtNum").set_edit_text(goodsInfo['quantity'])
    self.dlg.child_window(auto_id="TxtTax").set_edit_text(goodsInfo['tax_amount'])
    self.dlg.child_window(auto_id="BtnComfirm").click_input()


def apply_order(self, info=None, voucherId=None):
    """进入申请单页面，录入基本信息与商品，并点击打印"""
    # 进入申请单页面
    # self.dlg.child_window(auto_id="PicShouYe").click_input()
    self.dlg.child_window(auto_id="PicShenQingDanKaiJu").click_input()
    # 一定要先录入基础信息
    datetime_picker = self.dlg.child_window(auto_id="DateTimePicker1")
    user_info = (info or {}).get('userInfo', {})
    entry_date = user_info.get('entryDate')
    date_str = entry_date[:10] if isinstance(entry_date, str) and len(entry_date) >= 10 else "2025-08-20"
    datetime_picker.type_keys(date_str)
    
    # 旅客信息 - 从passPort字段读取
    passport_info = (info or {}).get('passPort', {})
    input_log(passport_info)
    first_name = passport_info.get('firstName', '')
    last_name = passport_info.get('lastName', '')
    name = f"{first_name} {last_name}".strip()
    self.dlg.child_window(auto_id="TxtLkxm").set_edit_text(name)
    
    self.dlg.child_window(auto_id="CboZjlx").click_input()
    id_type_map = {
        "PASSPORT": "护照",
        "TAIBAOZHENG": "台胞证",
        "MAINLAND_ID": "居民身份证",
        "HOME_RETURN_PERMIT": "回乡证",
    }
    id_type = passport_info.get('idType', 'PASSPORT')
    id_type_cn = id_type_map.get(id_type, "护照")
    self.dlg.child_window(auto_id="CboZjlx").select(id_type_cn)
    
    self.dlg.child_window(auto_id="TxtZjhm").set_edit_text(passport_info.get('idNo', ''))
    self.dlg.child_window(auto_id="TxtGj").set_edit_text(passport_info.get('nationality', ''))
    self.dlg.child_window(auto_id="TxtLXFS").set_edit_text(user_info.get('contact', ''))

    # 商品录入 - 从invoices字段读取
    invoices = (info or {}).get('invoices', [])
    goodsList = []
    
    # 遍历所有发票，构建以发票为维度的两层结构
    for invoice in invoices:
        invoice_no = invoice.get('invoiceNo', '')
        detail_arr = invoice.get('detailArr', [])
        
        # 构建该发票下的商品列表
        goods_items = []
        for detail in detail_arr:
            goods_item = {
                "product_name": detail.get('detailName', ''),
                "quantity": detail.get('detailQuantity', '1'),
                "tax_amount": detail.get('discountedAmount', '0')
            }
            goods_items.append(goods_item)
        
        # 将发票信息和商品列表组合
        invoice_goods = {
            "invoice_no": invoice_no,
            "goods_items": goods_items
        }
        goodsList.append(invoice_goods)
        input_log(f"发票 {invoice_no} 包含 {len(goods_items)} 个商品")

    input_log(f"总共处理 {len(goodsList)} 张发票")
    
    # 遍历发票和商品进行录入
    goods_index = 0
    for invoice_data in goodsList:
        invoice_no = invoice_data["invoice_no"]
        goods_items = invoice_data["goods_items"]
        input_log(f"开始处理发票: {invoice_no}")
        # 先考虑电票识别
        # 点击电票识别按钮
        self.dlg.child_window(auto_id="BtnInvoiceSlt").click_input()
        # 输入电票号码
        self.dlg.child_window(auto_id="txtDZFP").set_edit_text(invoice_no)
        # self.dlg.child_window(auto_id="txtDZFP").set_edit_text('25217200000000230837')
        # self.dlg.child_window(auto_id="txtDZFP").set_edit_text('25352000000126787922')
        
        # 点击确认按钮
        self.dlg.child_window(auto_id="BtnOk").click_input()

        if aleart_handle(self, 1, '发票信息异常提醒'):
            input_log("电票识别失败")
            # 点击关闭按钮
            self.dlg.child_window(auto_id="PBguanbi").click_input()
            for goods in goods_items:
                # 将发票号添加到商品信息中
                goods_with_invoice = {
                    "invoice_no": invoice_no,
                    **goods
                }
                print(f"  录入商品 {goods_index + 1}: {goods['product_name']}")
                goods_info(self, goods_index, goods_with_invoice)
                goods_index += 1
        else:
            print("电票识别成功")
            # 点击确认按钮
            self.dlg.child_window(auto_id="BtnKD").click_input()
    print('开单信息录入完成')
    # 保存并根据弹窗判断是否成功
    self.dlg.child_window(auto_id="BtnSave").click_input()
    sleep(2)
    aleart_content = aleart_handle(self)
    if isinstance(aleart_content, str) and "申请单保存成功" in aleart_content:
        input_log('开单成功---------------------------------------')
        voucherNo = self.dlg.child_window(auto_id="LblSqdbh").window_text()
        input_log(f"当前处理的申请单: {voucherNo}")
        # 打印预览
        self.dlg.child_window(auto_id="BtnPrint").click_input()
        save_pdf(self, voucherNo, voucherId)
        return True
    else:
        input_log('开单失败---------------------------------------')
        input_log(aleart_content)
        return False


def save_pdf(self, voucherNo, voucherId):
    """在打印预览窗口截图并邮件发送，随后删除截图"""
    # 获取打印窗口
    print_dlg = self.app.window(auto_id="FrmSqdPrint")
    print_dlg.wait('visible', timeout=20)
    print_dlg.set_focus()
    # 截图
    # report_section = print_dlg.child_window(title="ReportSection0")
    # report_section.wait('visible', timeout=20)
    # screenshot_path = 'ReportSection0.png'
    # report_section.capture_as_image().save(screenshot_path)
    # print('截图成功---------------------------------------')
    # # 发送邮件并删除截图
    # try:
    #     send_email(
    #         smtp_server='smtp.qq.com',
    #         port=465,
    #         sender_email='1013620102@qq.com',
    #         sender_password='cgczrhddrfcvbeba',
    #         receiver_email='guanzuoyin@yunupay.com',
    #         subject='打印预览截图',
    #         body='请查收本次打印预览截图',
    #         attachments=[screenshot_path]
    #     )
    # finally:
    #     if os.path.exists(screenshot_path):
    #         os.remove(screenshot_path)

    # 点击“导出”下拉菜单，选择PDF
    # tool_strip = print_dlg.child_window(auto_id="toolStrip1").wait('ready', timeout=20)
    print_dlg.child_window(title="“导出”下拉菜单", control_type="Button").wait('visible', timeout=20)
    menu_item = print_dlg.child_window(title="“导出”下拉菜单", control_type="Button")
    menu_item.click_input()
    menu_item.child_window(title="PDF").click_input()
    os.makedirs(DESKTOP_PATH, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    pdf_path = os.path.join(DESKTOP_PATH, f"退税申请单_{timestamp}.pdf")
    sleep(1)
    # 通过键盘输入路径，避免直接 set_edit_text 可能失效
    find_element_by_auto_id(print_dlg, "1001").click_input()
    send_keys('^a')          # 全选原有内容
    send_keys(DESKTOP_PATH)  # 输入新路径
    
    find_element_by_auto_id(print_dlg, "保存(S)", 'name').click_input()
    find_element_by_auto_id(print_dlg, "1001").click_input()
    send_keys(f"退税申请单_{timestamp}.pdf")
    find_element_by_auto_id(print_dlg, "保存(S)", 'name').click_input()



    print_pdf(self, pdf_path)
    sleep(2)
    # 关闭打印预览窗口
    print_dlg.child_window(title="关闭", control_type="Button").click_input()
    
    input_log(json.dumps({"voucherNo":  voucherNo, "status": '1',"voucherId": voucherId}))
    hwnds = findwindows.find_windows(class_name='Chrome_WidgetWin_1')
    # 激活所有找到的税务窗口句柄
    for hwnd in hwnds:
        try:
            Desktop(backend="uia").window(handle=hwnd).set_focus()
        except Exception as e:
            input_log(f"激活窗口句柄 {hwnd} 失败: {str(e)}")

def print_pdf(self, path):
    """双击启用路径文件"""
    # 格式化路径，避免空格导致的问题
    formatted_path = f'"{path}"'
    sleep(2)
    os.startfile(formatted_path)
    input_log(f"已启用文件: {path}")
    sleep(3)  # 等待窗口激活
    # 切换窗口ClassName为Chrome_WidgetWin_1
    hwnds = findwindows.find_windows(class_name='Chrome_WidgetWin_1')
    dlg = Desktop(backend="uia").window(handle=hwnds[0])
    dlg.child_window(auto_id="print").click_input()
    # 查找 RootWebArea 控件（ControlType=Document）
    root_web_area = dlg.child_window(title=os.path.basename(path), control_type="Document")
    root_web_area.wait('visible', timeout=10)
    print_btn = root_web_area.child_window(title="打印", control_type="Button")
    print_btn.click_input()
    sleep(2)
    # 关闭打印预览窗口（Alt+F4）
    send_keys('%{F4}')