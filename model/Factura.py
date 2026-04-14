from flask import render_template
import pandas as pd
from model.Connection import *


def mostrarTodo(connection):
    connection = connect_to_database()
    consulta = (
        "SELECT des_producto, id_factura, cantidad_vendida FROM detalle_factura natural join producto order by id_factura ;"
    )
    db_data = pd.read_sql(consulta, connection)
    return db_data
