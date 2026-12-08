import requests
from PIL import Image
from io import BytesIO
from serpapi import GoogleSearch
import os
import hashlib



def load_env(path=".env"):
    """Load KEY=VALUE lines from a .env file without overriding real env vars."""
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
    raise SystemExit("SERPAPI_KEY is not set. Add it to .env (see .env.example) or export it.")

os. makedirs("images", exist_ok=True)

def search_images(query):
    params = {
        "engine": "google_images",
        "q": query,
        "api_key": API_KEY
    }

    results = GoogleSearch(params).get_dict()
    return results.get("images_results", [])

def download_image(url, filename):
    try:
        response = requests.get(url, timeout=15)
        response.raise_for_status()
        image = Image.open(BytesIO(response.content))
        image.verify()

        with open(filename, "wb") as file:
            file.write(response.content)

        print(f"Download success: {filename}")

    except Exception as e:
        print(f"Error: {e}")


results = search_images("3D printer spaghetti")

for result in results:
    url = result.get("original")

    if not url:
        continue

    filename = hashlib.md5(url.encode()).hexdigest() + ".jpg"
    filepath = os.path.join("images", filename)

    if os.path.exists(filepath):
        continue

    download_image(url, filepath)