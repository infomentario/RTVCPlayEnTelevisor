import json

import scrapy
from scrapy.selector import Selector

from ..items import ContentItem, SeasonItem, ChapterItem

from PQTs.Utilizar import leerJson, infoRich
from PQTs.Paths import ficheroUrls

from PQTs.Log import logger


class RTVCPlaySpider(scrapy.Spider):
    name = "rtvcplay"
    allowed_domains = ["rtvcplay.co"]

    async def start(self):
        if not ficheroUrls.exists():
            logger.error("Falta fichero Almacenamiento/Urls.json")
            return

        urls = leerJson(ficheroUrls)

        if not isinstance(urls, list):
            logger.error('Urls.json debe ser una lista: ["rtvcplay.co/link", "rtvcplay.co/link"]')
            return

        infoRich.start(len(urls))

        for url in urls:
            yield scrapy.Request(url=url, callback=self.parse)

    def parse(self, response):
        window__RTVCPLAY_STATE__ = self.window__RTVCPLAY_STATE__(response)
        if not window__RTVCPLAY_STATE__:
            return

        # Trailer
        try:
            assetid = window__RTVCPLAY_STATE__["content"]["currentContent"]["trailer"]["assetid"]
            trailer = self.playlistm3u8(assetid)
        except Exception:
            trailer = None

        widgets: list = window__RTVCPLAY_STATE__["content"]["currentContent"].get("widgets")
        seasonList = next(
            (obj for obj in widgets if obj.get("type") == "seasonList"),
            None
        ) if widgets else None

        title = window__RTVCPLAY_STATE__["content"]["currentContent"].get("title")

        if seasonList:
            #series_slug = response.url.rstrip("/").split("/")[-1]

            # Seasons
            for content in seasonList.get("contents", []):
                season = content.get("season")

                # Chapters
                chapters = []

                contents = content.get("contents", [])
                for content in contents:
                    chapter_item = ChapterItem()
                    chapter_item['title'] = content.get("title") if content.get("chapter_number") else content.get("subtitle")
                    chapter_item['duration'] = content.get("duration")
                    chapter_item['slug'] = content.get("slug")
                    chapter_item['image'] = content.get("image", {}).get("cover", {}).get("path")
                    chapters.append(chapter_item)

                season_data = {
                    "title": title,
                    "season": season,
                    "chapters": chapters,
                    "pending": len(chapters),
                    "trailer": trailer,
                }

                for chapter in chapters:
                    url = f"https://rtvcplay.co{chapter['slug']}"
                    yield scrapy.Request(
                        url=url,
                        callback=self.parse_chapter,
                        cb_kwargs={"chapter": chapter, "season_data": season_data}
                    )
        else:
            video: dict = window__RTVCPLAY_STATE__["content"]["currentContent"].get("video", {})
            if not video:
                logger.error(f"Error al obtener contenido de url: {response.url}")
                return

            raw_desc = video.get("description", "") or ""
            description = ''.join(Selector(text=raw_desc).xpath('//text()').getall()).strip()

            slug = video.get("slug")
            duration = video.get("duration")

            assetid = video["assetid"]
            video_m3u8 = self.playlistm3u8(assetid)

            resource: dict = window__RTVCPLAY_STATE__["content"]["currentContent"].get("resource", {})
            image = resource.get("image", {}).get("cover_desktop", {}).get("path")

            content_item = ContentItem()
            content_item["type"] = "content"
            content_item["title"] = title
            content_item["trailer"] = trailer
            content_item["description"] = description
            content_item["slug"] = slug
            content_item["duration"] = duration
            content_item["video"] = video_m3u8
            content_item["image"] = image

            infoRich.advance()
            yield content_item

    def parse_chapter(self, response, chapter, season_data):
        window__RTVCPLAY_STATE__ = self.window__RTVCPLAY_STATE__(response)
        if not window__RTVCPLAY_STATE__:
            season_data["pending"] -= 1
            return

        currentContent = window__RTVCPLAY_STATE__["content"].get("currentContent", {})

        # Chapter
        assetid = currentContent.get("video", {}).get("assetid")
        base_url = self.playlistm3u8(assetid) if assetid else None

        raw_desc = currentContent.get("description", "") or ""
        description = ''.join(Selector(text=raw_desc).xpath('//text()').getall()).strip()

        chapter["chapter"] = base_url
        chapter["description"] = description

        season_data["pending"] -= 1

        if season_data["pending"] == 0:
            season_item = SeasonItem()
            season_item["type"] = "season"
            season_item["title"] = season_data["title"]
            season_item["season"] = season_data["season"]
            season_item["trailer"] = season_data.get("trailer")
            season_item["chapters"] = season_data["chapters"]

            infoRich.advance()
            yield season_item

    def window__RTVCPLAY_STATE__(self, response):
        xpathRTVCPLAY_STATE = "//script[contains(text(), 'window.__RTVCPLAY_STATE__')]/text()"

        window__RTVCPLAY_STATE__ = response.xpath(xpathRTVCPLAY_STATE).get()
        if not window__RTVCPLAY_STATE__:
            return False

        window__RTVCPLAY_STATE__ = window__RTVCPLAY_STATE__.replace("window.__RTVCPLAY_STATE__ = ", "")
        return json.loads(window__RTVCPLAY_STATE__)

    def playlistm3u8(self, assetid):
        return f"https://streaming.rtvc.gov.co/RTVCPlay-vod/smil:{assetid}.smil/playlist.m3u8"
