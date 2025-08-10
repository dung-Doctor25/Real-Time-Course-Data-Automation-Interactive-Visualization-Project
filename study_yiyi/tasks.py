from celery import shared_task
from .auto_crawl import auto_crawl_core  # Hàm xử lý logic chính
import logging

logger = logging.getLogger(__name__)

@shared_task
def auto_crawl_task():
    try:
        auto_crawl_core()  # Chạy phần chính (tách logic khỏi view)
        logger.info("✅ auto_crawl_task executed successfully.")
    except Exception as e:
        logger.error(f"❌ Error in auto_crawl_task: {e}")
