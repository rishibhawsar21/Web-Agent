🤖 Smart Web Scraper & AI Analyzer
This project is a "Smart" Python agent designed to crawl any target website. It extracts all internal webpages, links to documents (like PDFs, DOCX files), and uses the DeepSeek API to perform an AI-powered analysis of the homepage content.

This script is configured for "aggressive" mode, meaning it spoofs its identity to mimic a real Google Chrome browser. This allows it to bypass 403 Forbidden errors and scrape websites that typically block automated bots.

✨ Core Features
Deep Website Crawling: Starts from a single URL and crawls the entire site to discover all interconnected internal pages.
AI-Powered Analysis: Generates a clean, bullet-point summary of the scraped homepage content using the DeepSeek API.
Document Extraction: Identifies and lists not just webpages, but also links to documents like .pdf, .docx, .csv, and .xlsx.

"Browser-Like" Scraping: Uses a User-Agent that mimics a real Google Chrome browser, helping to avoid being blocked by website security (WAF).

Efficient & Safe:
Uses a MAX_PAGES_TO_VISIT limit to prevent infinite loops on massive sites.
Ignores URL fragments (#) to avoid scraping the same page multiple times.
Concise Reporting: Prints a clear report in the terminal after the crawl, including total webpages, total documents, and a grand total count.

⚙ How It Works
The agent operates in two main parts:
The Crawler (Scraper):
Uses the requests library to download the HTML of a webpage.
Uses BeautifulSoup4 to parse the HTML and extract all <a> (link) tags.
Classifies each link as a "page" or "document" and adds new pages to a queue to be crawled.

The AI Analyst (Analyzer):
After the crawl is complete, it extracts all the text from the starting page.
It sends this text, along with a specific prompt, to the DeepSeek API.
It formats the resulting summary from DeepSeek and displays it in the terminal.
