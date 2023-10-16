import os
import json

def create_event(sqs_message_body: str) -> dict:

    message = json.loads(sqs_message_body)

    vector_store_text_compression = os.environ.get('VECTOR_STORE_TEXT_COMPRESSION', None)

    if message.get('obj_keys', None):
        return {
            'obj_keys': message['obj_keys'],
            'vector_store_text_compression': vector_store_text_compression
        }

    elif message.get('CIK', None):
        return {
            'CIK': message['CIK'],
            'vector_store_text_compression': vector_store_text_compression,
            'start_date': message.get('start_date', None),
            'end_date': message.get('end_date', None)
        }

    else:
        return {}