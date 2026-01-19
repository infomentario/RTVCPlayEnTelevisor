# -*- coding: utf-8 -*-

from pathlib import Path


dirnamePath = Path(__file__).parent
pathRoot = Path(dirnamePath, '..')
pathAlmacenamiento = Path(pathRoot, 'Almacenamiento')

ficheroLogs = Path(pathAlmacenamiento, 'Logs.log')
ficheroUrls = Path(pathAlmacenamiento, 'Urls.json')

carpetaJSON = Path(pathAlmacenamiento, 'json')
carpetaM3U = Path(pathAlmacenamiento, 'm3u')
carpetaMultimedia = Path(pathAlmacenamiento, 'multimedia')
