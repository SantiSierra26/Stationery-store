def inhabilitar(connection, id):

    cursor = connection.cursor()
    consulta = "UPDATE PRODUCTO SET estado = 'I' WHERE id_producto = " + str(id)
    cursor.execute(consulta)
    connection.commit()
    cursor.close()
