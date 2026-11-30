import boto3
import logging

log = logging.getLogger(__name__)


class TextractService:
    def __init__(self, storage_service):
        self.client = boto3.client('textract', region_name='us-east-1')
        self.bucket_name = storage_service.get_storage_location()

    def detect_text(self, file_name):
        log.info("[textract] detecting text for bucket=%s key=%s", self.bucket_name, file_name)
        response = self.client.detect_document_text(
            Document={'S3Object': {'Bucket': self.bucket_name, 'Name': file_name}}
        )
        lines = [
            {'text': b['Text'], 'confidence': b['Confidence'], 'boundingBox': b['Geometry']['BoundingBox']}
            for b in response['Blocks']
            if b['BlockType'] in ('LINE', 'WORD')
        ]
        log.info("[textract] extracted %d lines/words", len(lines))
        log.debug("[textract] lines=%s", lines)
        return lines