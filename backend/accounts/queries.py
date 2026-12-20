import sqlite3
from config import DATABASE_PATH


conn = sqlite3.connect(DATABASE_PATH)
cursor = conn.cursor()

conn.row_factory = sqlite3.Row


def read(table_name, column_name, value):
    
    cursor.execute(
        f"SELECT * FROM {table_name} "
        f"WHERE {column_name} = ?",
        (value,)
    )
    
    return cursor.fetchone()   
    
    
def create(table_name, addons):
    
    for column, value in addons.items():
        
        cursor.execute(
            f"INSERT INTO {table_name} ({column})",
            (value,)
        )

    conn.commit()   
    
    
def update(addons):
    
    for table_name, column, column_value, where_column, where_value in addons:
        
        cursor.execute(
            f"UPDATE {table_name} SET {column} = ?"
            f"WHERE {where_column} = ?",
            (column_value , where_value)
        )
    
    conn.commit()
    
    
def delete(table_name, column_name, value):
    
    cursor.execute(
        f"DELETE FROM {table_name} "
        f"WHERE {column_name} = ?",
        (value,)
    )
    
    conn.commit()   