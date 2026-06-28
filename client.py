import time
import random
import logging
import requests
from urllib3.util import Retry
from requests.adapters import HTTPAdapter
from config import USER_AGENTS, TIMEOUT, MAX_RETRIES, BACKOFF_FACTOR, REQUEST_DELAY

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("scraper.log", encoding="utf-8")
    ]
)
logger = logging.getLogger(__name__)

class RobustScraperClient:
    """
    A robust HTTP client wrapper using requests.Session.
    Implements automatic retries, backoff, rate limiting, and User-Agent rotation.
    """
    def __init__(self):
        self.session = requests.Session()
        
        # Configure retry strategy
        retry_strategy = Retry(
            total=MAX_RETRIES,
            backoff_factor=BACKOFF_FACTOR,
            status_forcelist=[429, 500, 502, 503, 504],
            raise_on_status=False
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)
        
        self.last_request_time = 0.0

    def _apply_rate_limit(self):
        """Ensures a minimum delay between requests to be polite."""
        elapsed = time.time() - self.last_request_time
        if elapsed < REQUEST_DELAY:
            sleep_time = REQUEST_DELAY - elapsed
            time.sleep(sleep_time)

    def get(self, url, **kwargs):
        """
        Performs a GET request with User-Agent rotation, rate limiting, and error handling.
        """
        self._apply_rate_limit()
        
        # Rotate User-Agent
        headers = kwargs.pop("headers", {})
        headers["User-Agent"] = random.choice(USER_AGENTS)
        
        # Set default timeout if not provided
        if "timeout" not in kwargs:
            kwargs["timeout"] = TIMEOUT

        logger.info(f"Fetching URL: {url}")
        try:
            response = self.session.get(url, headers=headers, **kwargs)
            self.last_request_time = time.time()
            
            # Check for HTTP errors (raise if we want to handle them explicitly)
            response.raise_for_status()
            return response
        except requests.exceptions.HTTPError as http_err:
            logger.error(f"HTTP error occurred: {http_err} for URL: {url}")
            raise
        except requests.exceptions.ConnectionError as conn_err:
            logger.error(f"Connection error occurred: {conn_err} for URL: {url}")
            raise
        except requests.exceptions.Timeout as timeout_err:
            logger.error(f"Timeout error occurred: {timeout_err} for URL: {url}")
            raise
        except requests.exceptions.RequestException as req_err:
            logger.error(f"An error occurred during request: {req_err} for URL: {url}")
            raise
