# 🚀 InsightStream – AI News Analyzer

An **AI-powered news intelligence pipeline** that automatically scrapes, filters, and analyzes real-time news articles using web scraping and Large Language Models (LLMs).

This project is designed to extract **relevant, recent (last 24 hours)** news from multiple sources, process the content, and generate structured insights such as sector classification.

---

## 📌 Features

* 🔍 **Automated Web Scraping**

  * Uses Playwright for dynamic website crawling
  * Extracts article links from multiple sections (news, tech, business, etc.)

* ⏱ **Smart Time Filtering**

  * Processes only **last 24 hours news**
  * Eliminates outdated content early in the pipeline

* 🧠 **AI-Powered Analysis**

  * Uses LLM to analyze article content
  * Extracts structured insights (sector, summary, etc.)

* 🏷 **Sector Classification**

  * Categorizes news into domains like:

    * Tech
    * Energy
    * Healthcare
    * Economy
    * Defence

* ⚡ **Efficient Processing**

  * Chunking with token optimization
  * Skips irrelevant or low-content data

---

## 🏗 Project Structure

```
project/
│
├── data_scraping_url.py      # Web scraper (Playwright)
├── call_llm.py              # LLM API handler
├── main.py                  # Main pipeline runner
├── requirements.txt
│
├── news_output.json         # Raw scraped data (auto-generated)
├── today_news.json          # Final analyzed output
```

---

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/your-username/InsightStream-AI-News-Analyzer.git
cd InsightStream-AI-News-Analyzer
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
playwright install
```

---

## ▶️ Usage

Run the complete pipeline:

```bash
python main.py
```

---

## 🔄 Pipeline Workflow

1. **Input URLs**

   * Accepts base URLs or article links

2. **Domain Extraction**

   * Extracts base domain from input

3. **Crawling**

   * Scrapes section pages (news, business, tech, etc.)

4. **Filtering**

   * Filters:

     * Article URLs
     * Keyword relevance
     * Last 24-hour timestamp

5. **Content Extraction**

   * Extracts title, timestamp, and article content

6. **Chunking**

   * Splits large text into manageable chunks

7. **LLM Processing**

   * Sends chunks to LLM for analysis

8. **Final Output**

   * Saves structured insights in:

     * `today_news.json`

---

## 📊 Output Format

Example:

```json
{
  "url": "https://example.com/article",
  "timestamp": "Apr 22, 2026, 06:32:00 AM",
  "analysis": {
    "sector": "Energy",
    "summary": "..."
  }
}
```

---

## 🧠 Technologies Used

* **Python**
* **Playwright** – Web scraping
* **LangChain** – Text splitting
* **tiktoken** – Token counting
* **LLM API** – Content analysis

---

## 🚀 Future Improvements

* 🔁 Real-time streaming pipeline
* 📊 News ranking & importance scoring
* 🧹 Duplicate article detection
* 🌐 Multi-source aggregation
* ⚡ FastAPI backend deployment
* 📈 Dashboard / UI visualization

---

## 🤝 Contribution

Contributions are welcome!

1. Fork the repository
2. Create a new branch
3. Make your changes
4. Submit a pull request

---

## 📜 License

This project is licensed under the **MIT License**.

---

## 👨‍💻 Author

**Dinesh Kumar**

---

## ⭐ Support

If you find this project useful:

👉 Star the repository
👉 Share it with others

---
