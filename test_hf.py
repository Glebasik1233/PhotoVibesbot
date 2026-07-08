import requests
import os
token = os.getenv("HF_API_TOKEN")

# Search for models supporting image-to-image on the inference API
url = "https://huggingface.co/api/models?pipeline_tag=image-to-image&limit=10"
res = requests.get(url, headers={"Authorization": f"Bearer {token}"}).json()
for r in res:
    print(r.get("id"))
