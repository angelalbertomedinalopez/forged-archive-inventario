# Bitácora de Prompts y Revisión de Calidad — FORGED ARCHIVE MX

**Alumno:** Ángel Alberto Medina López  
**Materia:** Estructura de Datos en Memoria Principal  
**Profesor:** Ing. Alejandro Montes  
**Repositorio:** https://github.com/angelalbertomedinalopez/forged-archive-inventario  

---

## 1. Bitácora de Desarrollo por Fases

| Fase | Prompt que usamos | Qué tuvimos que corregir o ajustar | Qué aprendimos |
| :--- | :--- | :--- | :--- |
| **1. Plantilla base con Bootstrap** | Actúa como desarrollador Flask senior. Crea `templates/base.html` con Bootstrap 5.3 por CDN, barra de navegación responsiva con el nombre del usuario en sesión, botón de salida, zona de alertas para mensajes `flash` y bloques de título y contenido. | Se ajustaron las condiciones de sesión (`{% if session %}`) y las rutas directas (`/productos`, `/logout`) para evitar errores de construcción de URL con `url_for`. | La herencia de plantillas con Jinja2 (`extends` y `block`) evita repetir código HTML y centraliza el diseño visual y las notificaciones `flash`. |
| **2. ConexionBD y ProductoDAO** | Analiza `ConexionBD` y crea `modelo/dao/producto_dao.py` usando `psycopg 3` con `dict_row` para llamar a `fn_consultar_productos()`, `fn_buscar_producto()`, `sp_insertar_producto()`, `sp_modificar_producto()` y `sp_eliminar_producto()`, confirmando transacciones y capturando `RAISE NOTICE`. | Se añadió `commit()` y `rollback()` explícitos en operaciones de escritura, el manejador de avisos (`add_notice_handler`) para capturar mensajes de PostgreSQL y `.strip()` para limpiar espacios de campos `char(n)`. | En `psycopg 3` las transacciones requieren `commit()` manual, los procedimientos devuelven mensajes mediante `NOTICE` y los tipos `char(n)` rellenan con espacios al final. |
| **3. Login y rutas protegidas** | Crea `fn_validar_usuario` en PostgreSQL, `UsuarioDAO`, las rutas `/login` y `/logout` leyendo `SECRET_KEY` desde `.env`, y un decorador `@login_required` que proteja `/productos`. | Se sincronizaron las claves guardadas en `session` entre `server.py` y `base.html`, y se verificó que `.env` estuviera ignorado en `.gitignore`. | El uso de decoradores en Flask permite proteger múltiples rutas privadas sin duplicar validaciones de sesión, y las credenciales deben vivir en variables de entorno. |
| **4. Listado y búsqueda de productos** | Modifica `/productos` con `@login_required` para consultar `ProductoDAO.consultar()` y `ProductoDAO.buscar(clave)`, mostrando los resultados en una tabla Bootstrap responsiva con formato de moneda. | Se ajustó el nombre de la variable enviada al template (`clave_busqueda`) y el formato visual del tipo `money` proveniente de PostgreSQL. | Separar el acceso a datos en una capa DAO mantiene las rutas de `server.py` limpias y enfocadas únicamente en controlar peticiones y respuestas HTTP. |
| **5. Alta de productos con validación** | Crea `/productos/nuevo` con `GET` y `POST` usando `producto_form.html` con validaciones HTML (`required`, `maxlength`, `min="0"`) y validación en el servidor antes de ejecutar `sp_insertar_producto`. | Se agregó conversión numérica limpia para el precio y manejo de excepciones (`try/except`) para mostrar alertas `flash` claras ante claves duplicadas o errores de base de datos. | Nunca se debe confiar solo en la validación HTML del navegador; el servidor siempre debe validar tipos, longitudes y rangos antes de invocar la base de datos. |
| **6. Edición y eliminación con modal** | Crea `/productos/editar/<clave>` con la clave en `readonly` y `/productos/eliminar/<clave>` aceptando únicamente `POST` desde un modal de confirmación de Bootstrap. | Se configuró un modal dinámico por cada fila de la tabla para confirmar antes de enviar el formulario `POST` de eliminación, evitando borrados por URL `GET`. | Las acciones destructivas como eliminar registros nunca deben ejecutarse mediante enlaces `GET`, sino mediante peticiones `POST` confirmadas por el usuario. |
| **7. Revisión de seguridad con IA** | Actúa como revisor de calidad y seguridad web. Evalúa el proyecto en una tabla de 3 columnas (problema, riesgo, solución) revisando SQL parametrizado, cierre de conexiones, protección de rutas, manejo de `.env` y contraseñas. | Se verificó el bloqueo de `.env` en `.gitignore`, la creación de `.env.example` como plantilla pública y la desactivación del modo `debug` en `server.py`. | La revisión crítica asistida permite detectar vulnerabilidades de configuración y exposición de secretos antes de publicar código en repositorios públicos. |

