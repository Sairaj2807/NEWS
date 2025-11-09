from django.apps import AppConfig
import os  

class NewsbotConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'newsbot'

    def ready(self):
        if os.environ.get('RUN_MAIN') != 'true':
            return
        
        from apscheduler.schedulers.background import BackgroundScheduler
        from .tasks import check_and_send_news

        scheduler = BackgroundScheduler()
        scheduler.add_job(check_and_send_news, 'interval', minutes=2)
        scheduler.start()
