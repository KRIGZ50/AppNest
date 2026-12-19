import sqlite3
from config import DATABASE_PATH


conn = sqlite3.connect(DATABASE_PATH)
cursor = conn.cursor()


def read(table_name, column_name, value):
    
    cursor.execute(
        f"SELECT * FROM {table_name}"
        f"WHERE {column_name} = ?",
        (value,)
    )
    
    result = cursor.fetchone()   
    
    
def create(table_name, column_name, value):
    
    cursor.execute(
        f"INSERT INTO {table_name} ({column_name}) VALUES (?)",
        (value,)
    )

    conn.commit()   
    
    
def update(table_name, column, value, where_column, where_value):
    
    cursor.execute(
        f"UPDATE {table_name} SET {column} = ?"
        f"WHERE {where_column} = ?",
        (value, where_value)
    )
    
    conn.commit()   
    
def delete(table_name, column_name, value):
    
    cursor.execute(
        f"DELETE FROM {table_name} "
        f"WHERE {column_name} = ?",
        (value,)
    )
    
    conn.commit()   