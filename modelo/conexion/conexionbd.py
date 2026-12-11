import logging
import os

import psycopg
from psycopg.rows import dict_row


class ConexionBD:
    def __init__(self):
        self.conexion = None
        self.notices = []

    def conectar(self):
        configuracion = {
            "host": os.getenv("DB_HOST"),
            "dbname": os.getenv("DB_NAME", "bdempresa"),
            "user": os.getenv("DB_USER"),
            "password": os.getenv("DB_PASSWORD"),
            "port": os.getenv("DB_PORT", "5432"),
        }
        faltantes = [clave for clave in ("host", "user", "password") if not configuracion[clave]]
        if faltantes:
            raise RuntimeError(
                "Faltan variables de conexión en .env: "
                + ", ".join(f"DB_{clave.upper()}" for clave in faltantes)
            )

        self.conexion = psycopg.connect(**configuracion, row_factory=dict_row)
        self.conexion.add_notice_handler(self._capturar_notice)
        return self.conexion

    def _capturar_notice(self, notice):
        mensaje = notice.message_primary or str(notice)
        self.notices.append(mensaje)
        logging.getLogger(__name__).info("PostgreSQL NOTICE: %s", mensaje)

    def desconectar(self):
        if self.conexion is not None:
            self.conexion.close()
            self.conexion = None

    def obtener_conexion(self):
        if self.conexion is None or self.conexion.closed:
            return self.conectar()
        return self.conexion
