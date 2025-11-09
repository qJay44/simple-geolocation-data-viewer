import os
import sqlite3
import csv
import json
import pprint

DB_NAME = 'geo.db'

dbExists = os.path.exists(DB_NAME)

con = sqlite3.connect(DB_NAME) # create or connect (open)
cur = con.cursor()

if not dbExists:
    cur.execute('CREATE TABLE points(latitude REAL, longitude REAL, name TEXT)')
    # cur.execute("SELECT name FROM sqlite_master").fetchone() # check last created table by using the built-in table


def insert(filename: str):
    try:
        # NOTE: Only for the specific format
        if filename.endswith('.csv'):
            with open(filename, 'r', newline='') as f:
                csvReader = csv.reader(f)
                columns = csvReader.__next__()

                # The format
                if columns != ['id','name','state_id','state_code','state_name','country_id','country_code','country_name','latitude','longitude','wikiDataId']:
                    print('[Error] Unsupported format')
                    exit(1)

                for row in csvReader:
                    lat: float = float(row[8])
                    lon: float = float(row[9])
                    name: str = row[1].replace("'", '"')

                    cur.execute(f"INSERT INTO points VALUES ({lat}, {lon}, '{name}')")

        elif filename.endswith('.geojson'):
            with open(filename, 'r') as f:
                for feauture in json.load(f)['features']:
                    geometry = feauture['geometry']
                    featureType = geometry['type']

                    if featureType == 'Polygon':
                        lastPolygonName: None | str = cur.execute(f"SELECT name FROM points WHERE name LIKE 'Polygon#%' ORDER BY name DESC").fetchone()[0]
                        lastId: int = 0 if lastPolygonName == None else int(lastPolygonName.split('#')[1])

                        for polygon in geometry['coordinates']:
                            for coord in polygon:
                                lat = float(coord[1])
                                lon = float(coord[0])
                                name = f'{featureType}#{lastId + 1}'
                                cur.execute(f"INSERT INTO points VALUES ({lat}, {lon}, '{name}')")
                    else:
                        print(f'[Error] Unsupported feature [{featureType}]')

        else:
            raise FileNotFoundError

    except FileNotFoundError:
        print(f"[Error] can't find [{filename}]")
        exit(1)


    con.commit()


def show():
    pprint.pprint(cur.execute('SELECT * FROM points').fetchall())


def search(**kwargs):
    cmd = f'SELECT * FROM points WHERE'

    latitude = kwargs.get('latitude')
    longitude = kwargs.get('longitude')

    if latitude != None:
        cmd += f' latitude={latitude}'

        if longitude != None:
            cmd += f' AND longitude={longitude}'

    elif longitude != None:
        cmd += f' longitude={longitude}'

    pprint.pprint(cur.execute(cmd).fetchall())


# insert('map.geojson')
# insert('cities.csv')
# show()
search(latitude=-19.75, longitude=30.16667)

