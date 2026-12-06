# Solar Price Tracker

Live demo: https://solar-price-tracker-buildbyzeeshan.streamlit.app/

A web app that scrapes solar product prices from a Pakistani online store, calculates discounts, and uses AI (Groq) to suggest the best deals.

## Screenshots

![Top 5 discounts chart](screenshots/chart.png)

![Products table](screenshots/table.png)

![Search and filter](screenshots/search.png)

![AI deal analysis](screenshots/ai.png)

## Features
- Web scraping with requests and BeautifulSoup
- Discount calculation and JSON storage
- Search, filter and sort with Pandas
- Top 5 discounts bar chart with Matplotlib
- AI deal analysis using the Groq API
- Error handling: retries, fallback data and clear error messages
- Web app built with Streamlit

## How to run
1. Install libraries: `python -m pip install -r requirements.txt`
2. Create a `.env` file with: `GROQ_API_KEY=your_key_here`
3. Get fresh data: `python Price_tracker.py`
4. Start the app: `python -m streamlit run app.py`

## Tech stack
Python, BeautifulSoup, Pandas, Matplotlib, Streamlit, Groq API