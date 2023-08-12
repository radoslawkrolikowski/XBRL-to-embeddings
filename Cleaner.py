import re
from bs4 import BeautifulSoup

def remove_tables(html_content: str) -> str:
    soup = BeautifulSoup(html_content, 'html.parser')

    tables = soup.find_all('table')
    for table in tables:
        table.extract()

    return soup.prettify()

def remove_new_lines_followed_by_spaces(html_content: str) -> str:
    html_content = re.sub(r"\\n\s+", " ", html_content)
    return html_content

def remove_spaces(html_content: str) -> str:
    html_content = re.sub(r"\s+", " ", html_content)
    return html_content

def remove_special_characters(html_content: str) -> str:
    special_chars = ["®", "™"]
    for char in special_chars:
        html_content = html_content.replace(char, "")

    return html_content