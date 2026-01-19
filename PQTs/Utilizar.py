# -*- coding: utf-8 -*-

import json

from PQTs.Rich import InfoRich


def convertSlug(string):
    caracteres = ":"
    return string.translate(
        str.maketrans("", "", caracteres)
    ).replace(" ", "-")


def leerJson(fichero):
    try:
        with open(fichero, "r") as file:
            return json.load(file)
    except Exception:
        return False


def guardarJson(ficheroJson, Datos: dict):
    with open(ficheroJson, 'w', encoding='utf-8') as file:
        json.dump(Datos, file, ensure_ascii=False, indent=2)


infoRich = InfoRich()
