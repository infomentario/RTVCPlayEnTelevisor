# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# useful for handling different item types with a single interface
from itemadapter import ItemAdapter

import scrapy

import time
from collections import defaultdict

from PQTs.Utilizar import convertSlug, guardarJson
from PQTs.Paths import carpetaJSON


def timestamp():
    return int(time.time() * 1000)


class SeasonFilePipeline:
    """
    Escribe un archivo JSON por temporada cada vez que llega un item tipo 'season'.
    Nombre sugerido: <nombre_slug>_season<season>.json
    """
    def open_spider(self, spider):
        carpetaJSON.mkdir(exist_ok=True)

    def process_item(self, item, spider):
        if item.get("type") != "season":
            return item

        #nombre_slug = item.get("nombre_slug", "series")
        title = item.get("title", f"contenido_{timestamp}")
        nombre_slug = title.replace(" ", "-")
        season = item.get("season", "0")

        filename = carpetaJSON / f"{nombre_slug}_season{season}.json"
        obj = {
            "title": title,
            "season": season,
            "trailer": item.get("trailer"),
            "chapters": item.get("chapters", []),
        }
        guardarJson(filename, obj)

        spider.logger.info(f"Wrote season file: {filename}")
        return item


class ContentAggregatePipeline:
    """
    Recolecta temporadas por series o único video y al cerrar el spider escribe un JSON por contenido:
    <nombre_slug>_full.json

    Estructura si tiene varios capítulos:
    {
        "title": str,
        "trailer": m3u8,
        "seasons": [
            {
                "season": int,
                "chapters": [
                    {
                        "title": str,
                        "duration": "3m",
                        "slug": str,
                        "image": jpg,
                        "chapter": m3u8,
                        "description": str
                    },
                    ...
                ]
            },
            ...
        ]
    }

    Estructura si no tiene capítulos:
    {
        "title": str,
        "trailer": m3u8,
        "duration": str,
        "slug": str,
        "image": jpg,
        "video": m3u8,
        "description": str
    }
    """
    def open_spider(self, spider):
        carpetaJSON.mkdir(exist_ok=True)
        self.content = defaultdict(list)
        self.series = defaultdict(list)

    def process_item(self, item, spider):
        raw = dict(item) if isinstance(item, scrapy.Item) else item

        if raw.get("type") in ["content", "season"]:
            title = raw.get("title", f"contenido_{timestamp}")
            nombre_slug = convertSlug(title)

        if raw.get("type") == "content":
            self.content[nombre_slug].append({
                "title": title,
                "trailer": raw.get("trailer"),
                "duration": raw.get("duration"),
                "slug": raw.get("slug"),
                "image": raw.get("image"),
                "video": raw.get("video"),
                "description": raw.get("description")
            })
        elif raw.get("type") == "season":
            chapters = [
                dict(c) if isinstance(c, scrapy.Item) else c
                for c in raw.get("chapters", [])
            ]

            self.series[nombre_slug].append({
                "title": title,
                "season": raw.get("season"),
                "trailer": raw.get("trailer"),
                "chapters": chapters
            })

        return item

    def close_spider(self, spider):
        for nombre_slug, _content in self.content.items():
            content = _content[0]

            filename = carpetaJSON / f"{nombre_slug}_full.json"
            obj = {
                "title": content.get("title"),
                "trailer": content.get("trailer"),
                "duration": content.get("duration"),
                "slug": content.get("slug"),
                "image": content.get("image"),
                "video": content.get("video"),
                "description": content.get("description")
            }
            guardarJson(filename, obj)
            spider.logger.info(f"Wrote full content file: {filename}")

        for nombre_slug, seasons in self.series.items():
            seasons_sorted = sorted(seasons, key=lambda s: s.get("season") or 0)

            title = seasons_sorted[0].get("title")
            trailer = seasons_sorted[0].get("trailer")

            for season in seasons_sorted:
                season.pop("title", None)
                season.pop("trailer", None)

            filename = carpetaJSON / f"{nombre_slug}_full.json"
            obj = {
                "title": title,
                "trailer": trailer,
                "seasons": seasons_sorted
            }
            guardarJson(filename, obj)
            spider.logger.info(f"Wrote full serie file: {filename}")
