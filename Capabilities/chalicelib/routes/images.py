from chalice import Blueprint
import base64
import json
import logging

log = logging.getLogger(__name__)
images_routes = Blueprint(__name__)


@images_routes.route('/images', methods=['POST'], cors=True)
def upload_image():
    request_data = json.loads(images_routes.current_request.raw_body)
    file_name = request_data['filename']
    log.info("[upload_image] filename=%s", file_name)
    file_bytes = base64.b64decode(request_data['filebytes'])
    result = images_routes.current_app.storage_service.upload_file(file_bytes, file_name)
    log.info("[upload_image] result=%s", result)
    return result


@images_routes.route('/images/{image_id}/recognize_entities', methods=['POST'], cors=True)
def recognize_image_entities(image_id):
    try:
        log.info("[recognize_entities] image_id=%s", image_id)
        MIN_CONFIDENCE = 80.0
        text_lines = images_routes.current_app.textract_service.detect_text(image_id)
        log.debug("[recognize_entities] raw text_lines=%s", text_lines)

        recognized_lines = [
            line['text'] for line in text_lines
            if float(line['confidence']) >= MIN_CONFIDENCE
        ]
        ner_text = " ".join(recognized_lines)
        log.info("[recognize_entities] ner_text=%s", ner_text)

        result = images_routes.current_app.named_entity_recognition_service.detect_entities(ner_text)
        log.info("[recognize_entities] result=%s", result)
        return result
    except Exception as e:
        log.exception("[recognize_entities] error for image_id=%s", image_id)
        return {"error": str(e)}
