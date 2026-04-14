import mysql.connector


class Connection:
    """
    This class is used to establish the connection to a MySQL database.
    """


def connect_to_database():
    """
        Establishes the connection to the database and returns the connection object.
        Parameters:
        ----------
        host : str
            The database host name. In this case, 'localhost' is used.
        database : str
            The name of the database to which you want to connect. In this case, 'final_project' is used.
        user : str
            The username to authenticate to the database. In this case, 'root' is used.
        password : str
            The password to authenticate to the database. In this case, '0000' is used.
        Return:
        -------
        connection : connection object
            The database connection object.
        """
    connection = mysql.connector.connect(
        host='localhost',
        user='root',
        password='Admin26*',
        database='rositadbfinal'
    )
    return connection
