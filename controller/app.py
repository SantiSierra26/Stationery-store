from flask import (Flask, render_template, url_for, request, session, redirect, flash, send_file, send_from_directory,jsonify)
import os
import re
from model.Connection import *
from model.ventas import *
from model.producto import *
from model.Factura import *
from model.reporte import *
from model.Cliente import ModeloCliente
from model.Proveedor import ModeloProveedor

app = Flask(__name__, static_folder="../static", template_folder="../view")
app.config["SECRET_KEY"] = "clave_secreta_del_sitio"


@app.route("/")
def index():
    return render_template("login.html")


@app.route("/verify", methods=["POST"])
def verify():
    try:
        user = request.form["user"]
        password = request.form["pass"]

        connection = connect_to_database()
        cursor = connection.cursor()
        query = 'SELECT * FROM login WHERE user = "' + user + '"'
        cursor.execute(query)
        result = cursor.fetchone()

        if result[2] == password:
            if result[3] == "A":
                session["rol"] = "A"
                return render_template("home_admin.html")

            if result[3] == "V":
                session["rol"] = "V"
                return render_template("home_usuario.html")

        else:
            flash("Contraseña incorrecta, verifique los datos.", "error")
            return redirect(url_for("index"))

    except Exception:
        flash("Usuario no encontrado, verifique los datos.", "error")
        return redirect(url_for("index"))

    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()


@app.route("/ventas1")
def ventas1():
    return render_template("v.html")


@app.route("/factura")
def factura():
    connection = connect_to_database()
    datos = mostrarTodo(connection)
    connection.close()
    return render_template("Facturas.html", detalle_factura = datos)


@app.route("/reporte")
def reporte():
    connection = connect_to_database()
    datos = mostrarFactura(connection)
    connection.close()
    return render_template("reporte.html", factura = datos)


@app.route("/ventas2", methods=["GET"])
def ventas2():
    
    codigo = request.args.get("codigo")
    cantidad = request.args.get("cantidad")

    return calcular_venta(codigo, cantidad)


@app.route("/limpiar")
def limpiar():
    connection = connect_to_database()
    cursor = connection.cursor()
    query = "DROP TABLE IF EXISTS AUX;"
    cursor.execute(query)
    cursor.close()
    connection.close()
    return render_template("v.html")


@app.route("/completar", methods=["GET"])
def completar():

    id = request.args.get("id_cliente")
    crear_factura(id)
    crear_detalle_factura()
    borraTabla()
    return render_template("v.html")


@app.route("/borrar/<int:index>", methods=["POST"])
def borrar(index):
    connection = connect_to_database()
    eliminarFila(connection, index)
    return render_template(
        "v2.html",
        datos_venta=consultaVenta(connection),
        total_venta=calcularTotalTabla(connection),
    )


@app.route("/volverHome")
def volverHome():
    
    borraTabla()
    if session.get("rol") == "A":
        return render_template("home_admin.html")
    else:
        return render_template("home_usuario.html")


@app.route("/consultaClientes")
def consultaClientes():
    return render_template("ConsultaClientes.html")

modelo_cliente = ModeloCliente()
@app.route('/insertar_cliente', methods=['POST'])
def insertar_cliente():
    if request.method == 'POST':
        nombre = request.form['nombre']
        telefono = request.form['telefono']
        direccion = request.form['direccion']
        estado = request.form.get('estado', '')[0].upper()
        cedula = request.form['cedula']

        if nombre and telefono and direccion and estado and cedula:
            
            if telefono.isdigit() and int(telefono) >= 0 and cedula.isdigit() and int(cedula) >= 0:
                try:
                    
                    if modelo_cliente.insertar_cliente(nombre, telefono, direccion, estado, cedula):
                        mensaje = "Cliente insertado correctamente"
                        print(mensaje)
                        return jsonify({"message": mensaje})
                    else:
                        mensaje_error_insertar = "Error al insertar cliente"
                        print(mensaje_error_insertar)
                        return jsonify({"error": mensaje_error_insertar})
                except mysql.connector.Error as err:
                    mensaje_error_general = "Error general al insertar cliente"
                    print(mensaje_error_general, err)
                    return jsonify({"error": mensaje_error_general})
            
            else:
                mensaje_error_telefono_cedula = "Los campos 'telefono' y 'cedula' deben ser números enteros positivos"
                print(mensaje_error_telefono_cedula)
                return jsonify({"error": mensaje_error_telefono_cedula})

        else:
            mensaje_error_campos = "Faltan campos en el formulario"
            print(mensaje_error_campos)
            return jsonify({"error": mensaje_error_campos})

