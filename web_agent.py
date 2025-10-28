import requests
from bs4 import BeautifulSoup
from openai import OpenAI
from collections import deque
from urllib.parse import urlparse, urljoin
from urllib import robotparser
import argparse
import time

# --- CONFIGURATION ---
DEEPSEEK_API_KEY = "YOUR_DEEPSEEK_API_KEY"  # Replace with your actual DeepSeek API key
MAX_PAGES_TO_VISIT = 500

# --- UPDATED USER-AGENT: This looks like a real browser ---
USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36'

DOCUMENT_EXTENSIONS = [
    '.pdf', '.docx', '.doc', '.xlsx', '.xls', 
    '.pptx', '.ppt', '.txt', '.csv', '.zip', '.rar'
]

# --- AI ANALYSIS FUNCTION (No changes needed) ---
def analyze_content_with_deepseek(content: str, prompt_instruction: str) -> str:
    # ... (ye function jaisa hai waisa hi rahega, koi badlav nahi)
    if not DEEPSEEK_API_KEY or DEEPSEEK_API_KEY == "YOUR_DEEPSEEK_API_KEY":
        return "Error: DeepSeek API key is not configured. Please set it in the script."
    try:
        client = OpenAI(api_key=DEEPSEEK_API_KEY, base_url="Enter url here")
        truncated_content = content[:15000]
        messages = [
            {"role": "system", "content": "You are a helpful AI assistant that analyzes web page content."},
            {"role": "user", "content": f"{prompt_instruction}:\n\n---\n\n{truncated_content}"}
        ]
        response = client.chat.completions.create(model="deepseek-chat", messages=messages, max_tokens=1024, temperature=0.7)
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"An error occurred while contacting the DeepSeek API: {e}"

# --- WEB CRAWLER FUNCTIONS ---
def get_page_content(url: str) -> str | None:
    try:
        headers = {'User-Agent': USER_AGENT}
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        if 'text/html' in response.headers.get('Content-Type', ''):
            return response.text
        else:
            print(f"  [i] Skipped non-HTML content at {url}")
            return None
    except requests.RequestException as e:
        print(f"  [!] Could not fetch {url}: {e}")
        return None

def extract_links(html_content: str, base_url: str) -> tuple[set, set]:
    soup = BeautifulSoup(html_content, 'html.parser')
    page_links, doc_links = set(), set()
    base_domain = urlparse(base_url).netloc
    for a_tag in soup.find_all('a', href=True):
        href = a_tag['href']
        if not href: continue
        full_url = urljoin(base_url, href).split('#')[0]
        if urlparse(full_url).netloc != base_domain:
            continue
        if any(full_url.lower().endswith(ext) for ext in DOCUMENT_EXTENSIONS):
            doc_links.add(full_url)
        else:
            page_links.add(full_url)
    return page_links, doc_links

def crawl_website(start_url: str):
    # --- NOTE: We are temporarily disabling the robots.txt check for this specific website ---
    # parsed_start_url = urlparse(start_url)
    # robots_url = f"{parsed_start_url.scheme}://{parsed_start_url.netloc}/robots.txt"
    # rp = robotparser.RobotFileParser()
    # rp.set_url(robots_url)
    # try:
    #     print(f"[i] Checking for rules at: {robots_url}")
    #     rp.read()
    # except Exception as e:
    #     print(f"  [!] Could not read robots.txt: {e}")

    urls_to_visit = deque([start_url])
    visited_urls, found_pages, found_docs = set(), set(), set()
    
    print(f"--- Starting Aggressive Crawl of {start_url} (Limit: {MAX_PAGES_TO_VISIT} pages) ---")

    while urls_to_visit and len(visited_urls) < MAX_PAGES_TO_VISIT:
        current_url = urls_to_visit.popleft().rstrip('/')

        if current_url in visited_urls:
            continue
        
        # --- Temporarily disabled this check ---
        # if not rp.can_fetch(USER_AGENT, current_url):
        #     print(f"  [!] Skipped (disallowed by robots.txt): {current_url}")
        #     continue

        print(f"[*] Scraping page [{len(visited_urls)+1}/{MAX_PAGES_TO_VISIT}]: {current_url}")
        visited_urls.add(current_url)
        
        html = get_page_content(current_url)
        
        if html:
            found_pages.add(current_url)
            try:
                page_links, doc_links = extract_links(html, current_url)
                found_docs.update(doc_links)
                for link in page_links:
                    if link.rstrip('/') not in visited_urls:
                        urls_to_visit.append(link)
            except Exception as e:
                print(f"  [!] Could not parse links from {current_url}: {e}")

        time.sleep(0.5)

    # --- FINAL REPORT ---
    print("\n--- Crawl Complete ---")
    total_found = len(found_pages) + len(found_docs)
    print(f"[*] Total Webpages Found: {len(found_pages)}")
    for page in sorted(list(found_pages)): print(f"  - {page}")
    print(f"\n[*] Total Documents Found: {len(found_docs)}")
    if not found_docs: print("  - None")
    else:
        for doc in sorted(list(found_docs)): print(f"  - {doc}")
    print("\n-------------------------------------")
    print(f"[*] GRAND TOTAL Items Found: {total_found}")
    print("-------------------------------------")
            
    # ... (AI Analysis part remains the same)
    print("\n--- AI Analysis of Starting Page ---")
    print(f"[*] Analyzing content from: {start_url}")
    start_page_html = get_page_content(start_url)
    if start_page_html:
        soup = BeautifulSoup(start_page_html, 'html.parser')
        start_page_text = soup.get_text(separator=' ', strip=True)
        prompt = "Summarize the following web page content into a few key bullet points. Identify the main purpose of the page."
        summary = analyze_content_with_deepseek(start_page_text, prompt)
        print("\n[DeepSeek Analysis Result]\n")
        print(summary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="An aggressive web scraping and analysis agent using DeepSeek.")
    parser.add_argument("url", help="The starting URL of the website to crawl.")
    args = parser.parse_args()
    crawl_website(args.url)