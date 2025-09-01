import pandas as pd
import os            #helps to interact with operating system
from sqlalchemy import create_engine#to interact with databases create engine creats a connection with database if not exists
import logging
import time
logging.basicConfig(
    filename="logs/ingestion_db.log",
    level = logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s",
    filemode = "a"
)

engine = create_engine('sqlite:///inventory.db')#creating databse called inventory

def ingest_db(df,table_name,engine):#Saves a pandas DataFrame df into a SQL table named table_name using the engine connection.
    df.to_sql(table_name,con=engine,if_exists = 'replace',index=False)

def load_raw_data():
    start=time.time()
    for file in os.listdir('data'):
        if '.csv' in file:
            df=pd.read_csv('data/'+file)
            logging.info(f'Ingesting {file} in db')
            ingest_db(df,file[:-4],engine)
    end = time.time()
    total_time=(end-start)/60
    logging.info('____________Ingestion completed_________________')
    logging.info(f'Total time taken:{total_time} min')
    
#ingest = feed data into the database

    
if __name__ == '__main__':
    load_raw_data()