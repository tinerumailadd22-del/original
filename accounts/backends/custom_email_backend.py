from django.core.mail.backends.smtp import EmailBackend
import smtplib

class PatchedEmailBackend(EmailBackend):
    """
    Django 4.0 が Python 3.13 の smtplib.starttls 仕様変更に未対応なため、
    keyfile/certfile を指定しないように修正したバックエンド。
    """

    def open(self):
        if self.connection:
            return False

        try:
            # 標準のSMTP接続
            self.connection = smtplib.SMTP(self.host, self.port)
            self.connection.ehlo()

            if self.use_tls:
                # ★ ここがポイント：keyfile/certfileを渡さない
                self.connection.starttls()
                self.connection.ehlo()

            if self.username and self.password:
                self.connection.login(self.username, self.password)

            return True
        except Exception:
            if self.fail_silently:
                return False
            raise