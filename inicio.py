# -*- coding: utf-8 -*-

import textwrap
from argparse import ArgumentParser

import shutil

from scrapy.crawler import CrawlerProcess
from scrapy.utils.project import get_project_settings

from PQTs.GenerarFicheros import GenerarFicheros_multimedia, GenerarFicheros_m3u

from PQTs.Rich import CustomRichHelpFormatter
from PQTs.Utilizar import leerJson, infoRich
from PQTs.Paths import pathRoot, carpetaJSON

from PQTs.Log import logger


def main():
    parser = ArgumentParser(
        prog='inicio.py',
        allow_abbrev=False,
        usage='%(prog)s [argumento]',
        formatter_class=CustomRichHelpFormatter,
        description=textwrap.dedent('''\
            Opciones
            ---------'''),
        epilog="---------"
    )

    parser.add_argument('--scrapy', action='store_true', help='Inciar Scrapy de Urls')
    parser.add_argument('--multimedia', action='store_true', help='Generar ficheros nfo y strm')
    parser.add_argument('--m3u', action='store_true', help='Generar ficheros m3u')

    try:
        args = parser.parse_args()
        if any(vars(args).values()):
            iniciar(args)
        else:
            parser.print_help()
    except Exception:
        parser.print_help()


def iniciar(args):
    try:
        if args.scrapy:
            process = CrawlerProcess(get_project_settings())
            process.crawl("rtvcplay")
            process.start()

        if args.multimedia or args.m3u:
            jsonPaths = list(carpetaJSON.glob("*.json"))

            for path in jsonPaths:
                data = leerJson(path)

                if args.multimedia:
                    GenerarFicheros_multimedia(data)
                if args.m3u:
                    GenerarFicheros_m3u(data)
    except Exception as e:
        logger.error(e, exc_info=True)


if __name__ == '__main__':
    try:
        main()
    finally:
        infoRich.stop()
        for p in pathRoot.glob("**/__pycache__"):
            if p.is_dir():
                shutil.rmtree(p)
