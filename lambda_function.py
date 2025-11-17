import json
import logging
from typing import Dict, Any
from sqlalchemy.orm import Session

from database import SessionLocal
from enums import ScheduleStatus
from schedule_processor import fetch_schedules_to_process, process_schedule

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    AWS Lambda handler function.
    This function will be triggered every 30 minutes.
    
    Args:
        event: Lambda event data
        context: Lambda context object
        
    Returns:
        Response dictionary with statusCode and body
    """
    db: Session = None
    try:
        logger.info("Lambda function started")
        logger.info(f"Event: {json.dumps(event)}")
        
        # Create database session
        db = SessionLocal()
        
        # Fetch schedules to process
        schedules = fetch_schedules_to_process(db)
        
        if not schedules:
            logger.info("No schedules to process")
            return {
                "statusCode": 200,
                "body": json.dumps({
                    "message": "No schedules to process",
                    "processed_count": 0,
                    "status": "success"
                })
            }
        
        # Process each schedule
        results = []
        for schedule in schedules:
            result = process_schedule(db, schedule)
            results.append(result)
        
        success_count = sum(1 for r in results if r.get("status") == ScheduleStatus.SUCCESS.value)
        failed_count = len(results) - success_count
        
        logger.info(f"Processed {len(results)} schedules: {success_count} successful, {failed_count} failed")
        
        return {
            "statusCode": 200,
            "body": json.dumps({
                "message": "Schedules processed successfully",
                "processed_count": len(results),
                "success_count": success_count,
                "failed_count": failed_count,
                "results": results,
                "status": "success"
            })
        }
        
    except Exception as e:
        logger.error(f"Error in lambda_handler: {str(e)}", exc_info=True)
        if db:
            db.rollback()
        return {
            "statusCode": 500,
            "body": json.dumps({
                "message": "Internal server error",
                "error": str(e)
            })
        }
    finally:
        if db:
            db.close()

