import os
from config.config import DISABLE_VECTOR_STORE_COMPRESSION


def create_event(message: dict) -> dict:

    vector_store_text_compression = message.get("vector_store_text_compression", None)
    
    if DISABLE_VECTOR_STORE_COMPRESSION:
        vector_store_text_compression = None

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