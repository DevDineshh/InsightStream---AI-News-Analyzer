import json
from datetime import datetime, timedelta, UTC
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright

# -----------------------------
# 🎯 SECTOR KEYWORDS
# -----------------------------
SECTOR_KEYWORDS = {
    "Aerospace & Defence": ["defence","military","war","iaf","hal"],
    "Energy": ["oil","gas","energy","fuel"],
    "HR": ["jobs","hiring","employment"],
    "Healthcare": ["health","pharma","hospital","healthcare"],
    "ICT": ["telecom","network","ict"],
    "Manufacturing": ["manufacturing","industry","auto"],
    "Tax & Tariffs": ["tariff","tax"],
    "International": ["global","world","international"],
    "Tech": ["ai","technology","startup","tech"],
    "Business": ["business","corporate"],
    "Economy": ["economy","inflation","rbi","economic","market"]
}

def match_sector(text):
    text = text.lower()
    for sector, keywords in SECTOR_KEYWORDS.items():
        for kw in keywords:
            if kw in text:
                return sector
    return None


def is_recent(timestamp):
    try:
        dt = datetime.fromisoformat(timestamp[:19])
        return dt >= datetime.now(UTC) - timedelta(hours=24)
    except:
        return True


def get_base_url(url):
    parsed = urlparse(url)
    return f"{parsed.scheme}://{parsed.netloc}"

def safe_goto(page, url):
    try:
        page.goto(url, timeout=60000, wait_until="domcontentloaded")
        page.wait_for_timeout(2000)

        if "defaultinterstitial" in page.url:
            return False

        return True
    except:
        return False


def is_article_url(url):
    url = url.lower()

    if any(x in url for x in [
        "epaper", "multimedia", "video", "videoshow",
        "photostory", "slideshow", "liveblog", "podcast"
    ]):
        return False

    return any(x in url for x in [
        "/articleshow", ".cms", "/article/", "/story/"
    ])


def is_relevant(url, text):
    combined = (url + " " + text).lower()
    return any(kw in combined for kws in SECTOR_KEYWORDS.values() for kw in kws)


def get_section_urls(base):
    return [
        f"{base}/news",
        f"{base}/business",
        f"{base}/tech",
        f"{base}/industry",
        f"{base}/economy",
        f"{base}/category",
        f"{base}/healthcare",
        f"{base}/market",
    ]

def extract_links(page, url):
    print(f"\n🌐 Crawling: {url}")

    if not safe_goto(page, url):
        return []

    for _ in range(3):
        page.mouse.wheel(0, 4000)
        page.wait_for_timeout(1000)

    links = page.evaluate("""
    () => {
        let results = [];
        document.querySelectorAll("a[href]").forEach(a => {
            let href = a.href;
            let text = (a.innerText || "").trim();

            if (href && href.startsWith("http")) {
                results.push({url: href, text: text});
            }
        });
        return results;
    }
    """)

    seen = set()
    out = []

    for l in links:
        if l["url"] not in seen:
            seen.add(l["url"])
            out.append(l)

    return out


SECTION_SELECTORS = [
    "article","section","div[itemprop='articleBody']",
    "div.story-content","div.artText","div.main-content","body"
]

VALID_TAGS = ["p","h1","h2","h3","h4","li","blockquote","span"]


def scrape_page(page, url):
    try:
        print(f"📰 Scraping: {url}")

        if not safe_goto(page, url):
            return None

        if not page.locator("h1").count():
            return None

        container = "body"
        for sel in SECTION_SELECTORS:
            try:
                page.wait_for_selector(sel, timeout=2000)
                container = sel
                break
            except:
                continue

        title = page.evaluate("""() => document.querySelector("h1")?.innerText || document.title""")

        timestamp = page.evaluate("""
        () => {
            let t1 = document.querySelector('meta[property="article:published_time"]');
            let t2 = document.querySelector('time');
            return t1?.content || t2?.innerText || "";
        }
        """)

        content = page.evaluate(f"""
        () => {{
            let output = [];
            let c = document.querySelector("{container}");
            if (!c) return "";

            function walk(node) {{
                node.childNodes.forEach(ch => {{
                    if (ch.nodeType === Node.TEXT_NODE) {{
                        let t = ch.textContent.trim();
                        if (t.length > 20) output.push(t);
                    }} else if (ch.nodeType === Node.ELEMENT_NODE) {{
                        let tag = ch.tagName.toLowerCase();
                        if ({VALID_TAGS}.includes(tag)) {{
                            let t = ch.innerText?.trim();
                            if (t) output.push(t);
                        }}
                        walk(ch);
                    }}
                }});
            }}

            walk(c);
            return [...new Set(output)].join("\\n");
        }}
        """)

        clean = [x.strip() for x in content.split("\n") if len(x) > 20]

        return {
            "url": url,
            "title": title,
            "timestamp": timestamp,
            "content": "\n".join(clean)
        }

    except:
        return None


def run_scraper(urls, max_links=1000):

    all_data = []
    visited = set()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        # 🔥 STEP 1: deduplicate base domains
        base_map = {}

        for u in urls:
            base = get_base_url(u)
            base_map.setdefault(base, []).append(u)

        # 🔥 STEP 2: crawl EACH base only once
        for base, input_urls in base_map.items():

            print(f"\n🌍 CRAWLING BASE ONCE: {base}")

            section_pages = get_section_urls(base)

            all_links = []

            for sec in section_pages:
                links = extract_links(page, sec)
                all_links.extend(links)

            print(f"🔗 Total links: {len(all_links)}")

            # STEP 3: filter links
            filtered = []

            for l in all_links:
                url = l["url"]
                text = l["text"]

                if not is_article_url(url):
                    continue

                if not is_relevant(url, text):
                    continue

                filtered.append(url)

            print(f"🎯 Filtered links: {len(filtered)}")

            # STEP 4: scrape once per base result set
            for url in filtered[:max_links]:

                if url in visited:
                    continue
                visited.add(url)

                data = scrape_page(page, url)
                if not data:
                    continue

                if not is_recent(data["timestamp"]):
                    continue

                sector = match_sector(data["title"] + " " + data["content"])
                if not sector:
                    continue

                data["category"] = sector
                print("✅", sector)

                all_data.append(data)

        browser.close()
    # save the context to a JSON file
    with open("news_output.json", "w", encoding="utf-8") as f:
        json.dump(all_data, f, indent=4, ensure_ascii=False)

    print(f"\n🎉 DONE — {len(all_data)} articles saved")
    
    
# -----------------------------
# RUN
# -----------------------------
# if __name__ == "__main__":
#     urls = [
#         "https://economictimes.indiatimes.com/industry/energy/oil-gas/let-oil-prices-hurt-imf-doesnt-want-govt-to-protect-consumers-subsidise-economic-impact-from-iran-war/articleshow/130303259.cms","https://simpleflying.com/"
#     ]

#     run_scraper(urls)