#!/usr/bin/env python
# coding: utf-8

import click
import pandas as pd
from sqlalchemy import create_engine
from tqdm.auto import tqdm
import numpy as np

@click.command()
@click.option('--pg-user', default='root', help='PostgreSQL user')
@click.option('--pg-pass', default='root', help='PostgreSQL password')
@click.option('--pg-host', default='localhost', help='PostgreSQL host')
@click.option('--pg-port', default=5432, type=int, help='PostgreSQL port')
@click.option('--pg-db', default='ny_taxi', help='PostgreSQL database name')
@click.option('--year', required=True, type=int, help='Year of the data')
@click.option('--month', required=True, type=int, help='Month of the data')
@click.option('--target-table', default='yellow_taxi_data', help='Target table name')
@click.option('--chunksize', default=100000, type=int, help='Chunk size for ingestion')
def run(pg_user, pg_pass, pg_host, pg_port, pg_db, year, month, target_table, chunksize):
    """Ingest NYC taxi data (Parquet) into PostgreSQL database."""
    
    # Updated to the official NYC TLC Cloudfront URL
    prefix = 'https://d37ci6vzurychx.cloudfront.net/trip-data'
    url = f'{prefix}/green_tripdata_{year}-{month:02d}.parquet'
    
    print(f"Connecting to Postgres at {pg_host}:{pg_port}...")
    engine = create_engine(f'postgresql://{pg_user}:{pg_pass}@{pg_host}:{pg_port}/{pg_db}')

    print(f"Downloading and reading parquet file: {url}")
    # Note: Requires 'pyarrow' installed in your Docker image
    df = pd.read_parquet(url)
    
    print(f"File loaded. Total rows: {len(df)}")

    # Create the table schema (replaces old table if exists)
    print("Creating table structure...")
    df.head(0).to_sql(name=target_table, con=engine, if_exists='replace')

    print(f"Ingesting into table: {target_table}...")
    
    # Using range and iloc is much safer for large dataframes
    for i in tqdm(range(0, len(df), chunksize)):
        df_chunk = df.iloc[i : i + chunksize]
        df_chunk.to_sql(
            name=target_table,
            con=engine,
            if_exists='append'
        )

    print("Success! Ingestion complete.")

if __name__ == '__main__':
    run()