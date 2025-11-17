import logging
from datetime import datetime, timezone
from typing import Dict, Any, List
from sqlalchemy import or_, and_
from sqlalchemy.orm import Session

from models import Schedule, Post
from enums import ScheduleStatus
from config import Config
from platform_api import mock_platform_api_call

logger = logging.getLogger(__name__)


def fetch_schedules_to_process(db: Session) -> List[Schedule]:
    """
    Fetch schedules that need to be processed:
    1. PENDING status with publish_time <= now
    2. FAILED status with retry_count < MAX_RETRY_COUNT
    
    Args:
        db: Database session
        
    Returns:
        List of Schedule objects to process
    """
    # Use UTC time to match database timezone
    now = datetime.now(timezone.utc)
    
    schedules = db.query(Schedule).filter(
        or_(
            # PENDING schedules with publish_time in the past or now (UTC)
            and_(
                Schedule.status == ScheduleStatus.PENDING,
                Schedule.publish_time <= now
            ),
            # FAILED schedules with retry_count < MAX_RETRY_COUNT
            and_(
                Schedule.status == ScheduleStatus.FAILED,
                Schedule.retry_count < Config.MAX_RETRY_COUNT
            )
        )
    ).all()
    
    logger.info(f"Found {len(schedules)} schedules to process")
    return schedules


def process_schedule(db: Session, schedule: Schedule) -> Dict[str, Any]:
    """
    Process a single schedule: fetch post, call platform API, update schedule.
    
    Args:
        db: Database session
        schedule: Schedule object to process
        
    Returns:
        Dictionary with processing result
    """
    try:
        # Fetch the associated post
        post = db.query(Post).filter(Post.post_id == schedule.post_id).first()
        
        if not post:
            logger.error(f"Post not found for schedule {schedule.schedule_id}")
            schedule.status = ScheduleStatus.FAILED
            schedule.retry_count += 1
            db.commit()
            return {
                "schedule_id": str(schedule.schedule_id),
                "status": ScheduleStatus.FAILED.value,
                "error": "Post not found"
            }
        
        logger.info(f"Processing schedule {schedule.schedule_id} for post {post.title} on {post.platform.value}")
        
        # Prepare post data for API call
        post_data = {
            "post_id": str(post.post_id),
            "title": post.title,
            "s3_url": post.s3_url,
            "platform": post.platform.value
        }
        
        # Mock platform API call
        api_response = mock_platform_api_call(post.platform, post_data)
        
        # Update schedule based on API response
        if api_response["status"] == ScheduleStatus.SUCCESS:
            schedule.status = ScheduleStatus.SUCCESS
            logger.info(f"Schedule {schedule.schedule_id} marked as SUCCESS")
        else:
            schedule.status = ScheduleStatus.FAILED
            schedule.retry_count += 1
            logger.warning(f"Schedule {schedule.schedule_id} failed, retry_count: {schedule.retry_count}")
        
        db.commit()
        
        return {
            "schedule_id": str(schedule.schedule_id),
            "status": api_response["status"].value,
            "retry_count": schedule.retry_count
        }
        
    except Exception as e:
        logger.error(f"Error processing schedule {schedule.schedule_id}: {str(e)}", exc_info=True)
        db.rollback()
        
        # Update schedule as failed and increment retry count
        schedule.status = ScheduleStatus.FAILED
        schedule.retry_count += 1
        db.commit()
        
        return {
            "schedule_id": str(schedule.schedule_id),
            "status": ScheduleStatus.FAILED.value,
            "error": str(e)
        }

