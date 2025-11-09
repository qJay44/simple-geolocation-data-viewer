import os
import sqlite3
import csv

DB_NAME = 'geo.db'

dbExists = os.path.exists(DB_NAME)

con = sqlite3.connect(DB_NAME) # create or connect (open)
cur = con.cursor()

if not dbExists:
    cur.execute('CREATE TABLE points(latitude REAL, longitude REAL, name TEXT)')
    # cur.execute("SELECT name FROM sqlite_master").fetchone() # check last create table by using the built-in table


# NOTE: Only for the specific format
def insert(filename: str):
    if filename.endswith('.csv'):
        with open(filename, 'r', newline='') as f:
            csvReader = csv.reader(f)
            columns = csvReader.__next__()

            # Only will work if csv made of these columns
            if columns != ['id','name','state_id','state_code','state_name','country_id','country_code','country_name','latitude','longitude','wikiDataId']:
                print('[Error] Unsupported format')
                exit(1)

            for row in csvReader:
                lat: float = float(row[8])
                lon: float = float(row[9])
                name: str = row[1].replace("'", '"')

                cur.execute(f"INSERT INTO points VALUES ({lat}, {lon}, '{name}')")

    con.commit()


def all(): ...
def filter(): ...

# insert('cities.csv')

