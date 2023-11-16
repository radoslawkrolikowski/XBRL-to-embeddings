import json

def get_cik_ticker_name_map(file_path: str) -> dict:
    with open(file_path, 'r') as file:
        data = json.loads(file.read())

    ciks_map = {}

    for v in data.values():
        cik = v['cik_str']        
        ticker = v['ticker']
        name = v['title']
        
        ciks_map[str(int(cik))] = {
            'ticker': ticker,
            'name': name,
        }

    return ciks_map