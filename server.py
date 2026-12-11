import os
from decimal import Decimal, InvalidOperation
from functools import wraps

from dotenv import load_dotenv
from flask import Flask, flash, redirect, render_template, request, session, url_for

from modelo.dao.producto_dao import ProductoDAO
from modelo.dao.usuario_dao import UsuarioDAO

load_dotenv()

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
if not app.config["SECRET_KEY"]:
    raise RuntimeError("Configura SECRET_KEY en el archivo .env antes de iniciar.")


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if "nickname" not in session:
            flash("Inicia sesión para continuar.", "warning")
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return wrapped_view


def validar_producto(form):
    clave = form.get("clave", "").strip()
    descripcion = form.get("descripcion", "").strip()
    unidad = form.get("unidad", "").strip()
    precio_texto = form.get("precio", "").strip()
    existencia_texto = form.get("existencia", "").strip()
    errores = []

    if not clave or len(clave) > 6:
        errores.append("La clave es obligatoria y debe tener máximo 6 caracteres.")
    if not descripcion or len(descripcion) > 80:
        errores.append("La descripción es obligatoria y debe tener máximo 80 caracteres.")
    if not unidad or len(unidad) > 10:
        errores.append("La unidad es obligatoria y debe tener máximo 10 caracteres.")

    try:
        precio = Decimal(precio_texto)
        if not precio.is_finite() or precio < 0:
            raise InvalidOperation
    except (InvalidOperation, ValueError):
        precio = None
        errores.append("El precio debe ser un número válido mayor o igual a cero.")

    try:
        if not existencia_texto or any(c not in "0123456789" for c in existencia_texto):
            raise ValueError
        existencia = int(existencia_texto)
    except ValueError:
        existencia = None
        errores.append("La existencia debe ser un entero mayor o igual a cero.")

    return {
        "clave": clave,
        "descripcion": descripcion,
        "unidad": unidad,
        "precio": precio,
        "existencia": existencia,
    }, errores


def decimal_producto(value):
    try:
        if isinstance(value, str):
            value = value.strip().replace("$", "").replace(" ", "")
            if "," in value and "." in value:
                value = value.replace(",", "")
            elif "," in value:
                parte_decimal = value.rsplit(",", 1)[-1]
                value = value.replace(",", "." if len(parte_decimal) != 3 else "")
        return Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        return None


@app.template_filter("mxn")
def formato_mxn(value):
    cantidad = decimal_producto(value)
    if cantidad is None:
        return f"{value} MXN"
    return f"${cantidad:,.2f} MXN"


@app.template_filter("precio_decimal")
def precio_decimal(value):
    cantidad = decimal_producto(value)
    return f"{cantidad:.2f}" if cantidad is not None else ""


@app.route("/")
def inicio():
    if "nickname" in session:
        return redirect(url_for("productos"))
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        nickname = request.form.get("nickname", "").strip()
        password = request.form.get("password", "")
        usuario = UsuarioDAO().validar(nickname, password)
        if usuario:
            session.clear()
            session["nickname"] = usuario["nickname"]
            session["nombre"] = usuario["nombre"]
            return redirect(url_for("productos"))
        flash("Nickname o contraseña incorrectos.", "danger")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Sesión cerrada correctamente.", "success")
    return redirect(url_for("login"))


@app.route("/productos", methods=["GET"])
@login_required
def productos():
    clave = request.args.get("clave", "").strip()
    if clave:
        producto = ProductoDAO().buscar(clave)
        lista = [producto] if producto else []
        if not producto:
            flash("No se encontró un producto con esa clave.", "info")
    else:
        lista = ProductoDAO().consultar()
    return render_template("productos.html", productos=lista, clave_busqueda=clave)


@app.route("/productos/nuevo", methods=["GET", "POST"])
@login_required
def producto_nuevo():
    if request.method == "POST":
        datos, errores = validar_producto(request.form)
        if errores:
            for error in errores:
                flash(error, "danger")
            return render_template("producto_form.html", producto=datos, modo="nuevo")
        try:
            ProductoDAO().insertar(**datos)
            flash("Producto creado correctamente.", "success")
            return redirect(url_for("productos"))
        except Exception as error:
            app.logger.exception("No se pudo crear el producto.")
            flash(f"No se pudo crear el producto: {error}", "danger")
            return render_template("producto_form.html", producto=datos, modo="nuevo")
    return render_template("producto_form.html", producto={}, modo="nuevo")


@app.route("/productos/editar/<clave>", methods=["GET", "POST"])
@login_required
def producto_editar(clave):
    dao = ProductoDAO()
    producto = dao.buscar(clave.strip())
    if not producto:
        flash("El producto solicitado no existe.", "warning")
        return redirect(url_for("productos"))

    if request.method == "POST":
        datos, errores = validar_producto(request.form)
        datos["clave"] = producto["clave"].strip()
        if errores:
            for error in errores:
                flash(error, "danger")
            return render_template("producto_form.html", producto=datos, modo="editar")
        try:
            dao.modificar(**datos)
            flash("Producto actualizado correctamente.", "success")
            return redirect(url_for("productos"))
        except Exception as error:
            app.logger.exception("No se pudo actualizar el producto.")
            flash(f"No se pudo actualizar el producto: {error}", "danger")
            return render_template("producto_form.html", producto=datos, modo="editar")
    return render_template("producto_form.html", producto=producto, modo="editar")


@app.route("/productos/eliminar/<clave>", methods=["POST"])
@login_required
def producto_eliminar(clave):
    try:
        ProductoDAO().eliminar(clave.strip())
        flash("Producto eliminado correctamente.", "success")
    except Exception as error:
        app.logger.exception("No se pudo eliminar el producto.")
        flash(f"No se pudo eliminar el producto: {error}", "danger")
    return redirect(url_for("productos"))


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "false").lower() == "true")
