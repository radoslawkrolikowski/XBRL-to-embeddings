from supabase import create_client, Client
from config.config import SUPABASE_URL

class Supabase:
    def __init__(self, api_key: str):

        self.client: Client = create_client(SUPABASE_URL, api_key)

    def insert(self, table_name: str, data: dict) -> None:
        try:
            self.client.table(table_name) \
                .insert(data, returning='minimum') \
                .execute()
            
        except Exception as msg:
            error_msg = msg.message
            if not 'duplicate' in error_msg:
                raise Exception(error_msg)
            