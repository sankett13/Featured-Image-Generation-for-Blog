from django.shortcuts import render
from django.http import HttpResponse,JsonResponse
from google import genai
from google.genai import types
from PIL import Image
from io import BytesIO
from dotenv import load_dotenv
import os
import json

load_dotenv()  #

api_key = os.getenv("GEMINI_API_KEY")
print("GEMINI_API_KEY:", api_key)
client = genai.Client(api_key=api_key)

# Create your views here.
def home(request):
    return render(request, 'home.html')

def generate_image(request):
    if request.method == 'POST':
        body = json.loads(request.body)
        title = body.get('title')
        print("Title received:", title)

        # Split titles by comma and strip whitespace
        titles = [t.strip() for t in title.split(',')]
        generated_images = []

        for individual_title in titles:
            print(f"Generating image for: {individual_title}")
            
            prompt = (f"""Generate a high-quality, visually appealing featured image for a blog post titled "{individual_title}".
                      Do not include any text in the image. The image should be relevant to the title and engaging for readers.
                      just use Graphics/Illustrations/Abstract art, avoid using real-life images or photographs.
                      use icons, vectors highly relevant to the {individual_title}.
                      background should be simple white and not much cluttered and icons/vectors should be of purple,blue and green color scheme.
                      and the final image should be simple,minimalistic and professional""")
                      

            response = client.models.generate_content(
               model="gemini-2.5-flash-image",
               contents=[prompt],
            )

            for part in response.candidates[0].content.parts:
                if part.text is not None:
                    print(part.text)
                elif part.inline_data is not None:
                    image = Image.open(BytesIO(part.inline_data.data))
                    # Clean filename by replacing invalid characters
                    safe_filename = "".join(c for c in individual_title if c.isalnum() or c in (' ', '-', '_')).rstrip()

                    # Create blogImages directory if it doesn't exist
                    os.makedirs('blogImages', exist_ok=True)

                    # Save image to blogImages folder
                    image.save(f'blogImages/{safe_filename}.png')
                    generated_images.append(safe_filename)
        
        return JsonResponse({'status': 'success', 'generated_images': generated_images})