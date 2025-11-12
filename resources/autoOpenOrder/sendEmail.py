import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import os
import traceback

def send_text_email(smtp_server, port, sender_email, sender_password, receiver_email, subject, body):
    """
    只发送纯文本邮件
    """
    if isinstance(receiver_email, str):
        receiver_email = [receiver_email]
    msg = MIMEText(body, 'plain', 'utf-8')
    msg['From'] = sender_email
    msg['To'] = ', '.join(receiver_email)
    msg['Subject'] = subject
    try:
        with smtplib.SMTP_SSL(smtp_server, port) as server:
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, receiver_email, msg.as_string())
        print('文本邮件发送成功')
    except Exception as e:
        print(f'文本邮件发送失败: {str(e)}')


def send_email(smtp_server, port, sender_email, sender_password, receiver_email, subject, body, attachments=None):
    """
    发送支持附件的邮件
    attachments: 单个路径或路径列表
    """
    try:
        if isinstance(receiver_email, str):
            receiver_email = [receiver_email]
        if attachments is None:
            attachments = []
        if isinstance(attachments, str):
            attachments = [attachments]

        msg = MIMEMultipart()
        msg['From'] = sender_email
        msg['To'] = ', '.join(receiver_email)
        msg['Subject'] = subject

        # 文本内容
        msg.attach(MIMEText(body, 'plain', 'utf-8'))

        # 附件
        for filepath in attachments:
            try:
                if not filepath or not os.path.exists(filepath):
                    continue
                part = MIMEBase('application', 'octet-stream')
                with open(filepath, 'rb') as f:
                    part.set_payload(f.read())
                encoders.encode_base64(part)
                filename = os.path.basename(filepath)
                part.add_header('Content-Disposition', f'attachment; filename="{filename}"')
                msg.attach(part)
            except Exception as ae:
                print(f'附加文件失败 {filepath}: {ae}')

        with smtplib.SMTP_SSL(smtp_server, port) as server:
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, receiver_email, msg.as_string())
        print('带附件邮件发送成功')
        return True
    except Exception as e:
        print(f'带附件邮件发送失败: {e}')
        traceback.print_exc()
        return False

if __name__ == "__main__":
    # 只测试SMTP登录
    import smtplib
    try:
        server = smtplib.SMTP_SSL('smtp.qq.com', 465)
        server.login('1013620102@qq.com', 'cgczrhddrfcvbeba')
        print('登录成功')
        server.quit()
    except Exception as e:
        print(f'登录失败: {e}')

    # 只发送文本邮件示例
    send_text_email(
        smtp_server='smtp.qq.com',
        port=465,
        sender_email='1013620102@qq.com',
        sender_password='cgczrhddrfcvbeba',
        receiver_email='guanzuoyin@yunupay.com',
        body = 'Hello, this is a test email.',
        subject = 'cqd'
    )

    # # 示例用法
    # send_email(
    #     smtp_server='smtp.qq.com',
    #     port=465,
    #     sender_email='1013620102@qq.com',
    #     sender_password='cgczrhddrfcvbeba',
    #     receiver_email='fanzhiwei@yunupay.com',
    #     subject='测试邮件',
    #     body='这是一封测试邮件',
    #     attachments=None # 或 [r'C:\path\to\file.txt']
    # )
