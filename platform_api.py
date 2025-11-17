import logging
from typing import Dict, Any, Optional
from enums import Platform, ScheduleStatus

logger = logging.getLogger(__name__)


def mock_platform_api_call(platform: Platform, post_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Mock platform API call.
    Currently only supports TWITTER.
    
    Args:
        platform: The platform to post to
        post_data: Dictionary containing post information (s3_url, title, etc.)
        
    Returns:
        Dictionary with 'status' (SUCCESS or FAILED) and optional 'error' message
    """
    if platform == Platform.TWITTER:
        return mock_twitter_api_call(post_data)
    else:
        logger.warning(f"Platform {platform.value} not yet implemented")
        return {
            "status": ScheduleStatus.FAILED,
            "error": f"Platform {platform.value} not yet implemented"
        }


def mock_twitter_api_call(post_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Mock Twitter API call.
    Returns SUCCESS status for now.
    
    Args:
        post_data: Dictionary containing post information
        
    Returns:
        Dictionary with 'status' (SUCCESS) and 'message'
    """
    logger.info(f"Mocking Twitter API call for post: {post_data.get('title', 'N/A')}")
    logger.info(f"S3 URL: {post_data.get('s3_url', 'N/A')}")
    
    # Mock successful response
    return {
        "status": ScheduleStatus.SUCCESS,
        "message": "Post successfully published to Twitter",
        "platform": Platform.TWITTER.value
    }

