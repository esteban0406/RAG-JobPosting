# Demo de JobAI en la sustentación (portátil)

Preparada el 10-dic-2026 para la sustentación del 11-dic. Corre la **configuración evaluada** de la tesis sobre el **corpus congelado** (`corpus-2026-10-14-clean.dump`, SHA-256 `5c23afbe…9871`: 1.068 ofertas y 4.013 fragmentos), en el portátil sin GPU.

## Qué corre

| Pieza | Dónde | Configuración |
|---|---|---|
| Postgres + pgvector | `job-posting-db` (compose), base `jobpostings_eval` | corpus restaurado sobre las migraciones de Prisma (tablas de usuarios vacías) |
| Qdrant | `job-posting-qdrant` (compose), colección `job_chunks` | 4.013 puntos copiados de pgvector con `qdrant:backfill --recreate` |
| Embeddings + reordenador | `jobai-embeddings-demo` (`docker run`, CPU) | multilingual-e5-base; Qwen3-Reranker-0.6B (ver «Reordenador») |
| Backend | `node dist/src/main` en :4000 | `NODE_ENV=development` (**obligatorio**: con `production` los embeddings pasan a Gemini y no coinciden con el corpus), `VECTOR_BACKEND=qdrant`, híbrida, filtros, ingesta desactivada |
| Generador | Groq, `qwen/qwen3.8-27b` | el de la tesis; dos claves con rotación |
| Frontend | `pnpm start` en :3000 | compilado con `next build` |

El `docker-compose.yml` no sirve para el embedding server en este portátil porque reserva una GPU NVIDIA; por eso va con `docker run`.

## Reordenador: desactivado en el portátil

Medido el 10-dic: una sola llamada a `/rerank` con 20 ofertas de ~2.000 caracteres (lo que manda el pipeline) **no terminó en más de 10 minutos** en el Ryzen 5 3450U (CPU al ~380 %). La demo corre con `RERANK_ENABLED=false` y el embedding server sin reordenador (`-e RERANKER_MODEL=""`). Queda **híbrida (densa + BM25 con RRF) + filtros estructurados + Groq**, como la configuración desplegada de la tabla de configuraciones del Cap. 4. Sin el reordenador tampoco actúa la compuerta de ausencia de resultados.

Qué decir si preguntan: «En este portátil sin GPU el reordenador no es viable, así que lo desactivo. En la evaluación es el componente que más aporta: +0,104 de nDCG@10 en el diseño factorial, y en la RTX 3060 la construcción del contexto completo tardaba ~810 ms».

Tiempos medidos sin reordenador (10-dic): embeddings ~0,1 s, recuperación ~0,2 s (la primera consulta construye el índice BM25, ~1 s), respuesta completa entre 4 y 9 s, casi todo en Groq.

## Arranque (en orden)

```bash
cd ~/codigo/RAG-JobPosting
docker compose up -d postgres qdrant
docker start jobai-embeddings-demo
# esperar a que responda (carga los modelos, ~1 min):
until curl -sf localhost:8000/health; do sleep 3; done; echo

# terminal 1
cd backend && node dist/src/main
# terminal 2
cd frontend && pnpm start
```

Abrir http://localhost:3000. Comprobar en el log del backend: `Embedding provider: local`. Hacer una consulta de calentamiento antes de presentar, porque la primera construye el índice BM25.

`next start` muestra un aviso sobre `output: standalone`, pero sirve bien. Es la misma compilación que usa el Dockerfile.

Usuario de demo (solo existe en la base local): `jurado@demo.local` / `Sustentacion2026`.

Si hubiera que recrear el contenedor de embeddings:
`docker run -d --name jobai-embeddings-demo -p 8000:8000 -e RERANKER_MODEL="" -v rag-jobposting_huggingface_cache:/root/.cache/huggingface jobai-embeddings`
La imagen `jobai-embeddings` se compiló con `docker build -t jobai-embeddings ./embedding-server`.

Apagar: Ctrl+C en las dos terminales y `docker stop jobai-embeddings-demo job-posting-db job-posting-qdrant`.

## Consultas para mostrar (del conjunto de prueba, Tabla A.2)

1. `make sure the company follows anti money laundering rules` (en-sv-15, vocabulario; el ejemplo de §6.3.3).
2. `remote python backend roles paying over 150k` (en-co-01, restricción: filtros de remoto y salario).
3. `puestos de científico de datos totalmente remotos con salario mayor a 120 mil` (es-co-03, español con restricción).
4. `how many remote jobs are there` (en-ag-02, agregación por la ruta SQL con plantilla). Responde 725, igual que SQL directo; «¿cuántas ofertas hay en la base de datos?» responde 1.068.

**Corrección hecha el 10-dic:** la agregación fallaba con un error 500 porque `COUNT(*)` llega como `bigint` y `JSON.stringify` no lo serializa al armar el prompt del resumen (`aggregation.service.ts`). La evaluación no lo detectó porque `eval:aggregation` compara las filas SQL ya normalizadas, no el resumen. Se agregó un *replacer* y una prueba unitaria.

**Segunda corrección hecha el 10-dic:** después de la primera pregunta, el chat respondía «Something went wrong». El panel manda como historial las respuestas anteriores completas, y el backend rechaza (400) los mensajes de historial de más de 2.000 caracteres, un largo que las respuestas de qwen3.8-27b superan a menudo. Ahora `AiPanel.tsx` recorta cada mensaje del historial a 2.000 caracteres. Si vuelve a aparecer el error, recargar la página (Ctrl+Shift+R) y reiniciar el chat con el botón ↻.

**Tercera corrección hecha el 10-dic:** después de cada respuesta, el panel agregaba las ofertas mostradas como «contexto». Desde ahí, cada pregunta buscaba solo entre esas ofertas, saltándose el clasificador y el corpus, y un cambio de tema («react js» después de «backend») respondía «No relevant job postings found». Ya no se agregan solas. Así el panel hace lo que dice la tesis (Cap. 1): el historial llega a la generación y la recuperación usa solo la consulta actual. El botón de contexto sirve para elegir ofertas a mano.

**Cómo usar el chat en la demo:**
- El chat se guarda en el navegador (`localStorage`): recargar **no** lo borra, el botón ↻ sí. Pulsar ↻ antes de empezar.
- Hacer preguntas autocontenidas. «Which of those pays the most?» no mira las ofertas anteriores: responde sobre todo el corpus (530.000 de máximo). Si el jurado pregunta, es el límite declarado en el Cap. 1: el diálogo de varios turnos no se evaluó.
- Probado el 10-dic con 4 turnos seguidos (backend → react → «which of those…» → conteo de remotas): todos responden, entre 0,7 y 3,2 s.

## Si algo falla

- **Sin internet:** Groq no responde. Llevar hotspot del celular. Hay un video de respaldo de la demo.
- **«rate limited»:** el backend limita a 10 consultas por minuto por IP y Groq tiene su propio límite; esperar un minuto.
- **El backend no arranca:** revisar que `docker ps` muestre los tres contenedores y que `curl localhost:8000/health` responda.
- Las ofertas del corpus son de octubre de 2026 y sus enlaces pueden estar vencidos (es el corpus congelado de la evaluación).
