# Project 7: Industry-Oriented Python Web Scraping and Data Extraction System

A professional, modular, and robust Python-based web scraping system designed to extract, clean, structure, and store data from websites. Built using `requests`, `BeautifulSoup4`, and `pandas`.

## Features
- **Robust HTTP Client**: Implements User-Agent rotation, automatic retries with exponential backoff, and respectful rate limiting.
- **Concurrent Scraping**: Employs a multi-threaded design (`ThreadPoolExecutor`) to fetch product detail pages concurrently, drastically improving speed.
- **Data Pipeline**: Cleans scraped raw text, parses price values to floats, maps textual ratings to integers, and structures data into a clean tabular format.
- **Dual Formats Export**: Automatically saves structured data to both **CSV** and **Excel** (`.xlsx`) formats.
- **Fully Documented & Logging**: Writes execution logs to `scraper.log` for debugging and audits.

## Project Structure
```
py project 7/
│
├── config.py             # Global configurations (User-agents, timeout, limits, paths)
├── client.py             # Custom requests client with retry mechanism & rate limiting
├── parser.py             # BeautifulSoup parsing logic for Book List and Book Details
├── pipeline.py           # Pandas-based cleaning, structuring, and file exporting
├── scraper.py            # Main orchestrator managing pagination and threads
├── main.py               # CLI entry point to configure and run the scraper
├── requirements.txt      # Third-party python dependencies
└── README.md             # Project documentation
```

## Setup & Installation

1. Install the required Python packages:
   ```bash
   pip install -r requirements.txt
   ```

2. Run the scraper using the CLI:
   ```bash
   python main.py --pages 3 --books 50 --workers 5
   ```

### CLI Arguments
- `--pages`: Maximum list pages to crawl (default: 3).
- `--books`: Maximum books to scrape (default: 50).
- `--workers`: Number of parallel threads to use (default: 5).

## Ethical Scraping Practices
This system was built with ethical best practices in mind:
1. **Rate Limiting**: It introduces a delay between requests (configured via `REQUEST_DELAY` in `config.py`) to avoid overloading target servers.
2. **User-Agent Rotation**: Uses standard browser User-Agents to prevent request blockages while maintaining transparency.
3. **Target Selection**: Uses `books.toscrape.com`, which is explicitly hosting sandbox environments for scraping practice.
