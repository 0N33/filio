import sqlite3
import os 
from datetime import datetime

#creating file in database
db_path = os.path.join(os.path.dirname(__file__), "filio.db")





def init_db():
    #pipeline for database and script
    conn = sqlite3.connect(db_path)

    cursor = conn.cursor()
    cursor.execute("""

        CREATE TABLE IF NOT EXISTS files(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT,
                file_size INTEGER,
                is_chunked INTEGER,
                total_chunks INTEGER,
                upload_date TEXT
        )

    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chunks(
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   filename TEXT,
                   file_id INTEGER,
                   chunk_index INTEGER,
                   message_id INTEGER,
                   chunk_size INTEGER
                   
                   
                   )               
                   
                   
    """)

    conn.commit()
    conn.close()



def get_file(filename):
    #pipeline for database and script
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM files WHERE filename = ?", (filename,))
    row = cursor.fetchone()

    conn.close()
    return row




def save_file(filename, file_size, total_chunks, is_chunked):
    
    #pipeline

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    #date
    upload_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    #list of column
    file_chunk = (filename,file_size, total_chunks, is_chunked, upload_date)
    

    #inserting 

    cursor.execute("""
                   
        INSERT INTO files (filename, file_size, total_chunks, is_chunked, upload_Date)
        VALUES (?,?,?,?,?)
    """, file_chunk)

    conn.commit()
    file_id = cursor.lastrowid
    conn.close()
    return file_id


def save_chunk(file_id, chunk_index, message_id, chunk_size):

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    #list of coloumn
    file_chunk = (file_id, chunk_index, message_id, chunk_size)


    cursor.execute("""
        INSERT INTO chunks(file_id, chunk_index, message_id, chunk_size)
        VALUES (?,?,?,?)                  
    """,file_chunk)

    
    conn.commit()
    conn.close()

def get_chunks(filename):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM files WHERE filename = ?", (filename,))
    file_row = cursor.fetchone()


    if file_row is None:
        return None
    
    file_id = file_row[0]

    #it is selcting message from chunks where file id = input value such that ordering it by chunk index in ascending order
    cursor.execute("""
        SELECT message_id FROM chunks
        WHERE file_id = ?
        ORDER BY chunk_index ASC
    """, (file_id,))

    chunks = cursor.fetchall()
    conn.close()
    return chunks


