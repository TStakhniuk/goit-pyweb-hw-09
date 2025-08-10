import scrapy
from quotes_scraper.items import QuoteItem, AuthorItem


class QuotesSpider(scrapy.Spider):
    name = 'quotes_authors'
    allowed_domains = ['quotes.toscrape.com']
    start_urls = ['http://quotes.toscrape.com/']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.visited_authors = set()  # plural for unique authors

    def parse(self, response):
        for quote in response.xpath("//div[@class='quote']"):
            quote_item = QuoteItem()
            quote_item['tags'] = quote.xpath("div[@class='tags']/a/text()").getall()
            quote_item['author'] = quote.xpath("span/small/text()").get()
            quote_item['quote'] = quote.xpath("span[@class='text']/text()").get()
            yield quote_item

            # check the author's link
            author_relative_url = quote.xpath("span/a/@href").get()
            if author_relative_url and author_relative_url not in self.visited_authors:
                self.visited_authors.add(author_relative_url)
                yield scrapy.Request(response.urljoin(author_relative_url), callback=self.parse_author)

        # pagination
        next_page = response.xpath("//li[@class='next']/a/@href").get()
        if next_page:
            yield scrapy.Request(response.urljoin(next_page), callback=self.parse)

    def parse_author(self, response):
        author_item = AuthorItem()
        author_item['fullname'] = response.xpath("//h3[@class='author-title']/text()").get()
        author_item['born_date'] = response.xpath("//span[@class='author-born-date']/text()").get()
        author_item['born_location'] = response.xpath("//span[@class='author-born-location']/text()").get()
        author_item['description'] = response.xpath("//div[@class='author-description']/text()").get().strip()
        yield author_item