@app.route('/consultar_cliente', methods=['POST'])
def consultar_cliente():
    if request.method == 'POST':
        cedula = request.form['cedula']

        try:
            cliente = modelo_cliente.consultar_cliente(cedula)
            if cliente:
                print("Cliente encontrado en la consola del servidor:", cliente)
                return jsonify({"message": "Cliente encontrado", "cliente": cliente})
            else:
                print("Cliente no encontrado en la consola del servidor")
                return jsonify({"error": "Cliente no encontrado"})
        except mysql.connector.Error as err:
            print("Error al consultar cliente:", err)
            return jsonify({"error": "Error al consultar cliente"}) 



# --------------------------------------------------------------------

@app.route("/consulta_v")
def consulta_v():
    data = obtener_todos_los_datos()
    return render_template("consulta_producto_v.html", data=data)


@app.route("/buscar_v", methods=["GET"])
def buscar_v():
    filtro = request.args.get("filtro")
    valor = request.args.get("valor")

    data = obtener_todos_los_datos()

    if filtro and valor:
        data = [
            row for row in data if str(row.get(filtro, "")).lower() == valor.lower()
        ]

    return render_template("consulta_producto_v.html", data=data)


@app.route("/obtencion_datos")
def obtener_todos_los_datos():
    connection = connect_to_database()
    try:
        with connection.cursor() as cursor:
            sql = "SELECT Producto.id_producto,Producto.id_proveedor,Producto.des_producto,Producto.existencia_producto,Producto.precio_venta_actual,Producto.precio_venta_anterior,Producto.stock_min_producto,Producto.stock_max_producto,Producto.iva_producto,Producto.id_categoria_producto,categoria_producto.des_categoria, Producto.estado FROM Producto INNER JOIN categoria_producto ON Producto.id_categoria_producto = categoria_producto.id_categoria"
            cursor.execute(sql)
            result = cursor.fetchall()

        # Convertir el resultado a una lista de diccionarios
        data = [
            {
                "id_producto": row[0],
                "id_proveedor": row[1],
                "des_producto": row[2],
                "existencia_producto": row[3],
                "precio_venta_actual": row[4],
                "precio_venta_anterior": row[5],
                "stock_min_producto": row[6],
                "stock_max_producto": row[7],
                "iva_producto": row[8],
                "id_categoria_producto": row[9],
                "des_categoria": row[10],
                "estado": row[11]
            }
            for row in result
        ]

        return data

    finally:
        connection.close()


@app.route("/consulta_produc")
def datos():
    data = obtener_todos_los_datos()
    return render_template("consulta_producto.html", data=data)


@app.route("/buscar", methods=["GET"])
def buscar():
    filtro = request.args.get("filtro")
    valor = request.args.get("valor")

    data = obtener_todos_los_datos()

    if filtro and valor:
        data = [
            row for row in data if str(row.get(filtro, "")).lower() == valor.lower()
        ]

    return render_template("consulta_producto.html", data=data)


@app.route('/habilitar_producto', methods=['POST'])
def habilitar_producto():
    data = request.json
    id_producto = data.get('id_producto')

    connection = connect_to_database()
    sql = "UPDATE producto SET estado = 'A' WHERE id_producto = %s"

    try:
        with connection.cursor() as cursor:
            cursor.execute(sql, (id_producto,))
        connection.commit()
        return jsonify({'message': 'Producto habilitado con éxito'})
    except Exception as e:
        return jsonify({'message': f'Error al habilitar el producto: {e}'})

    finally:
        connection.close()

