# Plataforma Q&A Entrega 1

## Pasos rápidos
1) `cp .env.example .env`  (FOTO .env)
2) `docker compose up -d db redis ollama` y si usarás LLM local: `docker compose exec ollama ollama pull ${OLLAMA_MODEL:-llama3.1}`  (FOTO ps)
3) `docker compose run --rm loader python init_db.py`  (FOTO tablas)
4) Descargar Yahoo! Answers train.csv y dejarlo en `data/train.csv`
5) `docker compose run --rm loader python load_dataset.py /data/train.csv --limit 12000`  (FOTO insertadas)
6) `docker compose up -d cache_api responder_api scorer_api`  (FOTO logs Uvicorn)
7) Probar `/health` en 8001, 8002, 8003  (FOTO respuestas)
8) `docker compose up -d trafficgen` y luego `docker compose run --rm loader python metrics.py --out /data/expA`  (FOTO CSV/PNG)
9) Cambiar `CACHE_LABEL=allkeys-lfu` en `.env`, recrear `redis` y repetir (expB)  (FOTO comparación)
10) `SELECT COUNT(*) FROM interactions;`  (FOTO > 10000)