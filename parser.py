import re
import html
from urllib.parse import urljoin
import logging

logger = logging.getLogger(__name__)

class BookParser:
    """
    Parses HTML content from books.toscrape.com using standard library regex and html modules.
    No external dependencies (like beautifulsoup4) required.
    """
    
    @staticmethod
    def parse_book_list(html_content, base_url):
        """
        Parses a catalog/category list page.
        Returns a list of absolute URLs to book detail pages, and the URL of the next page if it exists.
        """
        # Find all product pod articles and extract the link
        # Format: <article class="product_pod"> ... <h3><a href="detail.html" ...
        # We search for the href inside h3 inside the article
        book_links = []
        
        # Regex to find product links
        # We can find all hrefs within product pods
        pods = re.findall(r'<article class="product_pod">.*?</article>', html_content, re.DOTALL)
        for pod in pods:
            link_match = re.search(r'<h3><a\s+[^>]*href="([^"]+)"', pod)
            if link_match:
                rel_url = link_match.group(1)
                # If the link starts with "../../../", urljoin will resolve it relative to base_url
                # Example: ../../../a-light-in-the-attic_1000/index.html
                # We need to make sure we clean up any extra catalog/ path if needed, urljoin handles relative paths perfectly.
                absolute_url = urljoin(base_url, rel_url)
                book_links.append(absolute_url)
                
        # Extract next page link
        # Format: <li class="next"><a href="page-2.html">next</a></li>
        next_page_url = None
        next_match = re.search(r'<li class="next"><a\s+[^>]*href="([^"]+)"', html_content)
        if next_match:
            next_page_url = urljoin(base_url, next_match.group(1))
                
        return book_links, next_page_url

    @staticmethod
    def parse_book_detail(html_content, book_url):
        """
        Parses a book detail page.
        Returns a dictionary of structured book information.
        """
        # 1. Title
        # Format: <h1>Title of Book</h1>
        title_match = re.search(r'<h1>(.*?)</h1>', html_content)
        title = html.unescape(title_match.group(1).strip()) if title_match else "Unknown"
        
        # 2. Rating
        # Format: <p class="star-rating Three">
        rating_match = re.search(r'<p class="star-rating\s+([^"]+)"', html_content)
        rating = rating_match.group(1).strip() if rating_match else "Zero"
        
        # 3. Description
        # Format: <div id="product_description" class="sub-header">...</div>\s*<p>Description text</p>
        desc_match = re.search(
            r'<div id="product_description"[^>]*>.*?</div>\s*<p>(.*?)</p>', 
            html_content, 
            re.DOTALL
        )
        description = html.unescape(desc_match.group(1).strip()) if desc_match else ""
            
        # 4. Product Information Table (UPC, Price, Stock, etc.)
        # We can extract all <tr><th>Key</th><td>Value</td></tr>
        table_rows = re.findall(r'<tr>\s*<th>(.*?)</th>\s*<td>(.*?)</td>\s*</tr>', html_content, re.DOTALL)
        table_data = {}
        for th, td in table_rows:
            key = html.unescape(th).strip().lower()
            val = html.unescape(td).strip()
            table_data[key] = val
                    
        # Extract fields from table data with safe defaults
        upc = table_data.get("upc", "N/A")
        price_excl_tax = table_data.get("price (excl. tax)", "£0.00")
        price_incl_tax = table_data.get("price (incl. tax)", "£0.00")
        tax = table_data.get("tax", "£0.00")
        availability_raw = table_data.get("availability", "In stock (0 available)")
        
        # Extract stock number from availability string (e.g. "In stock (19 available)")
        stock = 0
        stock_match = re.search(r"\((\d+)\s+available\)", availability_raw)
        if stock_match:
            stock = int(stock_match.group(1))
        elif "In stock" in availability_raw:
            stock = 1
            
        # 5. Category (from Breadcrumbs)
        # Format: <ul class="breadcrumb"> ... <li><a href="...">CategoryName</a></li> ... <li class="active">BookName</li>
        # The category is usually the item before the active book name.
        category = "Unknown"
        breadcrumb_match = re.search(r'<ul class="breadcrumb">(.*?)</ul>', html_content, re.DOTALL)
        if breadcrumb_match:
            breadcrumbs = re.findall(r'<li>\s*<a[^>]*>(.*?)</a>\s*</li>', breadcrumb_match.group(1), re.DOTALL)
            if len(breadcrumbs) >= 2:
                # Home -> Books -> [Category]
                category = html.unescape(breadcrumbs[-1]).strip()

        return {
            "url": book_url,
            "title": title,
            "category": category,
            "rating": rating,
            "upc": upc,
            "price_excl_tax": price_excl_tax,
            "price_incl_tax": price_incl_tax,
            "tax": tax,
            "stock": stock,
            "description": description
        }

