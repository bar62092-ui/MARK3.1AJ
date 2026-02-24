import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


class EmailSender:
    """Envio de emails pelo JARVIS."""

    def __init__(self):
        self.smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.email = os.getenv("EMAIL_USER", "")
        self.password = os.getenv("EMAIL_PASSWORD", "")

    def send(self, to, subject, body):
        if not self.email or not self.password:
            return {"error": "EMAIL_USER e EMAIL_PASSWORD não configurados no .env"}

        try:
            msg = MIMEMultipart()
            msg["From"] = self.email
            msg["To"] = to
            msg["Subject"] = subject
            msg.attach(MIMEText(body, "html"))

            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.email, self.password)
                server.send_message(msg)

            return {"status": "Email enviado.", "to": to, "subject": subject}
        except Exception as e:
            return {"error": f"Falha ao enviar email: {str(e)}"}