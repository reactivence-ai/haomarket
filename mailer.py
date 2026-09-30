"""Optional TLS SMTP transport. No fallback to plaintext or secret logging."""
import os
import re
import smtplib
import ssl
from email.message import EmailMessage
from urllib.parse import urlsplit


def base_url():
    value=os.environ.get('HAO_BASE_URL','http://127.0.0.1:'+os.environ.get('HAO_PORT','8081')).rstrip('/')
    url=urlsplit(value)
    if url.username or url.password or url.query or url.fragment or url.path or not url.hostname:
        raise ValueError('HAO_BASE_URL must be a root origin without credentials or query')
    if url.scheme!='https' and not (url.scheme=='http' and url.hostname in ('localhost','127.0.0.1','::1')):
        raise ValueError('Public email links require HTTPS')
    return value


def send(recipient,subject,text):
    if os.environ.get('HAO_MAIL_MODE')!='smtp':return False
    host=os.environ.get('HAO_SMTP_HOST','').strip();sender=os.environ.get('HAO_SMTP_FROM','').strip()
    user=os.environ.get('HAO_SMTP_USER','');password=os.environ.get('HAO_SMTP_PASSWORD','')
    security=os.environ.get('HAO_SMTP_SECURITY','starttls')
    if not host or security not in ('starttls','ssl') or bool(user)!=bool(password):return False
    if any('\r' in s or '\n' in s for s in (host,sender,recipient,subject,user)):return False
    if any(not re.fullmatch(r'[^@\s<>]+@[^@\s<>]+\.[^@\s<>]+',s) for s in (sender,recipient)):return False
    try:
        port=int(os.environ.get('HAO_SMTP_PORT','465' if security=='ssl' else '587'))
        if not 1<=port<=65535:return False
        message=EmailMessage();message['From']=sender;message['To']=recipient;message['Subject']=subject;message.set_content(text)
        context=ssl.create_default_context()
        transport=smtplib.SMTP_SSL(host,port,timeout=10,context=context) if security=='ssl' else smtplib.SMTP(host,port,timeout=10)
        with transport as smtp:
            smtp.ehlo()
            if security=='starttls':smtp.starttls(context=context);smtp.ehlo()
            if user:smtp.login(user,password)
            refused=smtp.send_message(message,from_addr=sender,to_addrs=[recipient])
        return not refused
    except (OSError,ValueError):
        # SMTPException derives from OSError. Never expose provider diagnostics.
        return False
