import argparse
import time
import sys
from scraper import BookScraperOrchestrator

def main():
    parser = argparse.ArgumentParser(
        description="Industry-Oriented Python Web Scraping and Data Extraction System"
    )
    parser.add_argument(
        "--pages", 
        type=int, 
        default=3, 
        help="Maximum list pages to scrape (default: 3 for demo, set higher for full crawl)"
    )
    parser.add_argument(
        "--books", 
        type=int, 
        default=50, 
        help="Maximum books to scrape (default: 50)"
    )
    parser.add_argument(
        "--workers", 
        type=int, 
        default=5, 
        help="Number of concurrent scraper threads (default: 5)"
    )
    
    args = parser.parse_args()

    print("=" * 60)
    print("  Web Scraping & Data Extraction System - Books to Scrape")
    print("=" * 60)
    print(f"Target URL:  http://books.toscrape.com/")
    print(f"Max Pages:   {args.pages}")
    print(f"Max Books:   {args.books}")
    print(f"Workers:     {args.workers}")
    print("-" * 60)

    start_time = time.time()
    
    orchestrator = BookScraperOrchestrator(max_workers=args.workers)
    csv_path, excel_path = orchestrator.run(max_pages=args.pages, max_books=args.books)
    
    elapsed_time = time.time() - start_time
    
    print("-" * 60)
    if csv_path and excel_path:
        print("Scraping completed successfully!")
        print(f"Time Taken:  {elapsed_time:.2f} seconds")
        print(f"CSV Output:  {csv_path}")
        print(f"Excel Output:{excel_path}")
    else:
        print("Scraping failed or no data was extracted. Check scraper.log for details.")
    print("=" * 60)

if __name__ == "__main__":
    main()
