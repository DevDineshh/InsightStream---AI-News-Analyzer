import json
import os
import re
from groq import Groq

# Initialize Groq client
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))


def analyze_article(context: str,title: str, timestamp: str = "", url: str = "") -> dict:
    print(f"\n🔍 Analyzing: {url}")
    print(f"🕒 Timestamp: {timestamp}")
    print(f"📄 Content length: {len(context)} characters")

    # Skip empty content
    if not context.strip():
        return {
            "url": url,
            "timestamp": timestamp,
            "analysis": {
                "sector": "unknown",
                "Article_title": "Empty Content",
                "Article_content": None
            }
        }

    try:
        # 🔥 Groq API Call
        response = client.chat.completions.create(
            model="qwen/qwen3-32b",
            messages=[
                {
                    "role": "system",
                    "content": """
                    You are a professional news analyst AI.

                    Your mission:
                    - Read the article content and its title carefully.
                    - Identify the most relevant sector directly from the article content.
                    - get the information from the article based on  its title only in a factual, positive, constructive, and forward-looking way.
                    - Create a concise Article title that reflects the article’s main point.

                    Strict Rules:
                    - Sector must be chosen ONLY from: Aerospace & Defence, Energy, HR, Healthcare, ICT, Manufacturing, Tax & Tariffs, International, Tech, Business, Economy.
                    - Do not invent information. Use only what is present in the article.
                    - Avoid sports, entertainment, adult content, and any negative or anti-India/US content. If the article belongs to these categories or contains negative/anti-India/US framing, return null values for all fields.
                    - Emphasize cooperation, innovation, diplomacy, growth, or development.
                    - Keep summaries clear, professional, and optimistic.
                    - Output must be valid JSON only.

                    Return JSON in this exact format:
                    {
                        "sector": "<one of the listed sectors>",
                        "Article_title": "<short, clear title >",
                        "Article_content": "<positive, constructive article content or null>"
                    }
                """
                },
                {
                    "role": "user",
                    "content": f"Timestamp: {timestamp}\nURL: {url}\ntitle: {title}\n\nArticle:\n{context}"
                }
            ],
            temperature=0
        )

        print("✅ API CALL SUCCESS")
        print("📦 Choices:", len(response.choices))

        output = response.choices[0].message.content.strip()

        print("\n================ MODEL OUTPUT START ================\n")
        print(output)
        print("\n================ MODEL OUTPUT END ==================\n")

        # 🔧 FIX: Extract JSON only
        try:
            json_match = re.search(r'\{.*\}', output, re.DOTALL)

            if json_match:
                cleaned_output = json_match.group(0)
                print("✅ Extracted JSON:\n", cleaned_output)

                parsed = json.loads(cleaned_output)
            else:
                raise ValueError("No JSON found in output")

        except Exception as e:
            print(f"⚠️ JSON parsing failed: {e}")
            parsed = {
                "sector": "unknown",
                "Article_title": "Parsing Error",
                "Article_content": output
            }

    except Exception as e:
        print(f"❌ API call failed: {e}")
        parsed = {
            "sector": "unknown",
            "Article_title": "API Error",
            "Article_content": None
        }

    print("✅ FINAL PARSED OUTPUT:", parsed)

    return {
        "url": url,
        "timestamp": timestamp,
        "analysis": parsed
    }


# # =========================
# # 🔁 MAIN EXECUTION
# # =========================

# def main():
#     input_file = "news_output.json"
#     output_file = "new_final_output.json"

#     # Load articles
#     try:
#         with open(input_file, "r", encoding="utf-8") as f:
#             articles = json.load(f)
#         print(f"📥 Loaded {len(articles)} articles")
#     except Exception as e:
#         print(f"❌ Failed to load input file: {e}")
#         return

#     results = []

#     for i, article in enumerate(articles):
#         print(f"\n🚀 Processing article {i+1}/{len(articles)}")

#         result = analyze_article(
#             context=article.get("content", ""),
#             timestamp=article.get("timestamp", ""),
#             url=article.get("url", "")
#         )

#         results.append(result)

#     # Save results
#     try:
#         with open(output_file, "w", encoding="utf-8") as f:
#             json.dump(results, f, indent=4, ensure_ascii=False)
#         print(f"\n✅ Processing Completed! Output saved to {output_file}")
#     except Exception as e:
#         print(f"❌ Failed to save output: {e}")


# # =========================
# # ▶️ RUN
# # =========================

# if __name__ == "__main__":
#     main()