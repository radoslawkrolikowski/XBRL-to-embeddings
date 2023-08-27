import os
from dotenv import load_dotenv

load_dotenv()

FILINGS_BUCKET_NAME = os.getenv("FILINGS_BUCKET_NAME", "sec-filings-xbrl-prod20230808172327610200000001")
