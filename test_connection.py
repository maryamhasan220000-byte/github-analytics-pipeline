import os 
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
load_dotenv()
db_user = os.getenv('DB_USER')
db_password = os.getenv('DB_PASSWORD')
db_host = os.getenv('DB_HOST')
db_port = os.getenv('DB_PORT')
db_name = os.getenv('DB_NAME')

connection_string = f"postgresql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"

engine = create_engine(connection_string)
try:
    with engine.connect() as connection:
        result = connection.execute(text("SELECT version();"))
        print("CONNECTION SUCCESSFUL")
        print(result.fetchone())
except Exception as e:
    print("CONNECTION FAILED")
    print(e)
