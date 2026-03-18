import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


SENDER_NAME = "貸切カンパ"
SENDER_ADDRESS = "noreply@kashikiri-kampa.com"


def send_mail(to, subject, body):
    """
    メールを送信する。
    環境変数 MAIL_SERVER が設定されていない場合はコンソールに出力するだけ（開発用）。
    """
    mail_server = os.environ.get('MAIL_SERVER', '')

    # 開発モード: コンソールに出力
    print(f'\n===== メール =====')
    print(f'宛先: {to}')
    print(f'件名: {subject}')
    print(f'本文:\n{body}')
    print('==================\n')

    if not mail_server:
        return False  # 実際の送信はしない

    try:
        mail_port = int(os.environ.get('MAIL_PORT', 587))
        mail_username = os.environ.get('MAIL_USERNAME', '')
        mail_password = os.environ.get('MAIL_PASSWORD', '')

        msg = MIMEMultipart()
        msg['From'] = f'{SENDER_NAME} <{SENDER_ADDRESS}>'
        msg['To'] = to
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain', 'utf-8'))

        with smtplib.SMTP(mail_server, mail_port) as server:
            server.starttls()
            server.login(mail_username, mail_password)
            server.send_message(msg)
        return True

    except Exception as e:
        print(f'メール送信エラー: {e}')
        return False
