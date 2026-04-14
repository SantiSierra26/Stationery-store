from flask import render_template
import pandas as pd
from model.Connection import *


def calcular_venta(codigo, cantidad):
    connection = connect_to_database()
    crearTabla(connection)
    insertarDatos(connection, codigo, cantidad)
    datos = consultaVenta(connection)
    total = calcularTotalTabla(connection)
    connection.close()
    return render_template("v2.html", datos_venta=datos, total_venta=total)

def encontrar_Minimo():
    connection = connect_to_database()
    cursor1 = connection.cursor()
    consulta1 = "SELECT MIN(id_cliente) FROM CLIENTE;"

    cursor1.execute(consulta1)
    result1 = cursor1.fetchall()

    return result1[0]

def encontrar_Maximo():
    connection = connect_to_database()
    cursor2 = connection.cursor()
    consulta2 = "SELECT MAX(id_cliente) FROM CLIENTE;"

    cursor2.execute(consulta2)
    result2 = cursor2.fetchall()

    return result2[0]


def crear_factura(id):
    connection = connect_to_database()
    total_v = calcularTotalValor(connection)
    subtotal = calcularSubtotal(connection)
    nuevaFactura(connection, subtotal, total_v, id)
    connection.close()


def crearTabla(connection):
    cursor = connection.cursor()
    consulta = "CREATE TABLE IF NOT EXISTS AUX (ID INT NOT NULL AUTO_INCREMENT, ID_PRODUCTO INT, PRODUCTO VARCHAR(50), CANTIDAD INT, PRECIO_UNITARIO INT, SUBTOTAL BIGINT, PRECIO BIGINT, PRIMARY KEY (ID));"
    cursor.execute(consulta)
    cursor.close()


def insertarDatos(connection, codigo, cantidad):
    iva = 0
    cursor = connection.cursor()
    query = "SELECT iva_producto FROM PRODUCTO WHERE id_producto = " + codigo
    cursor.execute(query)
    result = cursor.fetchone()
    iva = str(result[0])

    consulta = (
        "INSERT INTO AUX (ID_PRODUCTO, PRODUCTO, CANTIDAD, PRECIO_UNITARIO, SUBTOTAL, PRECIO) SELECT id_producto AS ID_PRODUCTO, des_producto as PRODUCTO, "
        + cantidad
        + " as CANTIDAD, precio_venta_actual as PRECIO_UNITARIO, (precio_venta_actual * "
        + cantidad
        + ") as SUBTOTAL, ((precio_venta_actual+(("
        + iva
        + "*precio_venta_actual)/100))*"
        + cantidad
        + ") as PRECIO FROM producto WHERE id_producto = "
        + codigo
        + ";"
    )
    cursor.execute(consulta)
    connection.commit()
    cursor.close()


def consultaVenta(connection):
    consulta = (
        "SELECT ID, PRODUCTO, CANTIDAD, PRECIO_UNITARIO, SUBTOTAL, PRECIO FROM AUX;"
    )
    db_data = pd.read_sql(consulta, connection)
    return db_data


def eliminarFila(connection, id):
    cursor = connection.cursor()
    consulta = "DELETE FROM AUX WHERE ID = " + str(id)
    cursor.execute(consulta)
    connection.commit()
    cursor.close()


def calcularTotalTabla(connection):
    consulta2 = "SELECT SUM(PRECIO) AS TOTAL FROM AUX;"
    db_data = pd.read_sql(consulta2, connection)
    return db_data


def calcularTotalValor(connection):
    cursor = connection.cursor()
    consulta2 = "SELECT SUM(PRECIO) AS TOTAL FROM AUX;"
    cursor.execute(consulta2)
    result = cursor.fetchone()
    cursor.close()
    return result[0]


def calcularSubtotal(connection):
    cursor = connection.cursor()
    consulta2 = "SELECT SUM(SUBTOTAL) AS SUBTOTAL FROM AUX;"
    cursor.execute(consulta2)
    result = cursor.fetchone()
    cursor.close()
    return result[0]


def nuevaFactura(connection, subtotal_venta, total_venta, id_cliente):
    cursor = connection.cursor()
    consulta = (
        "INSERT INTO factura_venta (subtotal_venta, total_venta, id_cliente) VALUES ("
        + str(subtotal_venta)
        + ", "
        + str(total_venta)
        + ", "
        + str(id_cliente)
        + ");"
    )
    cursor.execute(consulta)
    connection.commit()
    cursor.close()


def crear_detalle_factura():
    connection = connect_to_database()
    cursor = connection.cursor()
    cursor1 = connection.cursor()
    consulta1 = "SELECT ID_PRODUCTO FROM AUX;"
    cursor2 = connection.cursor()
    consulta2 = "SELECT CANTIDAD FROM AUX;"

    cursor1.execute(consulta1)
    result1 = cursor1.fetchall()

    cursor2.execute(consulta2)
    result2 = cursor2.fetchall()
    
    tamaño = len(result1)

    for i in range(tamaño):

        consulta = "INSERT INTO detalle_factura VALUES (%s, (SELECT MAX(ID_FACTURA) FROM FACTURA_VENTA), %s);"
        cursor.execute(consulta, (result1[i][0], result2[i][0]))

    cursor.close()
    cursor1.close()
    cursor2.close()
    connection.commit()
    connection.close()


def borraTabla():
    connection = connect_to_database()
    cursor = connection.cursor()
    query = "DROP TABLE IF EXISTS AUX;"
    cursor.execute(query)
    cursor.close()
    connection.close()
