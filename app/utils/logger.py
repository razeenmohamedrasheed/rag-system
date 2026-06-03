import sys
import boto3
import time
from loguru import logger
from app.core.config import settings


# remove default loguru handler
logger.remove()

# log format with time
LOG_FORMAT = (
    "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
    "<level>{level: <8}</level> | "
    "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
    "<level>{message}</level>"
)

# always log to console
logger.add(
    sys.stdout,
    format=LOG_FORMAT,
    level=settings.LOG_LEVEL,
    colorize=True,
)

# always write to local log file (daily rotation)
logger.add(
    "logs/app_{time:YYYY-MM-DD}.log",
    format=LOG_FORMAT,
    level=settings.LOG_LEVEL,
    rotation="00:00",        # new file every day at midnight
    retention="7 days",      # keep last 7 days only
    compression="zip",       # compress old logs
    colorize=False,
)


# cloudwatch handler
class CloudWatchHandler:

    def __init__(self):
        self.client = boto3.client(
            "logs",
            region_name=settings.AWS_REGION,
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
        )
        self.log_group = settings.CLOUDWATCH_LOG_GROUP
        self.log_stream = settings.CLOUDWATCH_LOG_STREAM
        self.sequence_token = None
        self._ensure_log_group()
        self._ensure_log_stream()

    def _ensure_log_group(self):
        try:
            self.client.create_log_group(logGroupName=self.log_group)
        except self.client.exceptions.ResourceAlreadyExistsException:
            pass

    def _ensure_log_stream(self):
        try:
            self.client.create_log_stream(
                logGroupName=self.log_group,
                logStreamName=self.log_stream,
            )
        except self.client.exceptions.ResourceAlreadyExistsException:
            # get existing sequence token
            response = self.client.describe_log_streams(
                logGroupName=self.log_group,
                logStreamNamePrefix=self.log_stream,
            )
            streams = response.get("logStreams", [])
            if streams:
                self.sequence_token = streams[0].get("uploadSequenceToken")

    def write(self, message):
        log_event = {
            "logGroupName": self.log_group,
            "logStreamName": self.log_stream,
            "logEvents": [
                {
                    "timestamp": int(time.time() * 1000),
                    "message": message,
                }
            ],
        }
        if self.sequence_token:
            log_event["sequenceToken"] = self.sequence_token

        try:
            response = self.client.put_log_events(**log_event)
            self.sequence_token = response.get("nextSequenceToken")
        except Exception as e:
            print(f"CloudWatch log failed: {e}")


# only add cloudwatch in production
if settings.APP_ENV == "production":
    cloudwatch = CloudWatchHandler()
    logger.add(
        cloudwatch.write,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {name}:{function}:{line} | {message}",
        level=settings.LOG_LEVEL,
    )


__all__ = ["logger"]