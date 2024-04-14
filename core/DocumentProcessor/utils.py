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


def get_allowed_ciks(file_name) -> dict:
    i = 0
    ciks = {}
    with open(file_name, "r") as f:
        for line in f.readlines():
            i += 1

            if i == 1:
                continue
            
            cik = line.split(",")[1]
            cik = cik.strip("\n")
            cik = cik.rjust(10, "0")

            if cik and cik not in ciks:
                ciks[cik] = None

    return ciks
