# Add to app/services/image_service.py
import requests
from pathlib import Path

def download_element_images():
    """Download and cache element images locally"""
    db = load_elements()
    image_dir = Path("static/images/elements")
    image_dir.mkdir(parents=True, exist_ok=True)
    
    for element in db["list"]:
        if element.get("image") and element["image"].get("url"):
            try:
                response = requests.get(element["image"]["url"])
                if response.status_code == 200:
                    filename = f"{element['symbol'].lower()}.jpg"
                    with open(image_dir / filename, "wb") as f:
                        f.write(response.content)
            except Exception as e:
                print(f"Failed to download image for {element['symbol']}: {e}")
