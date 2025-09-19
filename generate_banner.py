import os
import fal_client
import requests

os.environ['FAL_KEY'] = 'd3d6ca9e-45ee-4215-9f78-bc1101c8d47f:a7c5379c742cf6312cc09e80d82a51de'

PROMPT = (
    "Wide panoramic dark scene, matte black stealth military-grade underground bunker corridor, "
    "angular low-polygon geometric shapes scattered around, corroded metal panels and tangled cables on the floor, "
    "deep purple accent lighting casting soft reflections on wet asphalt ground, "
    "a mechanical black panther silhouette walking forward in the distance with glowing purple eyes, "
    "dark atmosphere, industrial cybernoir aesthetic, cinematic wide shot, "
    "high quality 3D render, moody volumetric fog, 3:1 aspect ratio banner"
)

NEGATIVE = (
    "cute, kawaii, photorealistic, cartoon, anime, childish, bright colors, "
    "white background, neon, text, watermark, signature, blurry, low quality, "
    "cyberpunk neon signs, happy, cheerful"
)

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))

def generate_banner():
    print("Generating banner image via fal.ai Flux Pro...")

    result = fal_client.subscribe(
        "fal-ai/flux-pro/v1.1",
        arguments={
            "prompt": PROMPT,
            "negative_prompt": NEGATIVE,
            "image_size": "landscape_16_9",
            "num_inference_steps": 28,
            "guidance_scale": 3.5,
            "num_images": 1,
            "safety_tolerance": "5",
        }
    )

    image_url = result["images"][0]["url"]
    print(f"Image generated: {image_url}")

    response = requests.get(image_url)
    output_path = os.path.join(OUTPUT_DIR, "banner.png")

    with open(output_path, "wb") as f:
        f.write(response.content)

    txt_path = os.path.join(OUTPUT_DIR, "banner.txt")
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(f"[Model]: fal-ai/flux-pro/v1.1\n")
        f.write(f"[Prompt]: {PROMPT}\n")
        f.write(f"[Negative Prompt]: {NEGATIVE}\n")
        f.write(f"[Size]: landscape_16_9\n")

    # Convert to actual PNG using Pillow
    try:
        from PIL import Image
        img = Image.open(output_path)
        img = img.convert("RGBA")
        img.save(output_path, "PNG")
        print(f"Verified and saved as PNG: {output_path}")
    except ImportError:
        print(f"Pillow not installed, saved raw: {output_path}")

    print(f"Prompt saved to: {txt_path}")
    print("Done!")


if __name__ == "__main__":
    generate_banner()

<!-- 05cbe584 -->

<!-- 16d4af21 -->

<!-- 6b659328 -->

<!-- 8a19aaa3 -->
