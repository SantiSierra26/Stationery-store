from flask import render_template
import pandas as pd
from model.Connection import *


def mostrarFactura(connection):
    connection = connect_to_database()
    consulta = (
        "SELECT id_factura, nombre_cliente, total_venta, fecha_venta FROM factura_venta natural join producto natural join cliente ORDER BY fecha_venta DESC;"
    )
    db_data = pd.read_sql(consulta, connection)
    return db_data
