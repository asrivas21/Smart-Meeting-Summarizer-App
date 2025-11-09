"""
Storage service for handling audio file uploads to S3 or local storage.
"""
import os
import uuid
from pathlib import Path
from typing import BinaryIO, Tuple
import boto3
from botocore.exceptions import ClientError
from app.config import settings


class StorageService:
    """Service for storing and retrieving audio files."""
    
    def __init__(self):
        self.use_s3 = settings.use_s3
        if self.use_s3:
            self.s3_client = boto3.client(
                's3',
                endpoint_url=settings.s3_endpoint_url,
                aws_access_key_id=settings.s3_access_key_id,
                aws_secret_access_key=settings.s3_secret_access_key,
                region_name=settings.s3_region
            )
            self.bucket_name = settings.s3_bucket_name
            self._ensure_bucket_exists()
        else:
            # Local storage directory
            self.local_storage_dir = Path("local_storage/audio")
            self.local_storage_dir.mkdir(parents=True, exist_ok=True)
    
    def _ensure_bucket_exists(self):
        """Ensure S3 bucket exists, create if it doesn't."""
        try:
            self.s3_client.head_bucket(Bucket=self.bucket_name)
        except ClientError:
            # Bucket doesn't exist, create it
            try:
                if settings.s3_endpoint_url:
                    # LocalStack or MinIO
                    self.s3_client.create_bucket(Bucket=self.bucket_name)
                else:
                    # Real S3
                    self.s3_client.create_bucket(
                        Bucket=self.bucket_name,
                        CreateBucketConfiguration={'LocationConstraint': settings.s3_region}
                    )
            except ClientError as e:
                # Bucket might already exist or permission issue
                print(f"Warning: Could not create bucket: {e}")
    
    def upload_file(self, file: BinaryIO, file_extension: str) -> Tuple[str, int]:
        """
        Upload a file and return (storage_url, size_bytes).
        
        Args:
            file: File-like object to upload
            file_extension: File extension (e.g., 'mp3', 'wav')
            
        Returns:
            Tuple of (storage_url, size_bytes)
        """
        file_id = str(uuid.uuid4())
        file_key = f"{file_id}.{file_extension}"
        
        # Read file content
        file.seek(0)
        content = file.read()
        size_bytes = len(content)
        
        if self.use_s3:
            # Upload to S3
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=file_key,
                Body=content
            )
            # Construct URL
            if settings.s3_endpoint_url:
                storage_url = f"{settings.s3_endpoint_url}/{self.bucket_name}/{file_key}"
            else:
                storage_url = f"s3://{self.bucket_name}/{file_key}"
        else:
            # Save locally
            file_path = self.local_storage_dir / file_key
            with open(file_path, 'wb') as f:
                f.write(content)
            storage_url = str(file_path.absolute())
        
        return storage_url, size_bytes
    
    def download_file(self, storage_url: str) -> bytes:
        """
        Download a file from storage.
        
        Args:
            storage_url: URL or path to the stored file
            
        Returns:
            File content as bytes
        """
        if self.use_s3:
            # Extract key from URL
            if storage_url.startswith("s3://"):
                # s3://bucket/key format
                parts = storage_url.replace("s3://", "").split("/", 1)
                bucket = parts[0]
                key = parts[1] if len(parts) > 1 else ""
            else:
                # http://endpoint/bucket/key format
                parts = storage_url.split("/")
                bucket = parts[-2] if len(parts) >= 2 else self.bucket_name
                key = parts[-1]
            
            response = self.s3_client.get_object(Bucket=bucket, Key=key)
            return response['Body'].read()
        else:
            # Read from local file
            with open(storage_url, 'rb') as f:
                return f.read()
    
    def delete_file(self, storage_url: str):
        """Delete a file from storage."""
        if self.use_s3:
            if storage_url.startswith("s3://"):
                parts = storage_url.replace("s3://", "").split("/", 1)
                bucket = parts[0]
                key = parts[1] if len(parts) > 1 else ""
            else:
                parts = storage_url.split("/")
                bucket = parts[-2] if len(parts) >= 2 else self.bucket_name
                key = parts[-1]
            
            try:
                self.s3_client.delete_object(Bucket=bucket, Key=key)
            except ClientError as e:
                print(f"Warning: Could not delete file: {e}")
        else:
            # Delete local file
            try:
                os.remove(storage_url)
            except OSError as e:
                print(f"Warning: Could not delete file: {e}")


# Global storage service instance
storage_service = StorageService()

