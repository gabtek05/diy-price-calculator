from app.services.scrapers.generic_listing import GenericListingScraper


class HuboScraper(GenericListingScraper):
    store_name = "Hubo"
    base_url = "https://www.hubo.be"
    search_url_template = "{base_url}/fr/search?q={query}"
