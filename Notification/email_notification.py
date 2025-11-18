import os
import logging
import smtplib
from Notification.notification import EmailMessage 
from dotenv import load_dotenv

load_dotenv()

class EmailNotification:
    def __init__(self):
        self.email_address_user = os.getenv('EMAIL_USER_ADDRESS')
        self.recipient_email = os.getenv('RECIPIENT_EMAIL')


    def send_notification(self,request):
        msg = EmailMessage()
        msg['from'] = self.email_address_user
        msg['to'] = self.recipient_email

        Title = request.get('title',None)
        Description = request.get('description',None)
        status = request.get('status',None)
        Date = request.get('due_date',None)


        body = f"""
            Hello,

            Your task has been successfully created in the system.

            Here are the task details:

            Title: {Title}
            Description: {Description}
            Status: {status}
            Due Date: {Date}

            You will receive further updates as the task progresses.

            Thank you,
            Python Developer
            Arjun
        """
        

        try:
            msg.set_content(body)
            server = smtplib.SMTP("smtp.office365.com", 587)
            server.starttls()  
            server.login(os.getenv('EMAIL_USER_ADDRESS'), os.getenv('EMAIL_PASSWORD')) 
            server.send_message(msg) 
            server.quit() 
            logging.info("Failure email sent successfully")
        except Exception as e:
            logging.error(f"Failed to send notification for bank not found. Error: {e}")



    def send_notification_error(self,error):
        msg = EmailMessage()
        msg['from'] = self.email_address_user
        msg['to'] = self.recipient_email

        body = f"""
            Hello,

            Your task has been not created in the system.

            There are might we issue in the task when you are create..{error}

            You will receive further updates as the task progresses.

            Thank you,
            Python Developer
            Arjun
        """


        try:
            msg.set_content(body)
            server = smtplib.SMTP("smtp.office365.com", 587)
            server.starttls()  
            server.login(os.getenv('EMAIL_USER_ADDRESS'), os.getenv('EMAIL_PASSWORD')) 
            server.send_message(msg) 
            server.quit() 
            logging.info("Failure email sent successfully")
            logging.info(f"Notification sent for bank not found: {self.bank_name}")
        except Exception as e:
            logging.error(f"Failed to send notification for bank not found: {self.bank_name}. Error: {e}")
