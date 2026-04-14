import mysql.connector
class ModeloProveedor:
        def __init__(self):
                self.conexion = mysql.connector.connect(
                host='localhost',
                user='root',
                password='Admin26*',
                database='rositadbfinal'
                )        
                self.cursor = self.conexion.cursor()
                        
                       

        def insertar_proveedor(self, nombre, telefono, direccion, estado, empresa):
                query = "INSERT INTO proveedor (nombre_proveedor, telefono_proveedor, direccion_proveedor, estado_proveedor, nombre_empresa) VALUES (%s, %s, %s, %s, %s)"
                datos = (nombre, telefono, direccion, estado, empresa)
                self.cursor.execute(query, datos)
                self.conexion.commit()

        def consultar_proveedor(self, nombre, empresa):
                query = "SELECT * FROM proveedor WHERE nombre_proveedor = %s AND nombre_empresa = %s"
                datos = (nombre,empresa,)

                self.cursor.execute(query, datos)
                proveedor = self.cursor.fetchone()

                return proveedor