@app.route('/inhabilitar_producto', methods=['POST'])
def inhabilitar_producto():
    data = request.json
    id_producto = data.get('id_producto')

    connection = connect_to_database()
    sql = "UPDATE producto SET estado = 'I' WHERE id_producto = %s"

    try:
        with connection.cursor() as cursor:
            cursor.execute(sql, (id_producto,))
        connection.commit()
        return jsonify({'message': 'Producto inhabilitado con éxito'})
    except Exception as e:
        return jsonify({'message': f'Error al inhabilitar el producto: {e}'})

    finally:
        connection.close()


@app.route("/otra_pagina", methods=["POST"])
def otra_pagina():
    id_producto = request.form.get("id_producto")
    id_proveedor = request.form.get("id_proveedor")
    des_producto = request.form.get("des_producto")
    existencia_producto = request.form.get("existencia_producto")
    precio_venta_actual = request.form.get("precio_venta_actual")
    precio_venta_anterior = request.form.get("precio_venta_anterior")
    stock_min_producto = request.form.get("stock_min_producto")
    stock_max_producto = request.form.get("stock_max_producto")
    iva_producto = request.form.get("iva_producto")
    id_categoria_producto = request.form.get("id_categoria_producto")

    return render_template(
        "otra_pagina.html",
        id_producto=id_producto,
        id_proveedor=id_proveedor,
        des_producto=des_producto,
        existencia_producto=existencia_producto,
        precio_venta_actual=precio_venta_actual,
        precio_venta_anterior=precio_venta_anterior,
        stock_min_producto=stock_min_producto,
        stock_max_producto=stock_max_producto,
        iva_producto=iva_producto,
        id_categoria_producto=id_categoria_producto,
    )


@app.route("/actualizar_producto", methods=["POST"])
def actualizar_producto():
    id_producto = request.form.get("id_producto")
    id_proveedor = request.form.get("id_proveedor")
    des_producto = request.form.get("des_producto")
    existencia_producto = request.form.get("existencia_producto")
    precio_venta_actual = request.form.get("precio_venta_actual")
    precio_venta_anterior = request.form.get("precio_venta_anterior")
    stock_min_producto = request.form.get("stock_min_producto")
    stock_max_producto = request.form.get("stock_max_producto")
    iva_producto = request.form.get("iva_producto")
    id_categoria_producto = request.form.get("id_categoria_producto")

    # Validar datos
    error = None
    if not (
        id_proveedor
        and des_producto
        and existencia_producto
        and precio_venta_actual
        and precio_venta_anterior
        and stock_min_producto
        and stock_max_producto
        and iva_producto
        and id_categoria_producto
    ):
        error = "Todos los campos son obligatorios."

    elif (
        not id_proveedor.isdigit()
        or not existencia_producto.isdigit()
        or not precio_venta_actual.isdigit()
        or not precio_venta_anterior.isdigit()
        or not stock_min_producto.isdigit()
        or not stock_max_producto.isdigit()
        or not iva_producto.isdigit()
    ):
        error = "Existencia, precios, stocks e IVA deben ser números."
    elif not re.match("^[A-Za-záéíóúÁÉÍÓÚüÜñÑ\s]+$", des_producto):
        error = "La descripción del producto debe contener solo letras."
    if error:
        return render_template("otra_pagina.html", error=error)
    connection = connect_to_database()

    try:
        with connection.cursor() as cursor:
            # Verificar si existe el id_proveedor en la tabla de Proveedores
            # Verificar si existe el id_proveedor en la tabla de Proveedores
            cursor.execute(
                "SELECT EXISTS(SELECT 1 FROM Proveedor WHERE id_proveedor = %s) AS proveedor_existe",
                (id_proveedor,),
            )
            resultado = cursor.fetchone()
            if resultado and resultado[0] == 0:
                error = f"El ID de proveedor {id_proveedor} no existe."

            # Verificar si existe el id_categoria_producto en la tabla de Categorias
            elif not error:  # Solo ejecuta esta verificación si no hay errores previos
                cursor.execute(
                    "SELECT EXISTS(SELECT 1 FROM categoria_producto WHERE id_categoria = %s) AS categoria_existe",
                    (id_categoria_producto,),
                )
                resultado = cursor.fetchone()
                if resultado and resultado[0] == 0:
                    error = f"El ID de categoría {id_categoria_producto} no existe."

            if error:
                return render_template("otra_pagina.html", error=error)

            # Proceder con la actualización si no hay errores
            if not error:
                sql = """
                    UPDATE producto SET 
                    id_proveedor = %s, des_producto = %s, existencia_producto = %s,
                    precio_venta_actual = %s, precio_venta_anterior = %s,
                    stock_min_producto = %s, stock_max_producto = %s,
                    iva_producto = %s, id_categoria_producto = %s 
                    WHERE id_producto = %s
                """
                cursor.execute(
                    sql,
                    (
                        id_proveedor,
                        des_producto,
                        existencia_producto,
                        precio_venta_actual,
                        precio_venta_anterior,
                        stock_min_producto,
                        stock_max_producto,
                        iva_producto,
                        id_categoria_producto,
                        id_producto,
                    ),
                )
                connection.commit()

    finally:
        connection.close()

    if error:
        return render_template("otra_pagina.html", error=error)
    else:
        return redirect(url_for("datos"))


