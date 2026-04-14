import mysql.connector

class ModeloCliente:
    def __init__(self):
                self.conexion = mysql.connector.connect(
                host='localhost',
                user='root',
                password='Admin26*',
                database='rositadbfinal'
                )
                self.cursor = self.conexion.cursor()


    def insertar_cliente(self, nombre, telefono, direccion, estado, cedula):
        query = "INSERT INTO cliente (id_cliente, nombre_cliente, telefono, direccion, estado) VALUES (%s, %s, %s, %s, %s)"
        datos = (cedula, nombre, telefono, direccion, estado)

        try:
            self.cursor.execute(query, datos)
            self.conexion.commit()
            print("Cliente insertado correctamente")
            return True
        except mysql.connector.Error as err:
            print("Error al insertar cliente:", err)
            return False

    def consultar_cliente(self, cedula):
        query = "SELECT * FROM cliente WHERE cedula = %s"
        datos = (cedula,)

        self.cursor.execute(query, datos)
        cliente = self.cursor.fetchone()

        return cliente
