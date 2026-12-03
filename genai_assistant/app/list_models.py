from app.gemini_service import client

for model in client.models.list():
    if "generateContent" in (model.supported_actions or []):
        print(model.name)