---

## 2. Fase 7: Revisión de Calidad y Seguridad

| Problema encontrado | Riesgo | Cómo corregirlo |
| :--- | :--- | :--- |
| **Contraseñas almacenadas en texto plano** en `mantenimiento.usuario` y comparadas directamente sin hash. | Si alguien obtiene acceso de lectura a la base de datos, conoce las contraseñas reales de todos los usuarios. | En un entorno productivo, almacenar hashes generados con `werkzeug.security.generate_password_hash()` y validar con `check_password_hash()` (en esta práctica se mantuvo comparación directa por especificación académica). |
| **Exposición potencial de credenciales** si el archivo `.env` llega a subirse al repositorio público de GitHub. | Cualquier persona en internet podría ver la contraseña de PostgreSQL y la `SECRET_KEY` de sesiones de Flask. | Excluir `.env` en `.gitignore` desde el inicio y proporcionar únicamente `.env.example` con valores ficticios de referencia. |
| **Modo `debug=True` en Flask** durante el desarrollo local. | Si queda activo en producción, ante un error muestra el depurador interactivo de Werkzeug con acceso a variables y ejecución de código. | Configurar `debug=False` (o leerlo desde una variable de entorno) antes de desplegar o entregar la aplicación final. |
| **Validación únicamente en el frontend (HTML)** al dar de alta o editar productos. | Un usuario puede desactivar atributos `required` o `maxlength` desde las herramientas de desarrollo del navegador y enviar datos inválidos. | Replicar las validaciones de longitud, campos obligatorios y valores no negativos directamente en Python dentro de `server.py` antes de llamar al DAO. |

### Correcciones aplicadas tras la revisión
1. **Protección de credenciales y secretos:** Se configuró `.gitignore` excluyendo `.env` y se creó `.env.example` con la estructura de variables necesarias (`DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `SECRET_KEY`).
2. **Desactivación de depuración y endurecimiento de rutas:** Se dejó `debug=False` en `server.py`, se restringió `/productos/eliminar/<clave>` exclusivamente al método `POST` y se aseguró el cierre de conexiones en bloques `finally` dentro de los DAOs.

---

## 3. Evidencias de Funcionamiento

### 1. Protección de rutas (acceso sin sesión redirige a Login)
![Redirección sin sesión](evidencias/01-redireccion-sin-sesion.png)

### 2. Validación de Login con credenciales incorrectas
![Login con error](evidencias/02-login-error.png)

### 3. Acceso correcto a la Bóveda de Inventario
![Login exitoso](evidencias/03-login-exitoso.png)

### 4. Listado completo de productos en PostgreSQL
![Listado de productos](evidencias/04-listado-productos.png)

### 5. Registro de nueva pieza (Alta)
![Alta de producto](evidencias/05-alta-producto.png)

### 6. Edición de pieza existente (Clave SKU en solo lectura)
![Editar producto](evidencias/06-editar-producto.png)

### 7. Confirmación en modal Bootstrap antes de eliminar
![Modal eliminar](evidencias/07-modal-eliminar.png)