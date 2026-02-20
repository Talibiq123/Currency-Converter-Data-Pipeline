import pyodbc

def get_connection():
    connection_string = (
        "DRIVER={ODBC Driver 17 for SQL Server};"
        "SERVER=localhost,1433;"
        "DATABASE=currency_converter_db;"
        "Trusted_Connection=yes;"
    )

    return pyodbc.connect(connection_string)
