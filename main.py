from fastapi import FastAPI, File, UploadFile, Form
from fastapi.responses import FileResponse, JSONResponse
from google import genai
from google.genai import types
from PIL import Image
import os, io, uuid
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

@app.get("/")
async def serve_frontend():
    base = os.path.dirname(os.path.abspath(__file__))
    return FileResponse(os.path.join(base, "front.html"))

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

@app.post("/generate")
async def generate_image(
    prompt: str = Form(...),
    image: UploadFile = File(None)
):
    try:
        response = client.models.generate_content(
        model="gemini-3.1-flash-image-preview",
        contents=[prompt],
         config=types.GenerateContentConfig(
        response_modalities=["IMAGE"],
        )
        )

        os.makedirs("outputs", exist_ok=True)
        image_data = response.generated_images[0].image.image_bytes
        filename = f"output_{uuid.uuid4().hex}.png"
        output_path = f"outputs/{filename}"

        with open(output_path, "wb") as f:
            f.write(image_data)

        return FileResponse(output_path, media_type="image/png")

    except Exception as e:
        print("ERROR:", str(e))
        return JSONResponse(
            status_code=500,
            content={"error": "Failed to generate image", "details": str(e)},
        )