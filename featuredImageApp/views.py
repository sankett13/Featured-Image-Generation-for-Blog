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
        category = body.get('category')
        print("Title received:", title)
        print("Category received:", category)

        # Split titles by comma and strip whitespace
        titles = [t.strip() for t in title.split(',')]
        generated_images = []
        
        for individual_title in titles:
            print(f"Generating image for: {individual_title}")
            transformik_prompt = (f"""Generate a high-quality, visually appealing featured image for a blog post titled "{individual_title}".

Do not include any text in the image.
The image should clearly and descriptively represent the main concept or theme of the title through visual metaphors, icons, or symbolic illustrations.
Use graphics, vector-style illustrations, or abstract conceptual art — avoid real-life photos.
Include elements that visually convey the topic, for example: relevant symbols, tools, technology icons, workflows, or human/abstract figures in action (if applicable).
Maintain a clean white background with minimal clutter.
Use a consistent color palette of purple, blue, and green tones for the main icons or illustrations.
The final image should look simple, minimalistic, professional, and contextually descriptive — making it easy for viewers to understand what the blog post is about at a glance.
The middle icon should be extremely relevant to the main keyword of the topic, ex: if the topic is "Top 10 AI Tools for SEO", keyword is SEO""")
            
            optimence_prompt = (f"""A minimalist, flat-design illustration in a limited color palette for a blog post titled '{individual_title}'. The image should visually represent the core theme of the title, using digital elements like web browsers, charts, or UI components, combined with abstract symbols or objects. Emphasize clean lines, subtle textures, and a modern, slightly pixelated aesthetic. The background should be a solid, complementary color. The overall feeling should be approachable and informative.Do not use any text in the image.""")
            if category == "Optimence":
                prompt = optimence_prompt
            else:
                prompt = transformik_prompt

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