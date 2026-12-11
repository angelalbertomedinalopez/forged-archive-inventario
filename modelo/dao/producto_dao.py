from modelo.conexion import ConexionBD


class ProductoDAO:
    def _ejecutar_consulta(self, consulta, parametros=(), obtener_uno=False):
        conexion_bd = ConexionBD()
        try:
            conexion = conexion_bd.obtener_conexion()
            with conexion.cursor() as cursor:
                cursor.execute(consulta, parametros)
                resultado = cursor.fetchone() if obtener_uno else cursor.fetchall()
            if obtener_uno:
                return self._normalizar_producto(resultado) if resultado else None
            return [self._normalizar_producto(fila) for fila in resultado]
        except Exception:
            if conexion_bd.conexion is not None:
                conexion_bd.conexion.rollback()
            raise
        finally:
            conexion_bd.desconectar()

    @staticmethod
    def _normalizar_producto(producto):
        if producto is None:
            return None
        producto["clave"] = producto["clave"].strip()
        producto["unidad"] = producto["unidad"].strip()
        return producto

    def _ejecutar_procedimiento(self, procedimiento, parametros):
        conexion_bd = ConexionBD()
        try:
            conexion = conexion_bd.obtener_conexion()
            with conexion.cursor() as cursor:
                cursor.execute(procedimiento, parametros)
            conexion.commit()
        except Exception:
            if conexion_bd.conexion is not None:
                conexion_bd.conexion.rollback()
            raise
        finally:
            conexion_bd.desconectar()

    def consultar(self):
        return self._ejecutar_consulta(
            "SELECT * FROM inventarios.fn_consultar_productos()"
        )

    def buscar(self, clave):
        return self._ejecutar_consulta(
            "SELECT * FROM inventarios.fn_buscar_producto(%s)",
            (clave.strip(),),
            obtener_uno=True,
        )

    def insertar(self, clave, descripcion, unidad, precio, existencia):
        self._ejecutar_procedimiento(
            "CALL inventarios.sp_insertar_producto(%s, %s, %s, %s::numeric, %s)",
            (clave.strip(), descripcion.strip(), unidad.strip(), precio, existencia),
        )

    def modificar(self, clave, descripcion, unidad, precio, existencia):
        self._ejecutar_procedimiento(
            "CALL inventarios.sp_modificar_producto(%s, %s, %s, %s::numeric, %s)",
            (clave.strip(), descripcion.strip(), unidad.strip(), precio, existencia),
        )

    def eliminar(self, clave):
        self._ejecutar_procedimiento(
            "CALL inventarios.sp_eliminar_producto(%s)",
            (clave.strip(),),
        )
