# run_once.py
from django_celery_beat.models import PeriodicTask, CrontabSchedule
import json

schedule, _ = CrontabSchedule.objects.get_or_create(minute='01', hour='21')
print(schedule , '?????' , _)
PeriodicTask.objects.update_or_create(
    name='Auto crawl Coursera at 8:50 PM',
    defaults={
        'crontab': schedule,
        'task': 'study_yiyi.tasks.auto_crawl_task',
        'args': json.dumps([]),
    }
)

#------------------------------------------------------------------------
from django_celery_beat.models import PeriodicTask, CrontabSchedule
import json


# schedule, _ = CrontabSchedule.objects.get_or_create(
#     minute='*/2',  
#     hour='*'       
# )

# # Tạo hoặc cập nhật task định kỳ
# PeriodicTask.objects.update_or_create(
#     crontab=schedule,
#     name='Auto crawl Coursera every 1 minutes',
#     task='study_yiyi.tasks.auto_crawl_task',
#     defaults={'args': json.dumps([])},
# )

from django_celery_beat.models import PeriodicTask, CrontabSchedule, IntervalSchedule, SolarSchedule

# Xoá toàn bộ các task đã lên lịch
# PeriodicTask.objects.all().delete()

# # Xoá toàn bộ lịch crontab/interval/solar (nếu không dùng nữa)
# CrontabSchedule.objects.all().delete()
# IntervalSchedule.objects.all().delete()
# SolarSchedule.objects.all().delete()
