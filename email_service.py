import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.header import Header
from config import Config

class EmailService:
    def __init__(self):
        self.smtp_host = Config.SMTP_HOST
        self.smtp_port = Config.SMTP_PORT
        self.smtp_user = Config.SMTP_USER
        self.smtp_password = Config.SMTP_PASSWORD
        self.from_email = Config.FROM_EMAIL
        self.from_name = Config.FROM_NAME

    def _build_message(self, to_email, subject, html_content):
        msg = MIMEMultipart('alternative')
        msg['From'] = f"{self.from_name} <{self.from_email}>"
        msg['To'] = to_email
        msg['Subject'] = Header(subject, 'utf-8')
        msg.attach(MIMEText(html_content, 'html', 'utf-8'))
        return msg

    def _connect(self):
        server = smtplib.SMTP(self.smtp_host, self.smtp_port)
        server.starttls()
        server.login(self.smtp_user, self.smtp_password)
        return server

    def send_email(self, to_email, subject, html_content):
        msg = self._build_message(to_email, subject, html_content)
        try:
            with self._connect() as server:
                server.sendmail(self.from_email, [to_email], msg.as_string())
            return 200, "Email sent successfully"
        except smtplib.SMTPException as e:
            print(f"SMTP Error sending email: {e}")
            return 500, str(e)
        except Exception as e:
            print(f"Error sending email: {e}")
            return 500, str(e)

    def send_bulk(self, recipients_data):
        """Send many messages over a single SMTP connection.

        recipients_data: iterable of dicts with 'email', 'subject', 'html_content'.
        Returns a list of {'email', 'status', 'success'} in input order. A failure
        on one recipient does not abort the rest; if the connection itself cannot
        be opened, every recipient is reported as failed.
        """
        results = []
        try:
            server = self._connect()
            print(
                f"[email] SMTP connection opened to {self.smtp_host}:{self.smtp_port} "
                f"as {self.smtp_user}",
                flush=True,
            )
        except Exception as e:
            print(f"Error opening SMTP connection to {self.smtp_host}:{self.smtp_port}: {e}", flush=True)
            return [
                {'email': r['email'], 'status': 500, 'success': False}
                for r in recipients_data
            ]

        try:
            for recipient in recipients_data:
                to_email = recipient['email']
                try:
                    msg = self._build_message(
                        to_email, recipient['subject'], recipient['html_content']
                    )
                    server.sendmail(self.from_email, [to_email], msg.as_string())
                    results.append({'email': to_email, 'status': 200, 'success': True})
                except Exception as e:
                    print(f"Error sending email to {to_email}: {e}")
                    results.append({'email': to_email, 'status': 500, 'success': False})
        finally:
            try:
                server.quit()
            except Exception:
                pass
        return results
