import textwrap
from pathlib import Path

from PQTs.Utilizar import convertSlug
from PQTs.Paths import carpetaM3U, carpetaMultimedia


"""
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


def crear_strm(path, m3u8):
    with open(path, "w", encoding="utf-8") as file:
        file.write(m3u8)


def crear_strm_nfo(carpeta, obj):
    title = obj["title"]
    m3u8 = obj["m3u8"]
    description = obj["description"]
    season = obj.get("season")
    duration = obj["duration"]
    image = obj["image"]

    _season = f"<season>{season}</season>\n" if season else ""

    crear_strm(Path(carpeta, f"{title}.strm"), m3u8)

    with open(Path(carpeta, f"{title}.nfo"), "w", encoding="utf-8") as file:
        xml = textwrap.dedent(f"""\
        <?xml version="1.0" encoding="UTF-8" standalone="yes"?>
        <episodedetails>
        <title>{title}</title>
        <plot>{description}</plot>
        {_season}
        <runtime>{duration}</runtime>
        <art>
            <thumb>{image}</thumb>
        </art>
        </episodedetails>""")
        file.write(xml)


def GenerarFicheros_multimedia(data):
    carpetaMultimedia.mkdir(exist_ok=True)

    carpeta = Path(carpetaMultimedia, data["title"])
    carpeta.mkdir(exist_ok=True)

    # Trailer
    with open(Path(carpeta, "tvshow.nfo"), "w", encoding="utf-8") as file:
        file.write(textwrap.dedent(f"""\
        <?xml version="1.0" encoding="UTF-8" standalone="yes"?>
        <tvshow>
        <title>{data["title"]}</title>
        </tvshow>"""))

    if data.get("seasons"):
        for _season in data["seasons"]:
            season = _season["season"]

            if len(data["seasons"]) > 1:
                carpetaSeason = Path(carpeta, f"{season:02d}")
                carpetaSeason.mkdir(exist_ok=True)
            else:
                carpetaSeason = carpeta

            chapters = _season["chapters"]
            for capitulo in chapters:
                title = capitulo["title"]
                duration = capitulo["duration"]
                image = capitulo["image"]
                chapter = capitulo["chapter"]
                description = capitulo["description"]

                if "Capítulo" in title:
                    texto, numero = title.split()
                    title = f"{texto}{int(numero):02d}"
                else:
                    title = "Tráiler"

                crear_strm_nfo(carpetaSeason, {
                    "title": title,
                    "m3u8": chapter,
                    "description": description,
                    "season": season,
                    "duration": duration,
                    "image": image
                })
    else:
        title = data["title"]
        trailer = data["trailer"]
        duration = data["duration"]
        image = data["image"]
        video = data["video"]
        description = data["description"]

        title_slug = title.replace(" ", "-")

        if trailer:
            crear_strm(Path(carpeta, f"{title_slug}_Tráiler.strm"), trailer)

        crear_strm_nfo(carpeta, {
            "title": title_slug,
            "m3u8": video,
            "description": description,
            "duration": duration,
            "image": image
        })


def GenerarFicheros_m3u(data):
    carpetaM3U.mkdir(exist_ok=True)

    dataTitle = data["title"]
    titleSlug = convertSlug(dataTitle)

    carpeta = Path(carpetaM3U, dataTitle)
    carpeta.mkdir(exist_ok=True)

    if data.get("seasons"):
        for season in data["seasons"]:
            temporada = season["season"]

            if len(data["seasons"]) > 1:
                file_m3u = f"{titleSlug}_Season{temporada:02d}.m3u"
            else:
                file_m3u = f"{titleSlug}.m3u"

            with open(Path(carpeta, file_m3u), "w", encoding="utf-8") as file:
                file.write("#EXTM3U")

            chapters = season["chapters"]
            for capitulo in chapters:
                title = capitulo["title"]
                #duration = capitulo["duration"]
                image = capitulo["image"]
                chapter = capitulo["chapter"]
                #description = capitulo["description"]

                if "Capítulo" in title:
                    texto, numero = title.split()
                    title = f"{texto}{int(numero):02d}"
                else:
                    title = "Tráiler"

                with open(Path(carpeta, file_m3u), "a", encoding="utf-8") as file:
                    if len(data["seasons"]) > 1:
                        group_title = f'{dataTitle} | Temporada {temporada:02d}'
                    else:
                        group_title = dataTitle
                    file.write(f'\n#EXTINF:-1 tvg-logo="{image}" group-title="{group_title}",{title}\n{chapter}')
    else:
        trailer = data["trailer"]
        #duration = data["duration"]
        image = data["image"]
        video = data["video"]
        #description = data["description"]

        file_m3u = f"{titleSlug}.m3u"
        with open(Path(carpeta, file_m3u), "w", encoding="utf-8") as file:
            file.write("#EXTM3U")
            if trailer:
                file.write(f'\n#EXTINF:-1 group-title="{dataTitle}",Tráiler\n{trailer}')
            file.write(f'\n#EXTINF:-1 tvg-logo="{image}" group-title="{dataTitle}",{dataTitle}\n{video}')
