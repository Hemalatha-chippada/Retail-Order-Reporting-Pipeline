from getpass import getpass
import mysql.connector

def get_connection():
    return mysql.connector.connect(
        host="localhost", user="root",
        password=getpass("Enter MySQL password: ")
    )
