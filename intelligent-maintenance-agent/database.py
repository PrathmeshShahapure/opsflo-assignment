import sqlite3
from pathlib import Path

DB_PATH=Path(__file__).parent / "maintenance.db"

def initialize_db():
    conn=sqlite3.connect(DB_PATH)
    conn.execute(""" Create Table if not exists complaints 
                    ( id Integer primary key autoincrement,
                      complaint text not null ,
                      category text not null check (category in ('Electrical', 'Mechanical', 'Sensor', 'Unknown')),
                      priority text not null check (priority in  ('Low', 'Medium', 'High')),
                      created_at text default current_timestamp
                    )
                """)
    conn.commit()
    conn.close()

def save_complaint(complaint,category,priority):
    conn=sqlite3.connect(DB_PATH)
    result=conn.execute(""" insert into complaints(complaint,category,priority) values(?,?,?)  """,[complaint,category,priority])
    conn.commit()
    id =result.lastrowid
    conn.close()
    return id

if __name__ == "__main__":
    initialize_db()
    print("DB Created Successfully")
    new_id = save_complaint("Motor is noisy", "Mechanical", "Medium")
    print("Saved with id:", new_id)