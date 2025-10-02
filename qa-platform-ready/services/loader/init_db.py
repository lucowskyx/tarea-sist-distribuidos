import os
from sqlalchemy import create_engine, text
DB=os.getenv('POSTGRES_DB','qa')
USER=os.getenv('POSTGRES_USER','qauser')
PWD=os.getenv('POSTGRES_PASSWORD','secret')
HOST=os.getenv('POSTGRES_HOST','db')
PORT=os.getenv('POSTGRES_PORT','5432')
e=create_engine(f'postgresql+psycopg2://{USER}:{PWD}@{HOST}:{PORT}/{DB}',future=True)
schema='CREATE TABLE IF NOT EXISTS questions(id SERIAL PRIMARY KEY, class_index INT, title TEXT, content TEXT, best_answer TEXT);CREATE TABLE IF NOT EXISTS interactions(id SERIAL PRIMARY KEY, ts TIMESTAMP DEFAULT NOW(), question_id INT REFERENCES questions(id),hit BOOLEAN, policy TEXT, cache_ttl INT, cache_size TEXT,arrival_dist TEXT, popularity_dist TEXT, latency_ms INT, llm_response TEXT, score FLOAT);CREATE INDEX IF NOT EXISTS idx_interactions_qid ON interactions(question_id);'
with e.begin() as c:
    c.execute(text(schema))
print('OK: tablas creadas')