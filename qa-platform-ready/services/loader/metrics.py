import os, argparse, pandas as pd, matplotlib.pyplot as plt
from sqlalchemy import create_engine
DB=os.getenv('POSTGRES_DB','qa')
USER=os.getenv('POSTGRES_USER','qauser')
PWD=os.getenv('POSTGRES_PASSWORD','secret')
HOST=os.getenv('POSTGRES_HOST','db')
PORT=os.getenv('POSTGRES_PORT','5432')
e=create_engine(f'postgresql+psycopg2://{USER}:{PWD}@{HOST}:{PORT}/{DB}',future=True)
def export(outdir):
    os.makedirs(outdir,exist_ok=True)
    q=('SELECT arrival_dist, popularity_dist, policy, cache_size, '
       'COUNT(*) as n, SUM(CASE WHEN hit THEN 1 ELSE 0 END)::float/COUNT(*) as hit_rate, '
       'AVG(latency_ms) as avg_latency, AVG(score) as avg_score '
       'FROM interactions GROUP BY arrival_dist, popularity_dist, policy, cache_size ORDER BY hit_rate DESC;')
    df=pd.read_sql(q,e)
    df.to_csv(os.path.join(outdir,'summary.csv'),index=False)
    if not df.empty:
        dfp=df.groupby('policy')['hit_rate'].mean().reset_index()
        plt.figure()
        plt.bar(dfp['policy'],dfp['hit_rate'])
        plt.title('Hit rate promedio por política')
        plt.ylabel('hit_rate')
        plt.xlabel('policy')
        plt.tight_layout()
        plt.savefig(os.path.join(outdir,'hitrate_por_politica.png'))
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--out',required=True)
    a=ap.parse_args(); export(a.out)