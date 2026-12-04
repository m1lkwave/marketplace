from email.message import  EmailMessage

import aiosmtplib

class EmailSender:

    def __init__(
            self,
            host: str,
            port: int,
            from_email: str
    ):
        self.host = host
        self.port = port
        self.from_email = from_email

    async def send_message(
            self,
            recipient: str,
            subject: str,
            body:str
    ) -> None:
        message = EmailMessage()

        message["From"] = self.from_email
        message["To"] = recipient
        message["Subject"] = subject

        message.set_content(body)

        await aiosmtplib.send(
            message,
            hostname=self.host,
            port=self.port,
            start_tls=False
        )