# ---------------------------------------------------------------------
@app.route('/verProveedor')
def pagina2():
    return render_template('proveedor.html')

@app.route('/insertar_proveedor', methods=['POST'])
def insertar_proveedor():
    connection = connect_to_database()
    if request.method == 'POST':
        nombre = request.form['nombre']
        telefono = request.form['telefono']
        direccion = request.form['direccion']
        estado = request.form.get('estado', '')[0].upper()
        empresa = request.form.get('empresa')

        if nombre and telefono and direccion and estado and empresa:
           
            if telefono.isdigit() and int(telefono) >= 0:
                query = "INSERT INTO proveedor (nombre_proveedor, telefono_proveedor, direccion_proveedor, estado_proveedor, nombre_empresa) VALUES (%s, %s, %s, %s, %s)"
                datos = (nombre, telefono, direccion, estado, empresa)
                
                try:
                    cursor = connection.cursor()
                    cursor.execute(query, datos)
                    connection.commit()
                    mensaje = "Proveedor insertado correctamente"
                    print(mensaje)
                    return jsonify({"message": mensaje})
                
                except mysql.connector.Error as err:
                    mensaje_error = "Error al insertar el proveedor"
                    print(mensaje_error, err)
                    return jsonify({"message": mensaje_error})
            
            else:
                mensaje_error_telefono = "El campo 'telefono' debe ser un número positivo"
                print(mensaje_error_telefono)
                return jsonify({"message": mensaje_error_telefono})

        else:
            mensaje_error2 = "Faltan campos en el formulario"
            print(mensaje_error2)
            return jsonify({"message": mensaje_error2})
    
modelo_proveedor = ModeloProveedor()
    
@app.route('/consultar_proveedor', methods=['POST'])
def consultar_proveedor_route():
    if request.method == 'POST':
        nombre = request.form['nombre']
        empresa = request.form['empresa']

        
        try:
            proveedor = modelo_proveedor.consultar_proveedor(nombre, empresa)
            if proveedor:
                print("Proveedor encontrado:", proveedor)
                return jsonify({"message": "Proveedor encontrado", "proveedor": proveedor})
            elif nombre=='' and empresa =='':
                print("No hay datos")
                return jsonify({"error": "Ingresa correctamente los campos"})
            else:
                print("Proveedor no encontrado en la consola del servidor")
                return jsonify({"error": "Proveedor no encontrado."})
        except mysql.connector.Error as err:
            print("Error al consultar proveedor:", err)
            return jsonify({"error": "Error al consultar proveedor"})




@app.route("/salir")
def salir():
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
