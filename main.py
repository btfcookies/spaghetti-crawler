import requests
from PIL import Image
from io import BytesIO
from serpapi import GoogleSearch
import os
import hashlib

API_KEY="90a433e7b68a9a6163ff5ca2d0e72973e92e3e168cf8559233c42c1a6b743906"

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