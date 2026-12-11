from modelo.conexion import ConexionBD


class UsuarioDAO:
    def validar(self, nickname, password):
        conexion_bd = ConexionBD()
        try:
            conexion = conexion_bd.obtener_conexion()
            with conexion.cursor() as cursor:
                cursor.execute(
                    """
                    SELECT nickname, nombre
                    FROM mantenimiento.usuario
                    WHERE nickname = %s AND password = %s
                    """,
                    (nickname, password),
                )
                return cursor.fetchone()
        except Exception:
            if conexion_bd.conexion is not None:
                conexion_bd.conexion.rollback()
            raise
        finally:
            conexion_bd.desconectar()
