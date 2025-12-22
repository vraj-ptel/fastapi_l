from app.celery_worker import celery
from sqlalchemy.ext.asyncio import AsyncSession
from app.db import get_sync_session
from sqlalchemy import select
import logging
import time
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from typing import Optional, List
import os
from pathlib import Path
import logging


logger = logging.getLogger(__name__)
GMAIL_USER = "tamp121512@gmail.com"
GMAIL_APP_PASSWORD = "uwqqkgfgkbmdmqxm"


class Emailservice:
    def __init__(
        self,
        gmail_user: str = None,
        gmail_password: str = None,
        smtp_host: str = "smtp.gmail.com",
        smtp_port: int = 587,
    ):
        self.gmail_user = gmail_user or os.getenv("GMAIL_USER")
        self.gmail_password = gmail_password or os.getenv("GMAIL_APP_PASSWORD")
        self.smtp_host = smtp_host
        self.smtp_port = smtp_port

        if not self.gmail_user or not self.gmail_password:
            raise ValueError("Gmail credentials not provided")

    def send_email(
            self,
            to_email: str | List[str],
            subject: str,
            body: str,
            html_body: Optional[str] = None,
            cc: Optional[List[str]] = None,
            bcc: Optional[List[str]] = None,
            attachments: Optional[List[str]] = None,
            reply_to: Optional[str] = None,
        ):
            try :
                message = MIMEMultipart('alternative')
                message['From'] = self.gmail_user
                message['Subject'] = subject
                
                if type(to_email) is list:
                    message['To'] = ', '.join(to_email)
                    recipients = to_email
                else:
                    message['To'] = to_email
                    recipients = [to_email]
                    
                #  Add plain text body
                text_part = MIMEText(body, 'plain', 'utf-8')
                message.attach(text_part)
                
                logger.info(f"Connecting to {self.smtp_host}:{self.smtp_port}")
                server = smtplib.SMTP(self.smtp_host, self.smtp_port)
                server.starttls()  # Secure connection
                
                # Login
                logger.info(f"Logging in as {self.gmail_user}")
                server.login(self.gmail_user, self.gmail_password)
                
                # Send email
                logger.info(f"Sending email to {recipients}")
                server.send_message(message)
                server.quit()
                
                logger.info(f"✅ Email sent successfully to {message['To']}")
                
                return {
                    "success": True,
                    "message": "Email sent successfully",
                    "recipients": recipients,
                    "subject": subject
                }
                
            
            except smtplib.SMTPAuthenticationError as e:
                logger.error(f"❌ Authentication failed: {e}")
                return {
                    "success": False,
                    "error": "Authentication failed. Check your Gmail credentials or App Password",
                    "details": str(e)
                        }
            except smtplib.SMTPException as e:
                logger.error(f"❌ SMTP error: {e}")
                return {
                    "success": False,
                    "error": "Failed to send email",
                    "details": str(e)
                }
                
            except Exception as e:
                logger.error(f"❌ Unexpected error: {e}")
                return {
                    "success": False,
                    "error": "Unexpected error occurred",
                    "details": str(e)
                }
        

@celery.task(name="send_email_task")
def send_email(email: str, message: str, subject: str):

    try:
        email_service=Emailservice(gmail_user=GMAIL_USER,gmail_password=GMAIL_APP_PASSWORD)
        
        result=email_service.send_email(to_email=email, subject=subject, body=message)
        if result['success']:
            return {
                "status": "success",
                "email": email,
                "message": "Email sent successfully"
            }
        else :
            logger.error(f"Error sending email to {email}: {result['error']}")
            return {
                "status": "error",
                "email": email,
                "error": result['error']
            }
    except Exception as e:
        print(f"=== TASK FAILED: {str(e)} ===")
        logger.error(f"Error sending email to {email}: {str(e)}")
        return {"status": "error", "email": email, "error": str(e)}
