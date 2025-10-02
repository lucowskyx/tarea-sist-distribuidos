from fastapi import FastAPI
from pydantic import BaseModel
from rouge_score import rouge_scorer

app=FastAPI(title='scorer_api')
sc=rouge_scorer.RougeScorer(['rougeL'],use_stemmer=True)

class Pair(BaseModel):
    gold:str
    pred:str

@app.get('/health')
def health():
    return {'ok':True}

@app.post('/score')
def score(p:Pair):
    r=sc.score(p.gold or '', p.pred or '')['rougeL']
    return {'rougeL':{'precision':r.precision,'recall':r.recall,'fmeasure':r.fmeasure}}