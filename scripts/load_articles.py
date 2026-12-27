"""Create the article table and load fetched article JSONL records."""

import json
import math
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "raw" / "articles.jsonl"
SCHEMA_PATH = ROOT / "sql" / "01_schema.sql"


def nullable_text(value):
    """Convert missing, NaN, and empty values from the source JSON to SQL NULL."""
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return None
    value = str(value).strip()
    return value or None


def read_articles(path):
    with path.open(encoding="utf-8") as source:
        for line_number, line in enumerate(source, start=1):
            if not line.strip():
                continue
            try:
                article = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON on line {line_number} of {path}") from exc

            url = nullable_text(article.get("url"))
            body = nullable_text(article.get("text"))
            if not url or not body:
                continue
            yield {
                "url": url,
                "publisher": nullable_text(article.get("publisher")),
                "source_date": nullable_text(article.get("date")),
                "locations": nullable_text(article.get("locations")),
                "body": body,
            }


def main():
    load_dotenv(ROOT / ".env")
    password = os.environ.get("DB_PASSWORD")
    if not password:
        raise SystemExit("DB_PASSWORD is missing; set it in the project .env file.")
    if not DATA_PATH.is_file():
        raise SystemExit(f"Article data file not found: {DATA_PATH}")

    database_url = URL.create(
        "postgresql+psycopg2",
        username="ofnir",
        password=password,
        host="localhost",
        port=5432,
        database="ofnir",
    )
    engine = create_engine(database_url)
    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    insert_sql = text("""
        INSERT INTO public.articles (url, publisher, source_date, locations, body)
        VALUES (:url, :publisher, :source_date, :locations, :body)
        ON CONFLICT (url) DO UPDATE SET
            publisher = EXCLUDED.publisher,
            source_date = EXCLUDED.source_date,
            locations = EXCLUDED.locations,
            body = EXCLUDED.body
    """)

    articles = list(read_articles(DATA_PATH))
    with engine.begin() as conn:
        conn.exec_driver_sql(schema_sql)
        if articles:
            conn.execute(insert_sql, articles)
        count = conn.execute(text("SELECT count(*) FROM public.articles")).scalar_one()

    print(f"Loaded or updated {len(articles)} records from {DATA_PATH.name}.")
    print(f"Total articles in database: {count}.")


if __name__ == "__main__":
    main()
