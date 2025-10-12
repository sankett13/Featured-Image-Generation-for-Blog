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
            transformik_prompt = (f"""
Create a high-quality, vector-style featured image for the blog post titled “{individual_title}”. No text or numerals.
Hard anchoring rule:

Extract the main keyword from the title and make the central, largest icon depict that keyword explicitly and unambiguously. The center icon must be the most prominent element by size, contrast, and position.
All secondary elements must directly support, extend, or contextualize the central keyword—no off-topic or generic icons.
Examples of strict anchoring:

Title: “Top 10 Tools for Video Scripting” → Central icon: script page + playhead/timeline/clapperboard or keyboard + timeline cursor. Supporting icons: microphone, storyboard frames, scene numbers, AI wand for assists—no unrelated media/SEO/gaming icons.
Title: “What is Link Building” → Central icon: chain link bridging two website cards. Supporting icons: outreach envelope, anchor text tag, mini-chart showing referral traffic—no PPC or generic social icons.
Title: “AI Automation for Marketing” → Central icon: gear + flow arrows + spark/AI node. Supporting icons: email, calendar, dashboard widgets, webhook symbol—no dev-only icons unless relevant.
Style and composition constraints:

Vector-only, clean geometry, no photorealism.
White background, 35–50% negative space.
Palette limited to purple, blue, and green for primary elements; neutrals as accents only.
Center composition with one dominant focal icon (largest by at least 20% vs any secondary).
2–5 secondary icons arranged in a subtle ring or balanced clusters; each must be semantically connected to the central keyword.
Use light depth cues only (thin strokes, soft inner shadows 5–8% opacity), no gradients, glow, or textures.
Semantic validation rules (to improve accuracy):

If any secondary element does not have a clear, first-order relationship to the central keyword, remove it.
Replace generic symbols with domain-specific ones (e.g., for scripting: timeline ruler, cue markers; for SEO: site structure nodes, SERP card).
Ensure action directionality: use thin arrows/lines only if they describe a real process tied to the keyword (e.g., “ideation → script → record → edit” for video scripting).
Hierarchy and clarity:

Central icon at exact center or slightly above center; secondary icons should never overlap or exceed 80% of the central icon’s size.
Maintain distinct separation between elements; no more than 7 total foreground elements.
Avoid ambiguous metaphors; prefer industry-recognized symbols.
Output specification:

Aspect ratio 3:2, size 2400×1600 px.
No logos, no watermarks, no brands.
Export with clean margins; no element clipped at edges.
Prompt insert variables (for robust control):

'{individual_title}'
'{{main_keyword}}' = extract from title (e.g., “Video Scripting”, “Link Building”, “SEO Automation”).
'{{supporting_concepts}}' = 2–5 concrete, first-order concepts tied to '{{main_keyword}}'.
One-line strict version (for generators that prefer compact prompts):

“Minimal vector featured image, white background; center a large icon explicitly depicting '{{main_keyword}}'; surround with 2–5 smaller icons only from '{{supporting_concepts}}' directly related to '{{main_keyword}}'; purple/blue/green palette; clean lines; no text; no photos; no gradients; 3:2 at 2400×1600; center icon largest and most contrasted; remove any element not semantically tied to '{{main_keyword}}'.”

""")

            
            optimence_prompt = (f"""
“Create a minimalist flat-design blog header illustration for the post titled ‘{individual_title}’, visually anchored to the core keyword extracted from the title (e.g., title: ‘What is Link Building’ → keyword: ‘Link Building’; title: ‘Top 10 Tools for Link Building’ → keyword: ‘Tools for Link Building’). Use a limited color palette of 2–4 hues with strong contrast and ample negative space to keep the scene uncluttered and calm. Incorporate digital/UI motifs such as browser frames, tabs, charts, graphs, interface cards, cursor pointers, link icons, or dashboard widgets, combined with one abstract symbolic object that metaphorically represents the keyword concept. Emphasize clean, precise linework, geometric forms, and gentle micro-shadows or subtle paper-like texture for depth, while maintaining a modern, slightly pixelated aesthetic in accents only. Use a single solid background color that complements the palette and improves legibility of the foreground shapes. Keep composition centered or rule-of-thirds aligned with a clear focal point; avoid heavy detail, gradients, glow, lens effects, or busy patterns. No text, numerals, or typography anywhere. Classic, approachable, and informative tone; not crowded. Deliver at 3:2 aspect ratio, 2400×1600.”
Optional controls:

Palette control: “Monochrome with one accent” or “Muted neutrals with one vivid accent.”octet+2​
Focal motif presets:
Link Building: chain/link icon interwoven with a browser tab and upward-trending mini-chart.theparrotgpt+1​
Tools for Link Building: compact toolset of minimal UI cards/icons arranged like a toolkit inside a browser frame.zapier+1​
Texture control: “Subtle paper grain at 8–12% opacity; no noise over UI edges.”openart+1​
Pixel accent: “Tiny pixel-step highlights on edges of icons only; keep overall vectors crisp.”openart+1​
Clutter guard: “Maximum 6 foreground elements; minimum 30% negative space.”bejamas+1​
Prompt structure guidance for consistency:

Style: “minimalist flat illustration, clean lines, limited palette, slight pixel accent”zapier+1​
Subject: “UI browser frame + abstract symbol tied to keyword”theparrotgpt+1​
Modifiers: “subtle texture, micro-shadows, geometric forms, no gradients, no text”bejamas+1​
Composition/Mood: “centered or rule-of-thirds, spacious, approachable, informative”openart+1​
Examples (drop-in):

“Minimalist flat illustration of a browser window with a chain-link icon forming the axis of a tiny bar chart; 3-color palette; solid teal background; clean lines; subtle paper texture; slight pixel-edge highlight on icons; no text; 3:2, 2400×1600.”bejamas+2​
“Minimalist UI toolkit scene: small cards for analytics, backlinks, and outreach arranged neatly within a browser frame; muted neutrals with one vivid accent; solid warm gray background; ample negative space; no gradients; no text; 3:2, 2400×1600.”octet+2​.""")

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
                    image.save(f'blogImages/{category}/{safe_filename}.png')
                    generated_images.append(f'{category}/{safe_filename}')
                    print(f"Image saved as blogImages/{category}/{safe_filename}.png")
        return JsonResponse({'status': 'success', 'generated_images': generated_images})