import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()
url = f"postgresql+psycopg2://ofnir:{os.environ['DB_PASSWORD']}@localhost:5432/ofnir"
with create_engine(url).connect() as conn:
    print(conn.execute(text("SELECT PostGIS_Version();")).scalar())
    print(conn.execute(text("SELECT count(*) FROM articles;")).scalar(), "articles")