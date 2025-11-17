from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
import json
import logging

from lambda_function import lambda_handler

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="MarketMind Scheduler API",
    description="API to trigger the scheduler job locally",
    version="1.0.0"
)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "MarketMind Scheduler API",
        "endpoints": {
            "trigger": "/trigger",
            "health": "/health"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "scheduler"}


@app.post("/trigger")
async def trigger_scheduler():
    """
    Trigger the scheduler to process pending schedules.
    This endpoint mimics the AWS Lambda trigger.
    """
    try:
        logger.info("Triggering scheduler via API endpoint")
        
        # Create a mock Lambda event
        event = {
            "source": "api",
            "trigger": "manual"
        }
        
        # Create a mock Lambda context (minimal implementation)
        class MockContext:
            def __init__(self):
                self.function_name = "scheduler-local"
                self.function_version = "$LATEST"
                self.invoked_function_arn = "arn:aws:lambda:local:123456789012:function:scheduler"
                self.memory_limit_in_mb = 512
                self.aws_request_id = "local-request-id"
        
        context = MockContext()
        
        # Call the lambda handler
        result = lambda_handler(event, context)
        
        # Parse the response body if it's a JSON string
        if isinstance(result.get("body"), str):
            try:
                body = json.loads(result["body"])
            except json.JSONDecodeError:
                body = {"message": result["body"]}
        else:
            body = result.get("body", {})
        
        # Return appropriate HTTP status code
        status_code = result.get("statusCode", 200)
        
        if status_code >= 400:
            raise HTTPException(status_code=status_code, detail=body)
        
        return JSONResponse(
            status_code=status_code,
            content=body
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error triggering scheduler: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail={
                "message": "Internal server error",
                "error": str(e)
            }
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

