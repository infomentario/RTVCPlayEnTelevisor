# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy


class ContentItem(scrapy.Item):
    type = scrapy.Field()
    title = scrapy.Field()
    trailer = scrapy.Field()
    duration = scrapy.Field()
    slug = scrapy.Field()
    image = scrapy.Field()
    video = scrapy.Field()
    description = scrapy.Field()


class SeasonItem(scrapy.Item):
    type = scrapy.Field()
    title = scrapy.Field()
    season = scrapy.Field()
    trailer = scrapy.Field()
    chapters = scrapy.Field()


class ChapterItem(scrapy.Item):
    title = scrapy.Field()
    duration = scrapy.Field()
    slug = scrapy.Field()
    image = scrapy.Field()
    chapter = scrapy.Field()
    description = scrapy.Field()
