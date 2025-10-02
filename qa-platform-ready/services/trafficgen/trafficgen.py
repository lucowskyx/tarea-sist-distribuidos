import os, time, argparse, numpy as np, httpx
from sqlalchemy import create_engine, text
from tqdm import trange
DB=os.getenv('POSTGRES_DB','qa'); USER=os.getenv('POSTGRES_USER','qauser')
PWD=os.getenv('POSTGRES_PASSWORD','secret'); HOST=os.getenv('POSTGRES_HOST','db')
PORT=os.getenv('POSTGRES_PORT','5432')
e=create_engine(f'postgresql+psycopg2://{USER}:{PWD}@{HOST}:{PORT}/{DB}',future=True)
TTL=int(os.getenv('REDIS_TTL_SECONDS','86400')); CS=os.getenv('CACHE_MAXMEMORY','100mb')
POL=os.getenv('CACHE_LABEL','allkeys-lru')
CACHE=os.getenv('CACHE_URL','http://cache_api:8001')
RESP=os.getenv('RESP_URL','http://responder_api:8002')
SCOR=os.getenv('SCOR_URL','http://scorer_api:8003')
def pick_q(pop,n):
    if pop=='zipf':
        a=1.1; ranks=np.arange(1,n+1); w=1/np.power(ranks,a); w=w/w.sum()
        return int(np.random.choice(np.arange(1,n+1), p=w))
    return int(np.random.randint(1,n+1))
def sleep_arr(arr):
    if arr=='poisson': time.sleep(np.random.exponential(0.01))
    else: time.sleep((np.random.pareto(2.0)+1)*0.005)
def get_q(qid):
    with e.begin() as c:
        return c.execute(text('SELECT id,title,content,best_answer FROM questions WHERE id=:i'),{'i':int(qid)}).first()
def rec(**k):
    with e.begin() as c:
        c.execute(text(
          'INSERT INTO interactions(question_id,hit,policy,cache_ttl,cache_size,arrival_dist,popularity_dist,latency_ms,llm_response,score) '
          'VALUES(:qid,:hit,:pol,:ttl,:cs,:arr,:pop,:lat,:resp,:score)'), k)
def main(iters,arr,pop):
    with e.begin() as c: n=c.execute(text('SELECT COUNT(*) FROM questions')).scalar()
    print(f'questions loaded: {n}', flush=True)
    client=httpx.Client(timeout=60)
    for _ in trange(iters):
        qid=pick_q(pop,n); row=get_q(qid)
        if row is None: continue
        qt=(row.title or '')+' '+(row.content or '')
        t0=time.time()
        r=client.get(f'{CACHE}/check',params={'q_id':qid}); r.raise_for_status()
        data=r.json()
        if data.get('hit'):
            lat=int((time.time()-t0)*1000)
            rec(qid=qid,hit=True,pol=POL,ttl=TTL,cs=CS,arr=arr,pop=pop,lat=lat,resp=data.get('answer'),score=None)
        else:
            rr=client.post(f'{RESP}/answer',json={'question':qt}); rr.raise_for_status()
            ans=rr.json().get('answer','')
            ss=client.post(f'{SCOR}/score',json={'gold':row.best_answer or '','pred':ans}); ss.raise_for_status()
            s=ss.json()['rougeL']['fmeasure']
            client.post(f'{CACHE}/store',json={'q_id':qid,'answer':ans})
            lat=int((time.time()-t0)*1000)
            rec(qid=qid,hit=False,pol=POL,ttl=TTL,cs=CS,arr=arr,pop=pop,lat=lat,resp=ans,score=s)
        sleep_arr(arr)
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--iterations',type=int,default=1000)
    ap.add_argument('--arrival',choices=['poisson','pareto'],default='poisson')
    ap.add_argument('--popularity',choices=['uniform','zipf'],default='zipf')
    a=ap.parse_args(); main(a.iterations,a.arrival,a.popularity)