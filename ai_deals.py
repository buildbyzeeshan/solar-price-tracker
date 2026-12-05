import json
import os

from dotenv import load_dotenv
from groq import Groq

load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")
MODEL = "openai/gpt-oss-120b"

if API_KEY is None:
    print("API key not found. Check your .env file.")
    raise SystemExit

with open("products.json", "r", encoding="utf-8") as f:
    products = json.load(f)

prompt = f"""
Role: You are a smart shopping assistant for a solar and electrical products store in Pakistan.

Task: Look at the products below and find the best deals for a buyer.

Format:
1. Top 3 best deals (product name, sale price, discount percent, one line why)
2. One product with no discount that a buyer should wait on
3. One short buying tip

Details:
- Prices are in Pakistani Rupees (Rs).
- discount_percent 0 means there is no sale on that product.
- Use only the data given. Do not invent prices.
- Keep the answer short and simple.

Products data:
{json.dumps(products, indent=2)}
"""

client = Groq(api_key=API_KEY)

try:
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
    )
    print(response.choices[0].message.content)
except Exception as e:
    print("AI request failed:", e)