import os, argparse, pandas as pd
from sqlalchemy import create_engine
DB=os.getenv('POSTGRES_DB','qa')
USER=os.getenv('POSTGRES_USER','qauser')
PWD=os.getenv('POSTGRES_PASSWORD','secret')
HOST=os.getenv('POSTGRES_HOST','db')
PORT=os.getenv('POSTGRES_PORT','5432')
e=create_engine(f'postgresql+psycopg2://{USER}:{PWD}@{HOST}:{PORT}/{DB}',future=True)
def main(path,limit=None):
    df=pd.read_csv(path)
    df.columns=[c.strip().lower() for c in df.columns]
    m={}
    for k in ['class','class_index']:
        if k in df.columns: m['class_index']=k
    for k in ['title','question_title']:
        if k in df.columns: m['title']=k
    for k in ['content','question_content','question']:
        if k in df.columns: m['content']=k
    for k in ['bestanswer','best_answer','answer']:
        if k in df.columns: m['best_answer']=k
    use=df[[m['class_index'],m['title'],m['content'],m['best_answer']]].rename(columns={
        m['class_index']:'class_index', m['title']:'title', m['content']:'content', m['best_answer']:'best_answer'})
    if limit: use=use.iloc[:int(limit)]
    use.to_sql('questions',e,if_exists='append',index=False,method='multi',chunksize=1000)
    print(f'Insertadas {len(use)} filas en questions')
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('csv_path'); ap.add_argument('--limit',type=int,default=None)
    a=ap.parse_args(); main(a.csv_path,a.limit)