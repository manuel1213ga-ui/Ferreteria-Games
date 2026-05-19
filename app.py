from flask import Flask, render_template, request, redirect, jsonify # type: ignore
import sqlite3

app = Flask(__name__)
USUARIO_ADMIN = "admin"
PASSWORD_ADMIN = "1234"

# CREAR BASE DE DATOS

def crear_bd():

    conexion = sqlite3.connect("ferreteria.db")
    cursor = conexion.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS productos(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT,
        precio REAL,
        descripcion TEXT,
        categoria TEXT,
        imagen TEXT,
        stock INTEGER
    )
    """)

    cursor.execute("SELECT COUNT(*) FROM productos")

    cantidad = cursor.fetchone()[0]

    if cantidad == 0:

        productos = [

            (
                "Martillo Profesional",
                250,
                "Martillo de acero reforzado",
                "Herramientas",
                "https://images.unsplash.com/photo-1586864387967-d02ef85d93e8",
                10
            ),

            (
                "Taladro Eléctrico",
                1200,
                "Taladro industrial 500W",
                "Eléctrico",
                "https://images.unsplash.com/photo-1581092580497-e0d23cbdf1dc",
                5
            ),

            (
                "Llave Ajustable",
                180,
                "Llave metálica resistente",
                "Manual",
                "https://images.unsplash.com/photo-1565084888279-aca607ecce0c",
                8
            ),

            (
                "Casco de Seguridad",
                300,
                "Protección industrial",
                "Seguridad",
                "https://images.unsplash.com/photo-1581091215367-59ab6b1c97c6",
                12
            )

        ]

        cursor.executemany("""
        INSERT INTO productos(
            nombre,
            precio,
            descripcion,
            categoria,
            imagen,
            stock
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """, productos)

    conexion.commit()
    conexion.close()

crear_bd()

# PAGINA PRINCIPAL

@app.route("/")
def inicio():

    busqueda = request.args.get("busqueda", "")

    conexion = sqlite3.connect("ferreteria.db")
    cursor = conexion.cursor()

    if busqueda:

        cursor.execute("""
        SELECT * FROM productos
        WHERE nombre LIKE ?
        OR categoria LIKE ?
        """, (
            f"%{busqueda}%",
            f"%{busqueda}%"
        ))

    else:

        cursor.execute("SELECT * FROM productos")

    productos = cursor.fetchall()

    conexion.close()

    return render_template(
        "index.html",
        productos=productos
    )

# LOGIN ADMIN

USUARIO_ADMIN = "admin"
PASSWORD_ADMIN = "1234"

@app.route("/admin", methods=["GET", "POST"])
def admin():

    if request.method == "POST":

        usuario = request.form["usuario"]
        password = request.form["password"]

        if (
            usuario == USUARIO_ADMIN
            and
            password == PASSWORD_ADMIN
        ):

            conexion = sqlite3.connect("ferreteria.db")
            cursor = conexion.cursor()

            cursor.execute("SELECT * FROM productos")

            productos = cursor.fetchall()

            conexion.close()

            return render_template(
                "panel.html",
                productos=productos
            )

        else:

            return """
            <h1>Usuario o contraseña incorrectos</h1>
            <a href='/admin'>Volver</a>
            """

    return render_template("login.html")

# AGREGAR PRODUCTO

@app.route("/agregar", methods=["POST"])
def agregar():

    nombre = request.form["nombre"]
    precio = request.form["precio"]
    descripcion = request.form["descripcion"]
    categoria = request.form["categoria"]
    imagen = request.form["imagen"]
    stock = request.form["stock"]

    conexion = sqlite3.connect("ferreteria.db")
    cursor = conexion.cursor()

    cursor.execute("""
    INSERT INTO productos(
        nombre,
        precio,
        descripcion,
        categoria,
        imagen,
        stock
    )
    VALUES (?, ?, ?, ?, ?, ?)
    """, (
        nombre,
        precio,
        descripcion,
        categoria,
        imagen,
        stock
    ))

    conexion.commit()
    conexion.close()

    return redirect("/admin")

# ELIMINAR

@app.route("/eliminar/<int:id>")
def eliminar(id):

    conexion = sqlite3.connect("ferreteria.db")
    cursor = conexion.cursor()

    cursor.execute(
        "DELETE FROM productos WHERE id=?",
        (id,)
    )

    conexion.commit()
    conexion.close()

    return redirect("/admin")

# EDITAR

@app.route("/editar/<int:id>")
def editar(id):

    conexion = sqlite3.connect("ferreteria.db")
    cursor = conexion.cursor()

    cursor.execute(
        "SELECT * FROM productos WHERE id=?",
        (id,)
    )

    producto = cursor.fetchone()

    conexion.close()

    return render_template(
        "editar.html",
        producto=producto
    )

# ACTUALIZAR

@app.route("/actualizar/<int:id>",
methods=["POST"])

def actualizar(id):

    nombre = request.form["nombre"]
    precio = request.form["precio"]
    descripcion = request.form["descripcion"]
    categoria = request.form["categoria"]
    imagen = request.form["imagen"]
    stock = request.form["stock"]

    conexion = sqlite3.connect("ferreteria.db")
    cursor = conexion.cursor()

    cursor.execute("""
    UPDATE productos
    SET nombre=?,
        precio=?,
        descripcion=?,
        categoria=?,
        imagen=?,
        stock=?
    WHERE id=?
    """, (
        nombre,
        precio,
        descripcion,
        categoria,
        imagen,
        stock,
        id
    ))

    conexion.commit()
    conexion.close()

    return redirect("/admin")

# COMPRAR PRODUCTO

@app.route("/comprar/<int:id>")
def comprar(id):

    conexion = sqlite3.connect("ferreteria.db")
    cursor = conexion.cursor()

    cursor.execute(
        "SELECT stock FROM productos WHERE id=?",
        (id,)
    )

    producto = cursor.fetchone()

    if producto[0] > 0:

        nuevo_stock = producto[0] - 1

        cursor.execute("""
        UPDATE productos
        SET stock=?
        WHERE id=?
        """, (
            nuevo_stock,
            id
        ))

        conexion.commit()

        conexion.close()

        return jsonify({"success":True})

    conexion.close()

    return jsonify({"error":True})

# DEVOLVER STOCK

@app.route("/devolver/<int:id>")
def devolver(id):

    conexion = sqlite3.connect("ferreteria.db")
    cursor = conexion.cursor()

    cursor.execute("""
    UPDATE productos
    SET stock = stock + 1
    WHERE id=?
    """, (id,))

    conexion.commit()
    conexion.close()

    return jsonify({"success":True})

if __name__ == "__main__":
    app.run(debug=True)