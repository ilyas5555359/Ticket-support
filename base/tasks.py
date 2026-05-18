from celery import shared_task
from django.core.mail import send_mail


@shared_task(bind=True, autoretry_for=(Exception,), retry_backoff=True, max_retries=3)
def envoyer_notification_email(self, sujet, message, destinataires):
    return send_mail(sujet, message, None, destinataires, fail_silently=False)
