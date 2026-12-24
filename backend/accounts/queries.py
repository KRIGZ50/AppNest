import sqlite3
import os
from ..config import DATABASE_PATH


conn = sqlite3.connect(DATABASE_PATH, check_same_thread = False)
conn.row_factory = sqlite3.Row

cursor = conn.cursor()


def read(table_name, column_name, value):
    cursor.execute(
        f"SELECT * FROM {table_name} "
        f"WHERE {column_name} = ?",
        (value,)
    )

    return cursor.fetchone()
    
    
def create(table_name, addons):
    
    print("FROM QUERIES.PY", table_name, addons)
    
    columns = ""
    placeholders = ""
    
    no_columns = len(addons.keys())
    
    for column in addons.keys():
        columns += f"{column}" + ", "
        
    for i in range(no_columns):
        placeholders += "?, "
        
    columns = columns.rstrip(", ")
    placeholders = placeholders.rstrip(", ")
        
    cursor.execute(
            f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})",
            (tuple(addons.values()))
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