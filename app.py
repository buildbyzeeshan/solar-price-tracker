import json
import os
import textwrap

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

MODEL = "openai/gpt-oss-120b"
BG_COLOR = "#F0F6FF"
BAR_COLOR = "#E8590C"
REQUIRED_COLUMNS = {"title", "sale_price", "old_price", "discount_percent"}


def get_api_key():
    try:
        return st.secrets["GROQ_API_KEY"]
    except Exception:
        return os.getenv("GROQ_API_KEY")


def get_ai_deals(products, api_key):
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
- Use only the data given. Do not invent prices or predict future discounts.
- Keep the answer short and simple.

Products data:
{json.dumps(products, indent=2)}
"""
    client = Groq(api_key=api_key)
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
    )
    return response.choices[0].message.content


def make_chart(top5):
    labels = [textwrap.fill(title[:40], 14) for title in top5["title"]]
    values = top5["discount_percent"]

    fig, ax = plt.subplots(figsize=(9, 5))
    fig.patch.set_facecolor(BG_COLOR)
    ax.set_facecolor("white")

    bars = ax.bar(labels, values, color=BAR_COLOR, width=0.6)
    ax.bar_label(bars, fmt="%.1f%%", padding=3, fontsize=10, fontweight="bold")

    ax.set_ylabel("Discount %")
    ax.set_ylim(0, max(max(values), 1) * 1.2)
    ax.tick_params(axis="x", labelsize=8)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    return fig


st.title("Solar Price Tracker")

try:
    with open("products.json", "r", encoding="utf-8") as f:
        products = json.load(f)
except FileNotFoundError:
    st.error("products.json not found. Run Price_tracker.py first.")
    st.stop()
except json.JSONDecodeError:
    st.error("products.json is damaged. Run Price_tracker.py again.")
    st.stop()

if not products:
    st.warning("products.json is empty. Run Price_tracker.py again.")
    st.stop()

df = pd.DataFrame(products)

if not REQUIRED_COLUMNS.issubset(df.columns):
    st.error("products.json has missing fields. Run Price_tracker.py again.")
    st.stop()

col1, col2, col3 = st.columns(3)
col1.metric("Total products", len(df))
col2.metric("On sale", int((df["discount_percent"] > 0).sum()))
col3.metric("Best discount", f"{df['discount_percent'].max()}%")

with st.container(border=True):
    st.subheader("Search and filter")
    search = st.text_input("Search product name")
    left, right = st.columns(2)
    show = left.selectbox("Show", ["All products", "Only products on sale"])
    sort_by = right.selectbox(
        "Sort by",
        ["Highest discount", "Lowest price", "Highest price"],
    )

filtered = df.copy()

if search:
    filtered = filtered[filtered["title"].str.contains(search, case=False)]

if show == "Only products on sale":
    filtered = filtered[filtered["discount_percent"] > 0]

if sort_by == "Highest discount":
    filtered = filtered.sort_values("discount_percent", ascending=False)
elif sort_by == "Lowest price":
    filtered = filtered.sort_values("sale_price", ascending=True)
else:
    filtered = filtered.sort_values("sale_price", ascending=False)

with st.container(border=True):
    st.subheader("Products")
    st.write("Products found:", len(filtered))
    if filtered.empty:
        st.warning("No products match your search.")
    else:
        st.dataframe(filtered, use_container_width=True)

if not filtered.empty:
    with st.container(border=True):
        st.subheader("Top 5 discounts")
        top5 = filtered.sort_values("discount_percent", ascending=False).head(5)
        st.pyplot(make_chart(top5))

with st.container(border=True):
    st.subheader("AI deal analysis")
    if st.button("Find best deals with AI"):
        api_key = get_api_key()
        if api_key is None:
            st.error("API key not found. Check your .env file.")
        else:
            with st.spinner("AI is analysing the deals..."):
                try:
                    answer = get_ai_deals(products, api_key)
                    st.write(answer)
                except Exception as e:
                    st.error(f"AI request failed: {e}")