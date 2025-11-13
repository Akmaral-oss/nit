from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime
import os
import pandas as pd
from sqlalchemy import create_engine

PG_URI = 'postgresql+psycopg2://airflow:airflow@postgres:5432/airflow'
DATA_DIR = '/opt/airflow/data'

def load_csv_and_excels_to_postgres():
    engine = create_engine(PG_URI)

    # CSV
    file_path = os.path.join(DATA_DIR, 'cks_synthetic.csv')
    df = pd.read_csv(file_path, sep=";")
    df.columns = [c.lower().strip().replace(" ", "_") for c in df.columns]
    df.to_sql('cks_synthesis', engine, if_exists='replace', index=False)
    print(f"Загружено {len(df)} строк в cks_synthesis.")

    # XLSX
    xlsx_files = sorted([f for f in os.listdir(DATA_DIR) if f.lower().endswith('.xlsx')])[:6]
    for file in xlsx_files:
        file_path = os.path.join(DATA_DIR, file)
        df = pd.read_excel(file_path)
        df.columns = [c.lower().strip().replace(" ", "_") for c in df.columns]
        table_name = os.path.splitext(file)[0].lower()
        df.to_sql(table_name, engine, if_exists='replace', index=False)
        print(f"Загружено {len(df)} строк в {table_name}.")

with DAG(
    dag_id='load_to_postgresql',
    start_date=datetime(2025, 1, 1),
    schedule_interval=None,
    catchup=False,
    tags=["postgres", "superset", "etl"]
) as dag:

    load_task = PythonOperator(
        task_id='load_csv_and_excel_to_postgres',
        python_callable=load_csv_and_excels_to_postgres
    )
