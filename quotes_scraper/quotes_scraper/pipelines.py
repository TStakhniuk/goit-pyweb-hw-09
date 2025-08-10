# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# useful for handling different item types with a single interface
from itemadapter import ItemAdapter
import os
import json

class QuotesScraperPipeline:
    def open_spider(self, spider):
        self.quotes = []
        self.authors = []
        self.seen_authors = set()

    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        if adapter.get("quote"):
            self.quotes.append(dict(adapter))
        elif adapter.get("fullname"):
            if adapter.get("fullname") not in self.seen_authors:
                self.seen_authors.add(adapter.get("fullname"))
                self.authors.append(dict(adapter))
        return item

    def close_spider(self, spider):
        os.makedirs("output", exist_ok=True)
        with open("output/quotes.json", "w", encoding="utf-8") as f:
            json.dump(self.quotes, f, ensure_ascii=False, indent=4)
        with open("output/authors.json", "w", encoding="utf-8") as f:
            json.dump(self.authors, f, ensure_ascii=False, indent=4)
