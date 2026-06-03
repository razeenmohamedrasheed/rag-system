import boto3
from botocore.exceptions import ClientError
from fastapi import HTTPException, status

from app.core.config import settings
from app.utils.logger import logger


class S3Handler:

    def __init__(self):
        self.client = boto3.client(
            "s3",
            region_name=settings.AWS_REGION,
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
        )
        self.bucket = settings.AWS_S3_BUCKET_NAME

    def upload_file(self, file_bytes: bytes, s3_key: str, content_type: str = "application/pdf") -> str:
        """Upload file to S3 and return the s3_key"""
        try:
            self.client.put_object(
                Bucket=self.bucket,
                Key=s3_key,
                Body=file_bytes,
                ContentType=content_type,
            )
            logger.info(f"File uploaded to S3: {s3_key}")
            return s3_key
        except ClientError as e:
            logger.error(f"S3 upload failed: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to upload file to S3"
            )

    def download_file(self, s3_key: str) -> bytes:
        """Download file from S3 and return as bytes"""
        try:
            response = self.client.get_object(Bucket=self.bucket, Key=s3_key)
            file_bytes = response["Body"].read()
            logger.info(f"File downloaded from S3: {s3_key}")
            return file_bytes
        except ClientError as e:
            logger.error(f"S3 download failed: {e}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="File not found in S3"
            )

    def delete_file(self, s3_key: str) -> None:
        """Delete file from S3"""
        try:
            self.client.delete_object(Bucket=self.bucket, Key=s3_key)
            logger.info(f"File deleted from S3: {s3_key}")
        except ClientError as e:
            logger.error(f"S3 delete failed: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to delete file from S3"
            )

    def file_exists(self, s3_key: str) -> bool:
        """Check if file exists in S3"""
        try:
            self.client.head_object(Bucket=self.bucket, Key=s3_key)
            return True
        except ClientError:
            return False


# single instance reused across the app
s3_handler = S3Handler()