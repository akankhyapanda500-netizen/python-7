import logging
import concurrent.futures
from client import RobustScraperClient
from parser import BookParser
from pipeline import DataPipeline
from config import START_URL

logger = logging.getLogger(__name__)

class BookScraperOrchestrator:
    """
    Orchestrates the scraping process, managing pagination and concurrent detail parsing.
    """
    def __init__(self, max_workers=5):
        self.client = RobustScraperClient()
        self.pipeline = DataPipeline()
        self.max_workers = max_workers

    def scrape_book_details(self, book_url):
        """Fetches and parses a single book detail page."""
        try:
            response = self.client.get(book_url)
            book_data = BookParser.parse_book_detail(response.text, book_url)
            return book_data
        except Exception as e:
            logger.error(f"Failed to scrape book details for {book_url}: {e}")
            return None

    def run(self, max_pages=None, max_books=None):
        """
        Runs the scraper.
        :param max_pages: Maximum number of list pages to traverse.
        :param max_books: Maximum number of books to scrape.
        """
        logger.info("Starting book scraper...")
        
        current_url = START_URL
        book_urls = []
        page_count = 0

        # Step 1: Gather book URLs across pages (Pagination)
        while current_url:
            page_count += 1
            if max_pages and page_count > max_pages:
                logger.info(f"Reached page limit ({max_pages}). Stopping link collection.")
                break

            logger.info(f"Scraping list page {page_count}: {current_url}")
            try:
                response = self.client.get(current_url)
                links, next_url = BookParser.parse_book_list(response.text, current_url)
                
                book_urls.extend(links)
                logger.info(f"Found {len(links)} books on page {page_count}.")
                
                if max_books and len(book_urls) >= max_books:
                    book_urls = book_urls[:max_books]
                    logger.info(f"Reached book limit ({max_books}). Stopping link collection.")
                    break
                    
                current_url = next_url
            except Exception as e:
                logger.error(f"Error scraping list page {current_url}: {e}")
                break

        total_to_scrape = len(book_urls)
        logger.info(f"Total books to scrape: {total_to_scrape}")

        # Step 2: Scrape book details concurrently
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all scraping tasks
            future_to_url = {executor.submit(self.scrape_book_details, url): url for url in book_urls}
            
            completed_count = 0
            for future in concurrent.futures.as_completed(future_to_url):
                url = future_to_url[future]
                try:
                    book_data = future.result()
                    if book_data:
                        self.pipeline.add_item(book_data)
                        completed_count += 1
                        if completed_count % 10 == 0 or completed_count == total_to_scrape:
                            logger.info(f"Progress: {completed_count}/{total_to_scrape} books scraped.")
                except Exception as e:
                    logger.error(f"Exception occurred for {url}: {e}")

        # Step 3: Pipeline processing and saving
        df = self.pipeline.process_data()
        if not df.empty:
            csv_path, excel_path = self.pipeline.save_data(df)
            logger.info(f"Scraping completed. Data saved successfully.")
            return csv_path, excel_path
        else:
            logger.warning("No data scraped.")
            return None, None
