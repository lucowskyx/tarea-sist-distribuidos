import os
from fastapi import FastAPI
from pydantic import BaseModel
from redis import asyncio as aioredis

REDIS_HOST=os.getenv('REDIS_HOST','redis')
REDIS_PORT=int(os.getenv('REDIS_PORT','6379'))
REDIS_DB=int(os.getenv('REDIS_DB','0'))
TTL=int(os.getenv('REDIS_TTL_SECONDS','86400'))

app=FastAPI(title='cache_api')
redis=None

class StoreItem(BaseModel):
    q_id:int
    answer:str

@app.on_event('startup')
async def startup():
    global redis
    redis=aioredis.Redis(host=REDIS_HOST,port=REDIS_PORT,db=REDIS_DB,decode_responses=True)
    await redis.ping()

@app.get('/health')
async def health():
    return {'ok':True}

@app.get('/check')
async def check(q_id:int):
    val=await redis.get(f'q:{q_id}')
    return {'hit': val is not None, 'answer': val}

@app.post('/store')
async def store(item:StoreItem):
    await redis.set(f'q:{item.q_id}', item.answer, ex=TTL)
    return {'stored': True}