from app.services.scrapers.base import BaseScraper, Product
from app.services.scrapers.brico import BricoScraper
from app.services.scrapers.hubo import HuboScraper

SCRAPERS: dict[str, type[BaseScraper]] = {
    "brico": BricoScraper,
    "hubo": HuboScraper,
}

__all__ = ["SCRAPERS", "BaseScraper", "Product", "BricoScraper", "HuboScraper"]
