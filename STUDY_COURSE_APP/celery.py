from __future__ import absolute_import
import os
from celery import Celery

# Thiết lập default Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'STUDY_COURSE_APP.settings')

app = Celery('STUDY_COURSE_APP')

# Load task từ tất cả các app đã đăng ký trong INSTALLED_APPS
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()
app.conf.timezone = 'Asia/Ho_Chi_Minh'
