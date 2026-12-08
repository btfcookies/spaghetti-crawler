import requests
from PIL import Image
from io import BytesIO
from serpapi import GoogleSearch
import os
import hashlib
import time



def load_env(path=".env"):
    if not os.path.exists(path):
        return
    with open(path) as file:
        for line in file:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            name, value = line.split("=", 1)
            os.environ.setdefault(name.strip(), value.strip().strip("\"'"))


load_env()
API_KEY = os.environ.get("SERPAPI_KEY")
if not API_KEY:
    raise SystemExit("Could not find SERPAPI_KEY")

def search_images(query):
    params = {
        "engine": "google_images",
        "q": query,
        "api_key": API_KEY
    }

    results = GoogleSearch(params).get_dict()
    return results.get("images_results", [])

HEADERS = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/124.0 Safari/537.36"}
TOTAL_TIMEOUT = 20  # seconds for one whole download
MAX_BYTES = 15 * 1024 * 1024


def fetch_bytes(url):
    deadline = time.monotonic() + TOTAL_TIMEOUT
    with requests.get(url, headers=HEADERS, timeout=10, stream=True) as response:
        response.raise_for_status()
        if "text/html" in response.headers.get("Content-Type", ""):
            raise ValueError("response was web page")
        data = b""
        while chunk := response.raw.read1(64 * 1024, decode_content=True):
            data += chunk
            if len(data) > MAX_BYTES:
                raise ValueError("file too large")
            if time.monotonic() > deadline:
                raise TimeoutError("download took too long")
        return data


def download_image(url, filename):
    try:
        content = fetch_bytes(url)
        Image.open(BytesIO(content)).verify()
        with open(filename, "wb") as file:
            file.write(content)
        print(f"Download success: {filename}")
    except requests.RequestException as e:
        print(f"Skipped ({type(e).__name__}): {url}")
    except Exception as e:
        print(f"Skipped ({e}): {url}")


while True:
    print("\nBeginning search...")

    results = search_images("3D Printer spaghetti")

    for result in results:
        url = result.get("original")

        if not url:
            continue

        filename = hashlib.md5(url.encode()).hexdigest() + ".jpg"
        filepath = os.path.join("images", filename)

        if os.path.exists(filepath):
            continue

        download_image(url, filepath)

    time.sleep(4)