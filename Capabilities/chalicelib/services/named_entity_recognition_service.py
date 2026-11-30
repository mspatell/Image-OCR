import boto3
from botocore.exceptions import BotoCoreError, ClientError
import logging
import re

log = logging.getLogger(__name__)


class NamedEntityRecognitionService:
    def __init__(self):
        self.comprehend = boto3.client('comprehend', region_name='us-east-1')

    def detect_entities(self, text):
        log.info("[ner] input text=%s", text)
        result = {'name': [], 'email': [], 'phone': [], 'url': [], 'address': []}
        try:
            response = self.comprehend.detect_entities(Text=text, LanguageCode='en')
            log.debug("[ner] comprehend entities=%s", response['Entities'])
            for record in response['Entities']:
                if record['Type'] == 'PERSON' and record['Text'] not in result['name']:
                    result['name'].append(record['Text'])
                elif record['Type'] == 'LOCATION' and record['Text'] not in result['address']:
                    result['address'].append(record['Text'])

            for email in re.findall(r'[\w.+-]+@[\w-]+\.[\w.]+', text):
                if email not in result['email']:
                    result['email'].append(email)

            for phone in re.findall(r'(?:\+?1[\s.-]?)?(?:\(?\d{3}\)?[\s.-]?)\d{3}[\s.-]?\d{4}', text):
                if phone.strip() not in result['phone']:
                    result['phone'].append(phone.strip())

            for url in re.findall(r'\b(?:https?://|www\.)\S+\.[a-zA-Z]{2,}\S*\b', text):
                if url not in result['url']:
                    result['url'].append(url)

            log.info("[ner] result=%s", result)
            return result

        except (BotoCoreError, ClientError) as error:
            log.error("[ner] AWS SDK error: %s", error)
            return {'error': str(error)}
        except Exception as e:
            log.exception("[ner] unexpected error")
            return {'error': str(e)}
