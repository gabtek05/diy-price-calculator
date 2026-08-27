from app.services.scrapers.generic_listing import GenericListingScraper


class BricoScraper(GenericListingScraper):
    store_name = "Brico"
    base_url = "https://www.brico.be"
    search_url_template = "{base_url}/fr/search?text={query}"
