import sqlite3
from datetime import datetime

import os
DB_NAME= os.getenv('TEST_DATABASE','Maindatabase.db')

def get_connection():
    return sqlite3.connect(DB_NAME)
def create_table():
    conn= get_connection()
    cursor= conn.cursor()
    cursor.execute("""
                   CREATE TABLE IF NOT EXISTS pageinfo (
                       id INTEGER PRIMARY KEY AUTOINCREMENT,
                       url TEXT UNIQUE,
                       title TEXT,
                       timestamp TEXT,
                       content TEXT
                   )
                   """)
    conn.commit()
    conn.close()

def close_connections():
    import gc
    gc.collect()

def save_to_database(news_pages):
    if not news_pages:  
        return False
    conn = get_connection()
    cursor = conn.cursor()
    timestamp = datetime.now().strftime("%d/%m/%Y, %H:%M:%S")
    try:
        for page in news_pages:
            if not page:  
                continue
            for news in page:
                cursor.execute("""
                            INSERT OR IGNORE INTO pageinfo (url, title, content, timestamp)
                            VALUES (?,?,?,?)
                            """, (news['url'], news['title'], news['content'], timestamp))
        conn.commit()
        conn.close()
        return True
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        conn.close()
        return False
    except Exception as e: 
        print(f"Unexpected error: {e}")
        conn.close()
        return False
    
    
def get_all():
    conn= get_connection()
    cursor= conn.cursor()
    result= cursor.execute("""
                    SELECT * FROM pageinfo
                    """).fetchall()
    conn.commit()
    conn.close()
    return result


def delete_all_database():
    conn= get_connection()
    cursor= conn.cursor()
    try:
        cursor.execute("""
                    DELETE FROM pageinfo
                    """)
        conn.commit()
        conn.close()
        return True
    except sqlite3.Error as e:
        conn.commit()
        conn.close()
        return e

if __name__=='__main__':
    print(get_all())
    