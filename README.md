## RTVCPlay En Televisor

### Observación

Esto es un código momentáneo (eso espero), ya que la plataforma de streaming [RTVCPlay](https://rtvcplay.co/) no tiene aplicación para Fire TV (muy probablemente tampoco en otros sistemas operativos para televisor). 

Debido a que la única solución en el momento es transmitirlo desde el celular al televisor. Busqué por medio del framework de python [Scrapy](https://www.scrapy.org/) recolectar la información necesaria de urls específicas de [RTVCPlay](https://rtvcplay.co/) y generar los distintos ficheros para poder reproducir el contenido desde el televisor.

> La información se obtiene desde el sitio web por medio de web scraping y no desde la API. Por tal motivo es posible que no se pueda obtener la información necesaria, si en el sitio web cambia alguna estructura que utilizo del html.

### Descripción

Utilidad que ayuda a generar ficheros en formato [nfo](https://es.wikipedia.org/wiki/.nfo), [strm](https://kodi.wiki/view/Internet_video_and_audio_streams) y [m3u](https://es.wikipedia.org/wiki/M3U), de los distintos contenidos existentes en la plataforma de streaming [rtvcplay.co](https://rtvcplay.co/). Esto facilita la visualización en televisores, que por medio de alguna aplicación puedan reproducir estos formatos.

En el televisor, los formatos nfo y strm los he visto en un servidor [Jellyfin](https://jellyfin.org/) y el formato m3u en el reproductor multimedia [VLC](https://www.videolan.org/) como lista de reproducción.

------

Adjunto un Jupyter Notebook en Google Colab el cual puede ingresar las urls del contenido que quiere ver y posteriormente inicializar el código sin necesidad de instalar python. Después de obtener la información y generar los distintos formatos especificados, se va a comprimir los archivos creados en zip para su descarga.

*Acceda aquí:* [![Abrir en Google Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/infomentario/RTVCPlayEnTelevisor/blob/main/notebook/RTVCPlayEnTelevisor.ipynb
)

## Requerimientos

* Python 3

El código fue creado en Python 3.11.2

## Instalación

1. Clone el repositorio:

```bash
git clone [URL_DEL_REPOSITORIO]
cd RTVCPlayEnTelevisor
```

2. Instale los requerimientos:

\* Para no generar algún conflicto de versiones en librerías, recomiendo utilizar un entorno virtual de python.

```bash
pip install -r requerimientos.txt
```

## Uso

### Obtener información de contenidos y generar json

1. Ingrese a [rtvcplay.co](https://rtvcplay.co/) y busque el contenido que quiere ver

![ejemplo urls](https://i.imgur.com/RWa4vZU.png)

2. Agregue las urls en el fichero Almacenamiento/Urls.json

![ejemplo json](https://i.imgur.com/ENhVVzP.png)

3. Empiece a obtener información ejecutando el fichero inicio.py con el argumento --scrapy

```bash
python3 inicio.py --scrapy
```

Cuando termine de ejecutar se creará un json por cada url en el directorio **Almacenamiento/json**

Cada json va contener información organizada de dos formas, dependiendo si el contenido de la url tiene capítulos o no.

#### Estructura json

##### <u>Contenido con capítulos</u>:

```json
{
    "title": str,
    "trailer": https://link.m3u8,
    "seasons": [
        {
            "season": int,
            "chapters": [
                {
                    "title": str,
                    "duration": str,
                    "slug": str,
                    "image": https://link.jpg,
                    "chapter": https://link.m3u8,
                    "description": str
                },
				...
            ]
        },
		...
    ]
}
```

##### <u>Contenido sin capítulos</u>:

```json
{
    "title": str,
    "trailer": https://link.m3u8,
    "duration": str,
    "slug": str,
    "image": https://link.jpg,
    "video": https://link.m3u8,
    "description": str
}
```

### Generar ficheros

Se utilizará todos los json que se encuentran en **Almacenamiento/json** para generar los ficheros.

* #### Multimedia

Cree sus correspondientes nfo y strm, ejecutando inicio.py con el argumento --multimedia

```bash
python3 inicio.py --multimedia
```

Cuando termine de ejecutar va encontrar todo lo creado en el directorio **Almacenamiento/multimedia**

Debido a que no conozco muy bien el formato strm, los ficheros generados son sencillos y desconozco si es la forma ideal de mostrar la información en el xml que crea. 

Los strm que se crean los he visto en un servidor Jellyfin. He tenido el inconveniente de ver la información sin las imágenes. Esto no sé si es por la forma que se encuentra en el fichero strm o porque debo hacer una configuración en Jellyfin.

Sin embargo en el fichero **PQTs/GenerarFicheros.py** lo puede modificar; Se encuentra en una parte de las funciones *crear_strm_nfo()* y *GenerarFicheros_multimedia()*.

```python
def crear_strm_nfo(carpeta, obj):
	...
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
	...
    # Trailer
    with open(Path(carpeta, "tvshow.nfo"), "w", encoding="utf-8") as file:
        file.write(textwrap.dedent(f"""\
        <?xml version="1.0" encoding="UTF-8" standalone="yes"?>
        <tvshow>
        <title>{data["title"]}</title>
        </tvshow>"""))
```

* #### m3u

Cree sus correspondientes m3u, ejecutando inicio.py con el argumento --m3u

```bash
python3 inicio.py --m3u
```

Cuando termine de ejecutar va encontrar todo lo creado en el directorio **Almacenamiento/m3u**

Personalmente utilizo repoductor de vídeo VLC en el televisor, agregando a lista de reproducción los ficheros m3u y no me a dado ningún problema.

------

Vea los argumentos que puede ingresar con:

```python3
python3 inicio.py --help
```

Puede agregar varios argumentos al mismo tiempo para mayor facilidad.

```bash
# Ejemplo 1)
python3 inicio.py --scrapy --m3u
# Ejemplo 2)
python3 inicio.py --multimedia --m3u
```

Tenga en cuenta que al usar los argumentos --multimedia y --m3u. Al crear los ficheros, si ya existen los sobrescribe .

### Licencia

GNU GPL v2
