# -*- coding: utf-8 -*-

import logging
import logging.config

from PQTs.Paths import ficheroLogs


LoggingConfig = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'rich': {
            'format': '%(message)s',
            'datefmt': '%H:%M:%S %p'
        },
        'file': {
            'format': '%(asctime)s - %(name)s:%(levelname)s %(pathname)s:%(lineno)d %(funcName)s : %(message)s',
            'datefmt': '%d/%m/%Y %H:%M:%S %p'
        }
    },
    'handlers': {
        'console': {
            'class': 'rich.logging.RichHandler',
            'level': 'INFO',
            'formatter': 'rich',
            'rich_tracebacks': True,
            'markup': True,
            'show_time': False,
            'show_level': False,
            'show_path': False,
        },
        'file_error': {
            'class': 'logging.FileHandler',
            'level': 'ERROR',
            'formatter': 'file',
            'filename': ficheroLogs,
        }
    },
    'loggers': {
        'log': {
            'handlers': ['console', 'file_error'],
            'level': 'DEBUG',
            'propagate': False
        }
    }
}


logging.config.dictConfig(LoggingConfig)

logger = logging.getLogger('log')
