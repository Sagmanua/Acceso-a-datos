import mysql.connector
from mysql.connector import errorcode
from os import environ


conexion = mysql.connector.connect(
    host="localhost",
    user="app_biblioteca",
    password="Biblio_2026",
    database="biblioteca",
    unix_socket=environ.get("MYSQL_UNIX_SOCKET"),
    autocommit=False,
)

try:
    cursor = conexion.cursor()
    try:
        print("=== Listado de libros ===")
        cursor.callproc("listar_libros", ())
        for filas in cursor.stored_results():
            for id_libro, titulo, autor, ejemplares in filas.fetchall():
                print(f"{id_libro} - {titulo} ({autor}) - {ejemplares} ejemplares")

        print()
        print("=== Libros de Federico García Lorca ===")
        cursor.callproc("buscar_por_autor", ("Federico García Lorca",))
        for filas in cursor.stored_results():
            for titulo, ejemplares in filas.fetchall():
                print(f"{titulo} - {ejemplares} ejemplares")

        print()
        print("=== Total de libros ===")
        resultado = cursor.callproc("contar_libros", (0,))
        print(f"Hay {resultado[0]} libros en la biblioteca")

        for id_libro in (1, 4):
            print()
            print(f"=== Préstamo del libro {id_libro} ===")
            try:
                cursor.callproc("prestar_libro", (id_libro,))
                conexion.commit()
                print("Préstamo registrado")
            except mysql.connector.Error as e:
                conexion.rollback()
                print(f"Error: {e.msg}")

        print()
        print("=== Prueba de permisos ===")
        try:
            cursor.execute("SELECT * FROM libros")
        except mysql.connector.Error as e:
            if e.errno != errorcode.ER_TABLEACCESS_DENIED_ERROR:
                raise
            print(f"Acceso denegado: {e.msg}")
        else:
            cursor.fetchall()
            raise RuntimeError("La cuenta tiene permiso SELECT sobre libros.")
    finally:
        cursor.close()
finally:
    conexion.close()
