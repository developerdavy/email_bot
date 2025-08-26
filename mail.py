import imaplib
import email
from dotenv import load_dotenv
import os
from imap_tools import MailBox
from bs4 import BeautifulSoup  # Ensure BeautifulSoup is installed for HTML parsing
import smtplib
from email.mime.text import MIMEText


load_dotenv()

class read_emails:

    def __init__(self, email, password, llm):
        self.email = email
        self.password = password
        self.llm = llm

    def login(self):
        try:
            # Connect to Gmail via IMAP
            mail = imaplib.IMAP4_SSL("imap.gmail.com")
            mail.login(self.email, self.password)
            mail.select('Inbox')  # Default folder to read the inbox)
            # mail.get("X-GM-LABELS")
            # mail.select('"[Gmail]/Primary"')  # Select the Primary inbox
            # mail.select('"[Gmail]/All Mail"')  # Select All Mail folder


            # Search for unread emails in Primary inbox using Gmail labels (UNSEEN + Primary label)
            print("Searching for unread emails in Primary inbox...")
            status, response = mail.search(None, '(UNSEEN)')  
            print(f"Search status: {status}")
            if status != 'OK':
                print("Failed to search emails.")
                return []

            email_id = response[0].split()
            print(f"Found {len(email_id)} unread emails.")

            if len(email_id) == 0:
                print("No unread emails in Primary inbox.")
                return []

            results = []

            # Process each email
            for num in email_id:
                print(f"Fetching email with ID: {num}")
                status, data = mail.fetch(num, "(RFC822)")
                
                if status != 'OK':
                    print(f"Failed to fetch email ID {num}")
                    continue

                msg = email.message_from_bytes(data[0][1])
                subject = msg["subject"]
                sender = msg["from"]

                print(f"Subject: {subject}")
                print(f"From: {sender}")

                # Get email body
                body = ""
                if msg.is_multipart():
                    for part in msg.walk():
                        content_type = part.get_content_type()
                        content_disposition = str(part.get("Content-Disposition"))

                        # If part is plain text
                        if content_type == "text/plain" and "attachment" not in content_disposition:
                            body = part.get_payload(decode=True).decode()
                            break
                        # If part is HTML, extract text
                        elif content_type == "text/html":
                            html_body = part.get_payload(decode=True).decode()
                            body = self.extract_text_from_html(html_body)
                            break
                else:
                    body = msg.get_payload(decode=True).decode()

                print(f"Body: {body}")

                response = self.llm.invoke (
                            f"You are an email assistant. You are required to respond to emails with a friendly tone but also professionally.\n"
                            f"Respond to this email:\n\"\"\"\n{body}\n\"\"\"\n"
                            f"Do not add any extra information.\n"
                            f"Only check for emails with status: {status}.\n"
                            "Do not reply to emails that doe not require replies."
                        )

                reply = response.content

                # Send reply using the agent
                # Assuming the agent has a method to process the email and generate a reply
                self.send_reply(sender, subject, reply)

                results.append({
                    'subject': subject,
                    'sender': sender,
                    'body': body
                })

            # return results
           

        except imaplib.IMAP4.error as e:
            print(f"Login failed: {e}")
            return None

    def extract_text_from_html(self, html):
        # Function to extract text from HTML using BeautifulSoup
        soup = BeautifulSoup(html, "html.parser")
        return soup.get_text()


    def send_reply(self, to_address, subject, message):
        try:
            smtp_server = smtplib.SMTP("smtp.gmail.com", 587)
            smtp_server.starttls()
            smtp_server.login(self.email, self.password)

            reply_msg = MIMEText(message)
            reply_msg["Subject"] = f"Re: {subject}"
            reply_msg["From"] = self.email
            reply_msg["To"] = to_address

            smtp_server.sendmail(self.email, to_address, reply_msg.as_string())
            smtp_server.quit()
            print("Reply sent successfully.")

        except Exception as e:
            print("Failed to send reply:", e)

