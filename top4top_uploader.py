import requests
from bs4 import BeautifulSoup

def upload_to_top4top(file_content=None, filename=None, url=None):
    headers = {"User-Agent": "Mozilla/5.0"}
    if url:
        data = {"file_1_": url, "submittxt": "[ سحب الملفات من رابط ]"}
        files = {}
    else:
        data = {"submitr": "[ رفع الملفات ]"}
        files = {"file_1_": (filename, file_content)}

    r = requests.post("https://top4top.io/index.php", headers=headers, data=data, files=files)
    soup = BeautifulSoup(r.text, "html.parser")

    direct = soup.find("input", class_="all_boxes")["value"]
    qr = "https://top4top.io/" + soup.find("img", src=lambda x: x and "qrcoder" in x)["src"]
    return {"direct_link": direct, "qr_link": qr}
