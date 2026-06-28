import os
import pandas as pd
import logging
from config import OUTPUT_DIR, CSV_FILENAME, EXCEL_FILENAME

logger = logging.getLogger(__name__)

class DataPipeline:
    """
    Cleans, validates, and stores scraped data.
    """
    
    RATING_MAP = {
        "one": 1,
        "two": 2,
        "three": 3,
        "four": 4,
        "five": 5,
        "zero": 0
    }

    def __init__(self):
        self.scraped_data = []

    def add_item(self, item):
        """Adds a raw item to the pipeline."""
        if item:
            self.scraped_data.append(item)

    def _clean_price(self, price_str):
        """Helper to convert currency string (e.g., £51.77) to float."""
        if not price_str:
            return 0.0
        try:
            # Remove currency symbols (e.g., £) and any other non-numeric chars except '.'
            clean_str = "".join(c for c in price_str if c.isdigit() or c == ".")
            return float(clean_str)
        except ValueError:
            logger.warning(f"Could not parse price: {price_str}")
            return 0.0

    def _clean_rating(self, rating_str):
        """Helper to convert rating string to integer."""
        if not rating_str:
            return 0
        return self.RATING_MAP.get(rating_str.lower(), 0)

    def process_data(self):
        """
        Cleans and structures all collected data.
        Returns a pandas DataFrame.
        """
        if not self.scraped_data:
            logger.warning("No data to process.")
            return pd.DataFrame()

        df = pd.DataFrame(self.scraped_data)

        # Clean prices
        df["price_excl_tax"] = df["price_excl_tax"].apply(self._clean_price)
        df["price_incl_tax"] = df["price_incl_tax"].apply(self._clean_price)
        df["tax"] = df["tax"].apply(self._clean_price)

        # Clean rating
        df["rating"] = df["rating"].apply(self._clean_rating)

        # Clean text fields
        df["title"] = df["title"].str.strip()
        df["category"] = df["category"].str.strip()
        df["upc"] = df["upc"].str.strip()
        df["description"] = df["description"].str.strip()

        logger.info(f"Cleaned and structured {len(df)} records.")
        return df

    def save_data(self, df):
        """
        Saves the DataFrame to CSV and Excel.
        """
        if df.empty:
            logger.warning("DataFrame is empty. Nothing to save.")
            return

        csv_path = os.path.join(OUTPUT_DIR, CSV_FILENAME)
        excel_path = os.path.join(OUTPUT_DIR, EXCEL_FILENAME)

        try:
            # Save to CSV
            df.to_csv(csv_path, index=False, encoding="utf-8-sig")
            logger.info(f"Successfully saved data to CSV: {csv_path}")

            # Save to Excel
            df.to_excel(excel_path, index=False, engine="openpyxl")
            logger.info(f"Successfully saved data to Excel: {excel_path}")
        except Exception as e:
            logger.error(f"Error saving data: {e}")
            raise
        
        return csv_path, excel_path
