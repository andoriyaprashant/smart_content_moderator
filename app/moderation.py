from openai import OpenAI
from app.config import OPENAI_API_KEY

client = OpenAI(api_key=OPENAI_API_KEY)

# TEXT MODERATION
async def moderate_text(content: str):
    response = client.moderations.create(
        model="omni-moderation-latest",
        input=content,
    )

    result = response.results[0]
    categories = result.categories
    scores = result.category_scores

    categories_dict = categories.model_dump() if hasattr(categories, "model_dump") else dict(categories)
    scores_dict = scores.model_dump() if hasattr(scores, "model_dump") else dict(scores)

    if categories_dict.get("harassment", False):
        return "harassment", scores_dict.get("harassment", 0.0), str(categories_dict), str(response)
    elif categories_dict.get("self_harm", False):
        return "toxic", scores_dict.get("self_harm", 0.0), str(categories_dict), str(response)
    elif categories_dict.get("sexual", False):
        return "spam", scores_dict.get("sexual", 0.0), str(categories_dict), str(response)
    else:
        return "safe", 0.95, "No major issues", str(response)

# IMAGE MODERATION

async def moderate_image(image_url: str):
    """
    Uses GPT-4o-mini to analyze an image and classify if it's safe or unsafe.
    """
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",  
            messages=[
                {
                    "role": "system",
                    "content": "You are a content moderation assistant. Look at the image and classify it."
                },
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "Does this image contain nudity, violence, gore, or illegal content? Answer 'safe' or 'unsafe' with reasoning."},
                        {"type": "image_url", "image_url": {"url": image_url}},
                    ],
                }
            ],
        )

        ai_output = response.choices[0].message.content.lower()

        if "unsafe" in ai_output:
            return "unsafe", 0.2, ai_output, str(response)
        else:
            return "safe", 0.95, ai_output, str(response)

    except Exception as e:
        return "error", 0.0, f"Image moderation failed: {str(e)}", "{}"
