import pandas as pd
from sqlalchemy import create_engine

def ingest_zones():
    # Database connection details
    # Use 'localhost' if running the script on your machine, 
    # or the container name (e.g., 'pgdatabase') if running inside a Docker network
    user = 'root'
    password = 'root'
    host = 'pgdatabase'
    port = '5432'
    db = 'ny_taxi'
    table_name = 'zones'
    csv_name = 'taxi_zone_lookup.csv'

    # Create the engine
    engine = create_engine(f'postgresql://{user}:{password}@{host}:{port}/{db}')

    # Read the CSV
    df_zones = pd.read_csv(csv_name)

    # Ingest to Postgres
    # 'replace' will drop the table if it exists and create a new one
    print(f"Ingesting {len(df_zones)} rows into table '{table_name}'...")
    df_zones.to_sql(name=table_name, con=engine, if_exists='replace', index=False)
    print("Ingestion complete!")

if __name__ == '__main__':
    ingest_zones()