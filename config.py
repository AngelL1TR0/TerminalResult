"""
config.py - Configuracion de la aplicacion.
"""

import os


class Config:
    API_TIMEOUT = 15.0
    API_MAX_RETRIES = 3
    CACHE_TTL = 30
    REFRESH_INTERVAL = 30
    
    @classmethod
    def from_env(cls):
        return cls()


config = Config.from_env()