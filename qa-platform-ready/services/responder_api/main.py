import os, json
from fastapi import FastAPI
from pydantic import BaseModel
import httpx

LLM_PROVIDER=os.getenv('LLM_PROVIDER','stub').lower()
GEMINI_API_KEY=os.getenv('GEMINI_API_KEY','')
OLLAMA_BASE_URL=os.getenv('OLLAMA_BASE_URL','http://ollama:11434')
OLLAMA_MODEL=os.getenv('OLLAMA_MODEL','llama3.1')

app=FastAPI(title='responder_api')

class Q(BaseModel):
    question:str

@app.get('/health')
async def health():
    return {'ok':True,'provider':LLM_PROVIDER}

async def answer_stub(prompt:str)->str:
    return f'Respuesta aproximada: {prompt[:200]}...'

async def answer_ollama(prompt:str)->str:
    async with httpx.AsyncClient(timeout=120) as c:
        r=await c.post(f'{OLLAMA_BASE_URL}/api/generate',json={'model':OLLAMA_MODEL,'prompt':prompt})
        r.raise_for_status()
        return r.json().get('response','').strip() or 'sin_respuesta'

async def answer_gemini(prompt:str)->str:
    if not GEMINI_API_KEY:
        return 'GEMINI_API_KEY no configurada'
    url=f'https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={GEMINI_API_KEY}'
    payload={'contents':[{'parts':[{'text':prompt}]}]}
    async with httpx.AsyncClient(timeout=120) as c:
        r=await c.post(url,json=payload)
        r.raise_for_status()
        data=r.json()
        try:
            return data['candidates'][0]['content']['parts'][0]['text']
        except Exception:
            return json.dumps(data)[:400]

@app.post('/answer')
async def answer(q:Q):
    prompt=f'Contesta breve y claro: {q.question}'
    if LLM_PROVIDER=='ollama':
        txt=await answer_ollama(prompt)
    elif LLM_PROVIDER=='gemini':
        txt=await answer_gemini(prompt)
    else:
        txt=await answer_stub(prompt)
    return {'answer':txt}