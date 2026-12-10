# Libreto de la sustentación

**Evaluación por componentes de un pipeline RAG para la búsqueda de empleo remoto: el caso JobAI**

Presentación: https://claude.ai/artifact/AQ9fritFiQaH5eXaoMCCKr (42 diapositivas principales + 12 de respaldo)

## Cómo usar este libreto

- No es para leerlo palabra por palabra. Cada diapositiva tiene la **idea central**, los **puntos a tocar** en orden, las **cifras** que conviene decir y la **referencia de la tesis** que puedes nombrar en voz alta ("como muestra la Figura 5.2…").
- Los diagramas de las diapositivas 4, 7, 8, 9, 10, 12, 17 y 21 son las figuras de la tesis (2.1, 2.2, 2.3, 5.1, 5.2, 5.3, 5.4 y 5.5) redibujadas: puedes decir "esta es la Figura X".
- Las fallas se dicen en lenguaje llano ("las restricciones no llegaban a la búsqueda"), sin los códigos A1, B1… de la Tabla 6.28.
- Las diapositivas marcadas con **⏩ Se puede acortar** son las primeras que puedes pasar en una frase si vas tarde.
- Las notas del orador de cada diapositiva (en la presentación) tienen una versión en prosa de lo mismo.

## Mapa de tiempos

| Etapa | Diapositivas | Duración | Debes ir en… |
|---|---|---|---|
| 1 · El proyecto | 1–6 | 3:35 | 3:35 |
| 2 · Qué es RAG y cómo funciona | 7–14 | 7:20 | 10:55 |
| 3 · Literatura (Objetivo 1) | 15–16 | 1:45 | 12:40 |
| 4 · JobAI inicial y sus fallas | 17–18 | 2:15 | 14:55 |
| 5 · Correcciones y nuevo sistema | 19–22 | 3:10 | 18:05 |
| 6 · Evaluación frente a BM25 | 23–36 | 10:25 | 28:30 |
| 7 · Conclusiones | 37–42 | 3:20 | 31:50 |

**Pendiente:** con el recorrido completo de RAG y la explicación de las métricas y de RAGAS, la suma da unos 32 minutos a ritmo pausado. En la próxima ronda se recorta la etapa 6 (evaluación) para volver a 25. Hablando rápido, hoy quedaría cerca de 25.

Punto de control: si en la diapositiva 23 (BM25 frente al RAG) vas por encima de 18:00, acorta las marcadas con ⏩.

---

## Etapa 1 · El proyecto (0:00–3:35)

Objetivo de la etapa: de dónde viene el proyecto, cómo está construido y por qué se convirtió en una tesis.

### 1 · Portada (`cover`) · ~0:20

**Idea central:** saludo y título.

- Saludar y decir el título en una frase: "evaluación por componentes del pipeline RAG de JobAI".
- Nombrar al asesor.
- Anunciar que la presentación tiene siete etapas (se ven en la siguiente).

### 2 · La historia en siete etapas (`ruta`) · ~0:30

**Idea central:** el orden de la historia.

1. El proyecto: de dónde viene, su arquitectura y los objetivos.
2. Qué es RAG y cómo funciona, paso a paso; RAG ingenuo y avanzado.
3. Qué dice la literatura: limitaciones de la búsqueda por palabras y componentes que las atacan.
4. Cómo era JobAI al empezar y qué no funcionaba.
5. Qué se corrigió o agregó, por qué, y el sistema nuevo.
6. La evaluación frente a BM25: mejora, diferencia y costo.
7. Conclusiones, objetivo por objetivo.

- Decir que **cada diapositiva cita la sección, tabla o figura de la tesis** de donde sale.

### 3 · De proyecto de portafolio a trabajo de grado (`origen`) · ~0:50

**Idea central:** JobPosting era mi proyecto de portafolio, su mayor aporte era el sistema RAG, y nunca se había evaluado en serio; de ahí salió la tesis.

1. **Qué es JobPosting:** una página de búsqueda de empleo que construí entre marzo y septiembre de 2026 para mi portafolio profesional. En la tesis se llama **JobAI**; el repositorio, **RAG-JobPosting**.
2. **Qué hace:** agrega ofertas de empleo remoto de tres fuentes públicas (Remotive, Jobicy y Findwork) cada seis horas.
3. **Su mayor aporte:** un copiloto RAG; uno describe lo que busca en lenguaje natural y responde con ofertas reales.
4. **Lo que faltaba:** saber si funcionaba. Solo había evaluaciones de abril con 15 consultas y un juez sin validar, sobre otro corpus; la misma configuración daba 90,7 % o 98,7 % según el juez (dilo de palabra, ya no está en la diapositiva).
5. **La idea:** usar el proyecto como base de la tesis, con el objetivo de evaluar cuánto ayuda un sistema RAG a buscar empleo.
6. **Por qué sirve de caso:** cada componente se puede prender y apagar por separado.

**Referencias:** Sec. 2.1, Sec. 5.3 y Tabla A.1 (evaluaciones previas), Anexo D (repositorio).

**Transición:** "Antes de explicar RAG, veamos cómo está construida."

### 4 · JobPosting por dentro: tres capas (`arquitectura`) · ~0:50

**Idea central:** esta es la Figura 5.1; el pipeline RAG vive en el servidor.

1. **Capa 1, cliente web (Next.js):** autenticación, catálogo y panel conversacional. Las respuestas llegan por partes (REST / NDJSON), para que el usuario vea el texto mientras se genera.
2. **Capa 2, servidor (NestJS):** el centro; orquesta la ingesta, la recuperación y la generación.
3. **Capa 3, datos:** PostgreSQL con pgvector guarda el texto y los vectores.
4. **Servicios que consume el servidor:**
   - modelos de lenguaje en **Groq** (proveedor externo);
   - un **servidor local con GPU** para los embeddings y el reordenamiento;
   - las tres fuentes de ofertas.
5. **Qdrant, en amarillo y punteado:** se agregó en la Iteración 1 para comparar motores. En la versión inicial tampoco estaba el reordenador y los embeddings corrían en CPU.

**Referencias:** Sec. 5.1, Fig. 5.1, Anexo C.1 (módulos del servidor).

**Transición:** "De ahí salió esta pregunta."

### 5 · Pregunta y objetivo general (`pregunta`) · ~0:35

**Idea central:** la pregunta tiene tres partes y el objetivo general las convierte en tarea.

1. Leer la pregunta marcando las tres partes: **en qué medida** mejora frente a la búsqueda por palabras clave, **qué componentes** lo explican y **con qué costo** en latencia.
2. El objetivo general dice lo mismo: evaluar la mejora frente a la búsqueda por palabras clave e identificar el aporte y el costo de cada componente, con JobAI como caso.
3. Prometer que al final se responde cada parte de forma literal.

**Referencias:** Sec. 2.2 (pregunta), Sec. 2.3.1 (objetivo general).

### 6 · Objetivos específicos (`objetivos`) · ~0:30

**Idea central:** cuatro objetivos, uno por capítulo.

1. **O1**, literatura: límites de la búsqueda léxica y componentes RAG (Cap. 3).
2. **O2**, protocolo repetible con un juez LLM validado (Cap. 4).
3. **O3**, mejorar JobAI en dos iteraciones: (a) corregir y (b) agregar componentes (Cap. 5).
4. **O4**, cuantificar el aporte y el costo: PE1 calidad, PE2 fidelidad, PE3 latencia, PE4 motor vectorial (Cap. 6).

- Decir: "al final vuelvo a cada uno y muestro cómo se cumplió".

**Referencias:** Sec. 2.3.2; las PE están en la Sec. 4.2.

**Transición:** "Para entender el proyecto, primero hay que entender qué es RAG."

---

## Etapa 2 · Qué es RAG y cómo funciona (3:35–10:55)

Objetivo de la etapa: que alguien que no conoce RAG entienda por qué existe, cómo funciona paso a paso (con lo que hace JobAI en cada paso) y qué agrega un RAG avanzado.

### 7 · RAG: el modelo busca antes de responder (`rag-que-es`) · ~1:00

**Idea central:** RAG permite que un LLM ayude a buscar información actual sin reentrenarlo. Diagrama: **Figura 2.2**, fila superior.

1. **El contexto:** con el auge de la IA se quiso que los LLM ayudaran a buscar información.
2. **El límite del LLM solo** (tres recuadros naranjas):
   - **conocimiento fijo:** queda en sus parámetros al terminar el entrenamiento;
   - **no conoce el catálogo:** ni las ofertas publicadas hoy ni datos privados;
   - **alucina:** si le falta información, inventa algo plausible.
3. **La solución, RAG** (Lewis et al., 2020): antepone una búsqueda a la generación. Recorrer el diagrama:
   - Consulta → **R**, recuperación desde la base de conocimiento;
   - → **A**, k fragmentos que forman el contexto;
   - → **G**, el LLM redacta con instrucción + contexto → respuesta.
4. **La clave:** el conocimiento vive en la base, no en el modelo; **se actualiza sin reentrenar**.

**Referencias:** Sec. 2.6.2, Fig. 2.2, Sec. 3.3.

**Transición:** "Ahora paso por paso, con lo que hace JobAI en cada uno. Todo empieza por la fuente de los documentos."

### 8 · Paso 1: de la oferta a los fragmentos (`indexacion`) · ~1:00

**Idea central:** la indexación empieza por las fuentes y la ingesta, y termina partiendo cada oferta en fragmentos. Diagrama: **Figura 5.3**, fila superior.

1. **Fuentes:** Remotive, Jobicy y Findwork, consultadas **cada seis horas**.
2. **Ingesta:**
   - deduplicación con una huella **SHA-256** de título, empresa, descripción y ubicación;
   - un LLM extrae los campos estructurados: resumen, salario, requisitos, beneficios, habilidades, contrato y modalidad;
   - los salarios se normalizan a dólares anuales.
3. **Fragmentación**, y **por qué fragmentar:** una oferta mezcla cosas distintas (quién contrata, qué exige, qué se hace, cuánto paga). Si cada fragmento trata un solo aspecto, su vector lo representa bien y la búsqueda encuentra justo la parte que responde a la pregunta.
4. **Los cuatro fragmentos tipados de JobAI:**
   - identidad (título, empresa, ubicación, modalidad, resumen);
   - requisitos;
   - responsabilidades y habilidades;
   - beneficios y salario.
5. Si el análisis falla: ventana deslizante de **800 caracteres**.
6. (Opcional) La fragmentación venía del diseño anterior; en las pruebas de abril superó a la ventana deslizante (Tabla A.1), y la tesis no la reevaluó.

**Referencias:** Sec. 5.2 (ingesta), Fig. 5.3, Tabla 5.1, Anexo C.2, Tabla A.1.

### 9 · Paso 2: de los fragmentos a los vectores (`embeddings`) · ~1:00

**Idea central:** un embedding pone cerca los textos de significado parecido; con los vectores guardados, el corpus queda indexado. Diagrama: **Figura 2.1 (b)** y Figura 5.3, fila inferior.

1. **Qué es un embedding:** un vector, una lista de números, que un modelo asigna a cada texto de forma que los de significado parecido quedan cerca.
2. **Señalar el espacio de la izquierda:** «trabajo con datos» y «Analytics Engineer» no comparten palabras, pero quedan juntos; «Enfermero/a» queda lejos.
3. **Cómo se mide la cercanía:** con la **similitud coseno**, el coseno del ángulo entre los vectores.
4. **En JobAI:** multilingual-e5-base, **768 números por fragmento**. Es un **bi-encoder**: codifica cada texto por separado, así que el corpus se codifica una sola vez, antes de las consultas.
5. **Base vectorial:** PostgreSQL + pgvector, o Qdrant. Cada vector se guarda con su texto, su tipo y los atributos de la oferta (salario, modalidad), que luego sirven para filtrar.
6. **Cerrar la indexación:** fuentes → ingesta → fragmentos → embeddings → base vectorial.

**Referencias:** Sec. 2.6.1, Fig. 2.1, Fig. 5.3, Tabla 5.1, Anexo C.2.

### 10 · Paso 3: de la pregunta a la respuesta (`consulta`) · ~1:00

**Idea central:** la consulta se convierte en vector, se buscan sus vecinos más cercanos, se arma el contexto y el LLM responde. Diagramas: **Figuras 2.2 y 2.3**.

1. **Consulta en lenguaje natural**, por ejemplo "busco trabajo con datos, remoto".
2. **Vector de la consulta:** con el **mismo modelo** que los fragmentos; si no, los vectores no serían comparables.
3. **Recuperación (R):** los **vecinos más cercanos**, los fragmentos con mayor similitud coseno.
   - Recuadro naranja, **índice HNSW**: comparar con todos es exacto pero lento; HNSW es un grafo por capas que solo recorre la zona cercana a la consulta (Fig. 2.3).
4. **Fragmentos → ofertas:** se agrupan por oferta.
5. **Contexto (A):** la instrucción + un bloque por cada una de las **5 ofertas**.
   - La instrucción pide responder **únicamente** con esas ofertas, decir cuándo no tienen el dato y no inventar.
6. **Generación (G):** el LLM redacta la respuesta, que cita las ofertas como fuente.

**Referencias:** Sec. 2.6.2–2.6.3, Figs. 2.2 y 2.3, Sec. 5.2, Anexo C.4.

### 11 · Por qué RAG para buscar empleo (`rag-ventaja`) · ~0:40

**Idea central:** RAG combina lo bueno de la búsqueda (catálogo actual) y del LLM (entiende la descripción), sin datos de interacción.

1. Recorrer la tabla por columnas:
   - **La búsqueda por palabras** conoce el catálogo, pero no relaciona textos sin palabras en común.
   - **El LLM solo** entiende, pero no conoce las ofertas de hoy y puede inventarlas.
   - **RAG** entiende con embeddings, responde con ofertas reales y se actualiza con la ingesta.
2. Fila "datos de interacción": RAG usa modelos preentrenados, así que **un agregador pequeño puede usarlo**.
3. **Última fila, la clave de la tesis:** el riesgo de RAG es que responde con fluidez aunque la recuperación falle.

**Referencias:** Sec. 2.1, Sec. 2.6.1–2.6.2, Gao et al. (2023).

### 12 · RAG ingenuo y RAG avanzado (`rag`) · ~0:50

**Idea central:** una búsqueda densa sola se queda corta en tres cosas, y el RAG avanzado agrega una etapa para cada una. Diagrama: **Figura 2.2**, parte inferior.

1. **RAG ingenuo** (Gao et al., 2023): una sola búsqueda densa → LLM. Así era JobAI antes de la tesis.
2. **¿Qué le falta a la densa sola?** (recuadros naranjas, cada uno apunta a su etapa):
   - **condiciones exactas:** "más de 100.000 USD" no es cercanía de significado → **filtros**;
   - **términos raros:** nombres de tecnologías que la coincidencia exacta sí encuentra → **búsqueda híbrida** (densa + BM25);
   - **orden aproximado:** compara vectores hechos por separado → **reordenamiento** con un cross-encoder.
3. **La pregunta que motiva la tesis:** cuánto aporta y cuánto cuesta cada etapa en la búsqueda de empleo; y como un RAG responde con fluidez aunque falle, usarlo no basta para saber si funciona.

**Referencias:** Sec. 2.6.2, Fig. 2.2, Sec. 3.3, Gao et al. (2023).

### 13 · Filtros y búsqueda híbrida con fusión RRF (`avanzado-1`) · ~1:00

**Idea central:** los filtros se aplican durante la búsqueda; la híbrida une una lista densa y una léxica con RRF.

1. **Filtros:**
   - **después de buscar:** de las 5 más cercanas se quitan las que no cumplen, y la lista queda incompleta;
   - **durante la búsqueda:** se buscan las 5 más cercanas entre las que cumplen, y la lista queda completa (lo que hace JobAI desde la Iteración 2);
   - los atributos (salario, modalidad remota, tipo de contrato) se extraen de la consulta y se guardaron en la indexación.
2. **Búsqueda híbrida:** densa + BM25. La léxica aporta términos exactos y raros; la densa, equivalencias sin palabras comunes.
3. **Fusión RRF:** cada oferta suma **1 / (k + posición)** por lista, con **k = 60**. Recorrer el ejemplo de la tabla:
   - A: 1.ª en densa y 3.ª en BM25 → **0,0323**, queda primera aunque no encabece BM25;
   - C: solo 1.ª en BM25 → 0,0164;
   - B: solo 2.ª en densa → 0,0161.
4. RRF combina **posiciones, no puntajes**: no hay que normalizar las escalas de BM25 y del coseno, ni tener datos de entrenamiento (Cormack 2009).

**Referencias:** Sec. 2.6.2, Sec. 3.4.1–3.4.2, Tabla 5.3.

### 14 · Reordenamiento: leer juntas la consulta y la oferta (`avanzado-2`) · ~0:50

**Idea central:** el bi-encoder es rápido pero aproximado; el cross-encoder es preciso pero caro; por eso hay dos etapas.

1. **Bi-encoder (izquierda):** consulta y oferta pasan cada una por el codificador → vector q y vector d → el puntaje es su similitud coseno. Rápido: el corpus se codifica una vez.
2. **Cross-encoder (derecha):** recibe consulta + oferta en **una sola entrada** y da directamente la probabilidad de relevancia. Relaciona cada palabra de la consulta con cada palabra de la oferta: preciso, pero se ejecuta **una vez por par**.
3. **De ahí las dos etapas:** la primera trae unas decenas de candidatas y el reordenador deja las mejores. En JobAI: **Qwen3-Reranker-0.6B**, de **20 a 5** (elegido con el conjunto de desarrollo, Tabla 5.5).

**Referencias:** Sec. 2.6.1, Sec. 3.4.4, Tabla 5.5, Nogueira y Cho (2019).

**Transición:** "Con esto termina la explicación de RAG. Ahora, qué dice la literatura."

---

## Etapa 3 · Lo que dice la literatura, Objetivo 1 (10:55–12:40)

Objetivo de la etapa: cumplir el Objetivo 1, caracterizar las limitaciones de la búsqueda léxica en portales de empleo y los componentes RAG que se proponen para superarlas.

### 15 · La búsqueda por palabras comete dos errores (`problema`) · ~0:45

**Idea central:** las dos limitaciones de la búsqueda léxica y los dos matices que fijan la comparación.

1. Leer el Objetivo 1 en una frase.
2. **Error 1, no aparece lo relevante:** "trabajo con datos" y "Analytics Engineer" no comparten palabras. Es el **desajuste de vocabulario**: sinónimos y títulos de cargo equivalentes (Ha-Thuc 2017, Bocharova 2023).
3. **Error 2, aparece lo que no cumple:** una palabra clave aislada basta, aunque no cumpla salario, modalidad o contrato. Quien busca no distingue un error del otro.
4. **Matiz 1, BM25 no es débil:** en BEIR superó a varios modelos densos fuera de su dominio (Thakur 2021). Por eso la tesis se compara con BM25 y no solo con la búsqueda de la plataforma.
5. **Matiz 2:** LinkedIn aprende de sus propios datos de interacción; un agregador pequeño no los tiene.

**Referencias:** Sec. 2.3.2 (Objetivo 1), Sec. 2.6.1, Fig. 2.1 (a), Secs. 3.1–3.2.

### 16 · Los componentes que se proponen para superarlas (`estado-arte`) · ~1:00

**Idea central:** para cada problema hay un componente con respaldo, pero medido sobre todo en colecciones generales.

Recorrer la tabla fila por fila: componente → qué atiende → qué muestra la literatura → qué deja sin medir.

| Componente | Atiende | Muestra | Deja sin medir |
|---|---|---|---|
| Recuperación densa | Desajuste de vocabulario | +9 a 19 pp frente a BM25 (Karpukhin 2020) | Fuera de dominio no siempre gana (Thakur 2021) |
| Filtros | Ofertas que no cumplen | Índices que filtran durante la búsqueda (Gollapudi 2023; ACORN, Patel 2024) | Nadie mide sin juez si se cumple (Hossain 2026; JobMatchAI, Vyas 2026) |
| Búsqueda híbrida | Términos exactos y raros | RRF sin calibrar puntajes (Cormack 2009) | Sensible a k (Bruch 2023); entre idiomas perjudicó (Thuma 2026) |
| Reordenamiento | Orden de la primera etapa | +27 % en MRR@10 (Nogueira 2019) | Cae hasta 50 % con candidatas difíciles (Lin 2026) |
| Multilingüe | Español → inglés | mE5 y BGE-M3, un centenar de idiomas | MIRACL no mide entre idiomas |

- Mencionar que la expansión de la consulta también se propone, pero JobAI no la usa (trabajo futuro, Sec. 3.4.3).
- **Conclusión del Objetivo 1** (frase grande): cada componente tiene respaldo, pero en la búsqueda de empleo hay que medirlo, y frente a BM25.

**Referencias:** Sec. 2.3.2, Secs. 3.3–3.4, Tabla 3.1, Sec. 7.1.

**Transición:** "Ahora veamos cómo estaba JobAI cuando empecé."

---

## Etapa 4 · JobAI inicial y sus fallas (12:40–14:55)

Objetivo de la etapa: cómo respondía JobAI antes de la tesis, qué no funcionaba y **por qué**.

### 17 · JobAI inicial: el recorrido de una consulta (`jobai-inicial`) · ~1:00

**Idea central:** el pipeline inicial era un RAG ingenuo con dos rutas. Diagrama: la forma de la **Figura 5.2** con el contenido del lado "antes" de las **Figuras 5.4 y 5.5**. No es el mismo diagrama de la 7.

1. Consulta → **clasificación** (regex + LLM), que elige entre dos rutas.
2. **Ruta semántica:**
   - restricciones **ignoradas**, o buscadas como texto en el título;
   - búsqueda densa con **e5-base-v2** (solo inglés, en CPU) sobre pgvector con índice IVFFlat;
   - **15 fragmentos** con similitud ≥ 0,5 → **siempre 5 ofertas**.
3. **Ruta de agregación:** preguntas estadísticas ("¿cuántas hay?") → plantilla SQL → resumen.
4. Las dos terminan en la **generación** (Groq), que respondía **en el idioma del contexto**.
5. Almacenamiento: los módulos accedían directo a PostgreSQL con pgvector. Tipo: **RAG ingenuo**.

**Referencias:** Sec. 5.2–5.4, Fig. 5.2, Figs. 5.4 y 5.5 (lado "antes"), Tabla 5.4 (columna "Antes").

**Transición:** "Al revisarlo para evaluarlo, varias piezas no hacían lo que decían."

### 18 · Lo que no funcionaba, y por qué (`jobai-antes`) · ~1:15

**Idea central:** siete fallas con su causa y su efecto medido; casi todas silenciosas.

Contexto: al preparar la evaluación revisé el sistema frente a su documentación. Recorrer la tabla fila por fila, siempre "qué pasaba → por qué → cuánto afectaba":

1. **El currículo reemplazaba la consulta:** la búsqueda se armaba solo con el perfil → mismas ofertas para cualquier pregunta → Iteración 1.
2. **Las restricciones no llegaban a la búsqueda:** se ignoraban o se buscaban como texto en el título → **solo el 41 %** de las 5 primeras cumplía → Iteración 2 (filtros).
3. **La búsqueda no usaba el índice:** ordenaba por 1 − distancia, un orden que PostgreSQL no sirve desde el índice, y el índice se creó con la tabla vacía → **25,7 ms en vez de 2,8 ms** (Tabla 5.2) → Iteración 1 (HNSW).
4. **El umbral de 0,5 no filtraba nada:** con e5-base-v2 la similitud mínima era **0,66** → siempre 5 ofertas, aun sin relación → Iteración 2 (compuerta).
5. **«Remoto» se buscaba en la ubicación:** las plantillas leían el texto, no el atributo de modalidad → **44 de 682** ofertas remotas → Iteración 1.
6. **La agregación fallaba sin plantilla:** las pruebas simulaban la base de datos y no lo veían → error de ejecución → Iteración 1.
7. **Respondía en inglés a preguntas en español:** sin instrucción, el modelo usaba el idioma del contexto → **21 de 25** → Iteración 2.

- **Cierre:** salvo la agregación, ninguna daba un error visible; el modelo respondía con fluidez. **10 de las 12 fallas** del sistema fueron silenciosas.
- Si preguntan: la lista completa está en la diapositiva 48 de respaldo (Tabla 6.28).

**Referencias:** Secs. 6.7.1–6.7.3, Tabla 6.28, Tabla 5.2, Tabla 5.4.

**Transición:** "¿Cómo se corrigió? En dos iteraciones."

---

## Etapa 5 · Correcciones y el nuevo sistema (14:55–18:05)

Objetivo de la etapa: qué se corrigió o agregó, **por qué era necesario** y en qué quedó el sistema.

### 19 · Dos iteraciones: corregir y después mejorar (`iteraciones`) · ~0:50

**Idea central:** el Objetivo 3 se cumplió en dos pasos: primero que el sistema hiciera lo que decía, después agregar lo que se iba a medir.

1. **Iteración 1, corregir (O3a):**
   - Revisión → **cinco fallas**: currículo, «remoto», índice sin usar (dos causas) y agregación sin plantilla.
   - Corrección del almacenamiento: consulta que usa el índice, HNSW, y pgvector y Qdrant detrás de una interfaz común.
   - Primera corrida de prueba.
2. **Iteración 2, mejorar (O3b):**
   - **Cuatro brechas:** restricciones que no llegaban a la búsqueda, RAG ingenuo, respuestas en inglés y un modelo solo en inglés.
   - Componentes: filtros, híbrida, reordenador, compuerta, modelo multilingüe y regla de idioma.
   - Ajuste: **solo tres valores** se eligieron con datos (reordenador, 20 candidatas y umbral 0,134), con un **conjunto de desarrollo aparte**.
   - Corrida final.
3. Por qué el conjunto aparte: así no se adapta el sistema a las consultas de prueba.

**Referencias:** Secs. 5.3–5.4, Figs. 5.4 y 5.5, Tablas 5.4 y 5.5, Sec. 6.7.

### 20 · Qué se cambió o agregó, y por qué debía mejorar (`cambios`) · ~0:50

**Idea central:** cada cambio atiende un problema concreto y tiene respaldo en la literatura (el mismo de la diapositiva 16).

Recorrer la tabla fila por fila, en el formato "problema → componente → por qué es necesario":

| Componente | Problema | Por qué |
|---|---|---|
| Filtros en la búsqueda | Restricciones que no llegaban | Se aplican dentro de la búsqueda, no después, y así no quedan listas incompletas (Sec. 3.4.1) |
| BM25 + RRF | RAG ingenuo | Aporta la coincidencia exacta de términos raros (Sec. 3.4.2) |
| Reordenador Qwen3 | Orden por el mejor fragmento | Un cross-encoder lee juntas la consulta y la oferta (Sec. 3.4.4) |
| Compuerta 0,134 | Umbral que no filtraba | Permite responder "no hay ofertas" (Tabla 5.8) |
| multilingual-e5-base | Modelo solo en inglés | Acerca la consulta en español a la oferta en inglés (Sec. 3.4.5) |
| Regla de idioma | Respuestas en inglés | Responde en el idioma de la pregunta |
| pgvector HNSW y Qdrant | Búsqueda sin usar el índice | Usa el índice y permite comparar dos motores (Sec. 3.5) |

- **Frase clave:** el respaldo está medido en colecciones generales, así que **no se supuso que mejoraría: se agregó para medir su aporte** (etapa 6).

**Referencias:** Secs. 5.3–5.4, Tabla 5.4, Secs. 3.4–3.5, Tabla 5.8.

### 21 · JobAI después: el pipeline de consulta evaluado (`jobai`) · ~0:50

**Idea central:** esta es la **Figura 5.2** en horizontal, coloreada con la Tabla 5.6: gris preexistente, azul modificado y amarillo nuevo.

1. **Clasificación** (azul): ahora extrae las restricciones, en inglés y en español, y elige la ruta.
2. **Ruta de recuperación** (amarillo): aplica las restricciones como filtro.
   - **Densa** (azul): 50 fragmentos → ofertas, con multilingual-e5 en GPU, sobre pgvector HNSW o Qdrant.
   - **BM25** (amarillo): 50 ofertas, con el mismo filtro.
   - **Fusión RRF** (amarillo): 20 candidatas → **reordenador** (amarillo): 5 ofertas y la compuerta.
   - **Contexto** (gris): un bloque por oferta, con sus campos estructurados si la pregunta los pide.
3. **Ruta de agregación** (azul): plantilla SQL → resumen.
4. **Generación** (azul): en el idioma de la pregunta → respuesta con fuentes.
5. **Ajustado con datos:** solo el reordenador, las 20 candidatas y la compuerta. **k = 60 no se ajustó**; se retoma con la híbrida.

**Referencias:** Fig. 5.2, Sec. 5.2, Tabla 5.1, Tabla 5.6.

### 22 · Antes y después, por componente (`antes-despues`) · ~0:40 · ⏩ Se puede acortar

**Idea central:** la respuesta exacta a "qué existía, qué se modificó y qué es nuevo".

1. **Preexistente:** la web y la fragmentación.
2. **Modificado:** la ingesta, la clasificación, los embeddings y la generación.
3. **Modificado + nuevo:** el almacén vectorial (+ Qdrant) y la primera etapa (+ BM25 y RRF).
4. **Nuevo:** los filtros, el reordenamiento con la compuerta, la evaluación (protocolo, arnés y juez validado) y el corpus congelado con el benchmark.
5. **En código:** unas **2.100 líneas nuevas** en 39 archivos, un arnés de 8 comandos y las pruebas, que pasan de 24 a 43 archivos (**304 pruebas**).

**Referencias:** Tabla 5.6, Sec. 5.5; si preguntan por ingeniería, diapositiva 47 de respaldo (Tabla 5.8).

**Transición:** "Con el sistema nuevo listo, ¿contra qué se compara?"

---

## Etapa 6 · La evaluación: el RAG frente a BM25 (18:05–28:30)

Objetivo de la etapa: cómo se midió, qué mejora frente a BM25 y frente a la versión inicial, en qué se diferencian y cuánto cuesta.

### 23 · BM25 frente al RAG de JobAI (`bm25-vs-rag`) · ~0:45

**Idea central:** la comparación es contra la búsqueda convencional fuerte, BM25, y no contra la débil.

1. **Cómo funciona BM25:**
   - Separa la consulta en palabras.
   - Puntúa cada oferta por la frecuencia de esas palabras, su rareza en el corpus y la longitud de la oferta.
   - Devuelve una lista de las ofertas que comparten palabras.
2. **Cómo funciona el RAG de JobAI:**
   - Extrae las restricciones.
   - Busca por significado y por palabras, con filtros.
   - Reordena 20 candidatas.
   - El LLM redacta la respuesta con las 5 finales.
3. **Lo que BM25 no hace:** relacionar textos sin palabras comunes, cruzar del español al inglés y entender "salario mayor a 100.000".
4. **Por qué BM25 y no ILIKE:**
   - BM25 es una línea base robusta (Thakur 2021).
   - ILIKE, la búsqueda de la plataforma, no devuelve nada en **78 de 85 consultas**; compararse con ella inflaría la ventaja.
   - También se usó **BM25 con los mismos filtros**.

**Referencias:** Sec. 2.6.1, Fig. 2.1, Sec. 4.4, Tabla 4.2, Anexo A.4.

### 24 · Protocolo, Objetivo 2 (`protocolo`) · ~0:40

**Idea central:** un instrumento de medición repetible sobre datos congelados.

1. **1.068 ofertas** reales, congeladas e identificadas por su hash SHA-256, en 4.013 fragmentos.
2. **100 consultas** (85 de búsqueda sobre 60 necesidades y 15 de agregación; 75 en inglés y 25 en español) en **5 categorías**.
3. **2.404 pares** juzgados de 32 sistemas (agrupamiento de profundidad 10).
4. Líneas base: ILIKE, BM25 y BM25 con filtros. La **escalera** agrega un componente a la vez.
5. Estadística: la unidad es **la necesidad**; permutaciones pareadas, IC bootstrap y Holm; configuración elegida solo con el conjunto de desarrollo.

**Referencias:** Cap. 4, Tablas 4.1 y 4.2, Anexo A.

### 25 · Cómo se mide la recuperación (`metricas`) · ~1:15

**Idea central:** dos métricas para las ofertas que devuelve el sistema; cada una responde una pregunta sencilla.

1. **nDCG@10, Normalized Discounted Cumulative Gain** (ganancia acumulada descontada y normalizada). Pregunta: *¿están arriba las ofertas que más sirven?*
   - **Ganancia:** el juez califica cada una de las 10 primeras ofertas de 0 a 3 (0 no relevante, 1 relacionada, 2 altamente relevante, 3 perfectamente relevante). Si la oferta contradice una condición de la consulta, recibe como máximo 1.
   - **Descontada:** cada oferta suma su nota dividida por log₂(posición + 1). La misma oferta con nota 3 aporta 3 en la posición 1 y solo 1,5 en la posición 3.
   - **Normalizada:** el total se divide entre el del mejor orden posible, así que 1 es el orden ideal y 0 que no hay ninguna relevante.
   - Es la métrica principal. Si preguntan, también se reportan P@5, P@10, MRR y recall@10.
2. **C@5, cumplimiento de restricciones en las 5 primeras.** Pregunta: *¿las ofertas cumplen lo que se pidió?* No es un recall.
   - Solo en las **21 consultas** que fijan un salario, una modalidad o un tipo de contrato.
   - Un programa revisa los atributos de las 5 primeras ofertas: C@5 = ofertas que cumplen ÷ 5. **No usa juez.**
   - Ejemplo: «remoto y más de 4.000 USD»; si cumplen 2 de 5, C@5 = 0,4.
3. **κ, kappa de Cohen:** ¿el juez coincide con una persona? Mide el acuerdo descontando el azar; por encima de 0,60 es sustancial (Landis y Koch, 1977).
4. **Transición:** "La respuesta generada se mide aparte, con RAGAS."

**Referencias:** Sec. 2.6.4, Sec. 4.5–4.6, Tabla 4.3, Anexo A.7 (fórmulas).

### 26 · RAGAS: cómo se mide la respuesta (`ragas`) · ~1:15

**Idea central:** RAGAS usa un LLM como juez para calificar la respuesta sin necesitar una respuesta de referencia; compara entre sí la pregunta, el contexto y la respuesta.

1. **Qué es:** un conjunto de métricas para sistemas RAG (Es et al., 2024). Se usó la implementación de sus autores, ragas 0.4.3, con el juez final, GPT-6 Sol, a temperatura 0.
2. **Dos métricas miran la respuesta:**
   - **Fidelidad** (*faithfulness*): ¿la respuesta inventa? El juez divide la respuesta en afirmaciones y verifica cada una en las ofertas. Resultado = afirmaciones sostenidas ÷ total.
   - **Relevancia de la respuesta** (*answer relevancy*): ¿responde lo preguntado? El juez escribe varias preguntas que esa respuesta contestaría; se mide su similitud coseno con la pregunta original (embeddings multilingual-e5-base).
3. **Dos métricas miran el contexto:**
   - **Relevancia del contexto** (*context relevance*): ¿las ofertas sirven para responder? El juez da de 0 a 2, dos veces con dos prompts distintos; resultado = (r₁ + r₂) ÷ 4.
   - **Precisión del contexto** (*context precision*, sin referencia): ¿las útiles van primero? Para cada oferta, en orden, el juez decide si sirvió para la respuesta; resultado = precisión media.
4. **Todas van de 0 a 1, y ninguna mira si las ofertas cumplen lo que pidió el usuario.** Esto se retoma en la diapositiva 33.

**Referencias:** Sec. 2.6.2, Sec. 3.8, Tabla 4.3, Anexo A.9.

### 27 · El juez automático, Objetivo 2 (`juez`) · ~0:40

**Idea central:** el juez LLM solo vale si se valida, y se validó.

1. El juez de desarrollo (Llama 3.1 8B) obtuvo **κ 0,51**: sobrestimaba la relevancia, con 70 pares relevantes para él y no para mí.
2. El juez final, GPT-6 Sol, obtuvo **κ 0,79** frente a 298 pares que etiqueté a ciegas **después** de elegirlo (umbral fijado antes: 0,60).
3. El juez alterno, Claude Sonnet 5.5, obtuvo **0,84**. Solo se afirma lo que se mantiene con ambos, que ordenan igual los 32 sistemas (Spearman 0,991).

**Referencias:** Sec. 4.5, Sec. 6.2, Tablas 6.1–6.3; la matriz de confusión está en la diapositiva 54 de respaldo.

### 28 · PE1: ¿cuánto mejora frente a BM25? (`resultado`) · ~0:45

**Idea central:** la configuración completa supera a BM25 aun cuando BM25 usa los mismos filtros.

1. Las barras, de abajo hacia arriba: ILIKE 0,06, **BM25 0,56**, BM25 + filtros 0,60, densa 0,68 y **completa 0,82**.
2. **+0,22 frente a BM25 con filtros** (IC 95 % [+0,17; +0,28], p Holm < 0,001). Los filtros explican poco de la ventaja.
3. Tampoco son los parámetros de BM25: su mejor combinación en una rejilla da 0,60.
4. **Ejemplo** de una consulta que describe la función sin nombrar el cargo ("anti money laundering"): BM25 trae ofertas que comparten palabras sueltas (0,35); la completa pone primero dos ofertas de cumplimiento AML (0,92).

**Referencias:** Sec. 6.3.1, Tablas 6.4, 6.5 y 6.11; rejilla de BM25 en la Tabla 6.6 (diapositiva 52 de respaldo).

### 29 · PE1: ¿qué componente lo explica? (`componentes`) · ~0:45

**Idea central:** no todos los componentes aportan; el reordenamiento es el que más.

1. Escalera: densa 0,677 → **+ filtros +0,044** → **+ híbrida −0,004** → **+ reordenamiento +0,097**.
2. Diseño factorial 2³: ninguna interacción supera 0,006, así que el orden de la escalera no engaña.
3. La híbrida se anula: ayuda en las ruidosas y perjudica en las de restricciones y en español.
4. El aporte del reordenador **no depende del juez**: +0,115 con el segundo juez y +0,091 con las etiquetas humanas.

**Referencias:** Sec. 6.3.2–6.3.3 y 6.3.7, Tablas 6.7–6.9 y 6.16; factorial en la diapositiva 50 de respaldo.

### 30 · PE1: la híbrida, un resultado acotado (`hibrida`) · ~0:40

**Idea central:** la híbrida **evaluada** no aportó; eso no significa que la búsqueda híbrida no sirva.

1. Configuración medida: densa 50 + BM25 50 (un campo, sin traducir) → **RRF k = 60, mismo peso**, sin ajustar → 20 candidatas → reordenador. Solo estos dos últimos se eligieron con desarrollo.
2. **Se puede afirmar:**
   - Con esta fusión no aportó: −0,004, p Holm 1,000.
   - Sus efectos se cancelan: +0,040 en las ruidosas y −0,047 en las de restricciones.
   - Sin ella, la configuración rinde igual: 0,824.
3. **No se puede afirmar:**
   - Que no sirva en otras arquitecturas (Bruch 2023, Chen 2024, Thuma 2026).
   - Que lo léxico sea inútil.
   - Que otro k, otros pesos u otro BM25 den lo mismo.
4. Optimizarla queda como trabajo futuro.

**Referencias:** Sec. 5.4, Tabla 5.3 (diapositiva 43 de respaldo), Tablas 6.7 y 6.10.

### 31 · PE1: dónde más se nota (`restricciones`) · ~0:35

**Idea central:** la diferencia más grande está en las restricciones y en el español.

1. **Restricciones (C@5, sin juez):** de **0,41 a 0,95** con filtros y 0,97 con la completa. Sin filtros, la completa cumple solo 0,65: **el reordenador no reemplaza a los filtros**.
2. **Español sobre ofertas en inglés:** BM25 0,33 → completa **0,76**, por encima de BM25 con traducción perfecta (0,62).
3. Matiz: el modelo multilingüe (+0,09 en español) **no es concluyente** tras Holm.

**Referencias:** Sec. 6.3.3–6.3.5, Tablas 6.10, 6.12 y 6.13.

### 32 · PE3: ¿con qué costo? (`costo`) · ~0:35

**Idea central:** el reordenamiento concentra el costo.

1. Construcción del contexto: **835 ms**, de los cuales **811 ms (97 %) son del reordenamiento**. Lo demás suma unos 24 ms.
2. Frente a la Iteración 1: **+0,75 s** hasta el primer token. Está por debajo de 1 s, aunque algunos usuarios lo notarían.
3. Mediana hasta el primer token: 1,96 s (p95 3,07 s). Capacidad: 1,3 consultas por segundo.
4. Dinero: **4,16 USD por mil consultas**; el reordenador corre en la GPU propia.

**Referencias:** Sec. 6.5, Tablas 6.22–6.25, Fig. 6.3.

### 33 · PE2: fidelidad y fallas silenciosas (`moraleja`) · ~0:40

**Idea central:** la fidelidad no vio la falla de restricciones; un RAG se evalúa por etapas.

1. Respuestas de la Iteración 1 a consultas con restricciones: **fidelidad 0,92** con **C@5 de 0,36**.
2. El diagrama explica por qué: la falla nace en la recuperación, que ignoraba las restricciones, y la fidelidad compara la respuesta con el contexto, no el contexto con lo que pidió el usuario (lo que se vio en la diapositiva 26).
3. Lo que sí la vio fue **C@5, una medida determinista** de una etapa intermedia.
4. Es un hallazgo emergente del Objetivo 3.

**Referencias:** Sec. 6.4 y 6.7.6, Tablas 6.19–6.21 y 6.29.

### 34 · PE2: alcance de RAGAS (`ragas-fallas`) · ~0:35

**Idea central:** precisar en qué condiciones vale la conclusión sobre RAGAS.

1. **Condiciones:** ragas 0.4.3, un juez (GPT-6 Sol) y un generador (qwen3.8-27b), ambos a T = 0, sobre las respuestas de la Iteración 1. Solo **2 de las 12 fallas** se podían probar así.
2. **Restricciones ignoradas:** la fidelidad, la relevancia de la respuesta y la precisión del contexto no la vieron; la relevancia del contexto la reflejó atenuada (0,771). **C@5 la reveló.**
3. **Respuesta en inglés a preguntas en español:** la relevancia de la respuesta reaccionó débilmente (0,845 frente a 0,910). **El detector de idioma la reveló** (21 de 25 respuestas en inglés).
4. **No se evaluaron:** las métricas con referencia, ARES, RAGChecker, eRAG ni un juez de condiciones. **La conclusión no se extiende a ellos.**

**Referencias:** Sec. 6.7.6, Sec. 6.8.2, Tabla 6.29.

### 35 · El balance: mejora, diferencia y costo (`balance`) · ~0:50

**Idea central:** en una sola tabla, cuánto mejora frente a BM25 y frente a la versión inicial, y qué cuesta.

1. **Frente a BM25:** nDCG@10 de **0,557 a 0,815**; P@5 de 0,348 a 0,667; MRR de 0,515 a 0,853.
2. **BM25 con filtros iguala el cumplimiento** (0,960 frente a 0,973), pero no la relevancia: esa diferencia la dan la búsqueda por significado y el reordenador.
3. **Español:** de 0,334 a 0,763, la distancia más grande.
4. **Frente a la versión inicial** (regla de la Iteración 1): P@5 de 0,477 a 0,667, MRR de 0,623 a 0,853 y **C@5 de 0,360 a 0,973**. Su nDCG@10 está marcado porque siempre devolvía 5 ofertas; en nDCG@5 pasa de 0,650 a 0,815.
5. **Costo:** BM25 busca en 0,2 ms y el contexto de JobAI tarda 835 ms (+0,75 s para el usuario). En dinero, 4,16 USD por mil consultas.

**Referencias:** Tablas 6.4, 6.12, 6.13 y 6.14 (Sec. 6.3), Tablas 6.22 y 6.25 (Sec. 6.5).

### 36 · Limitaciones (`limites`) · ~0:25 · ⏩ Se puede acortar

**Idea central:** los límites se declaran antes de que alguien los pregunte.

1. **El juicio:** un solo anotador humano, el autor. Se mitigó con 298 pares a ciegas, un segundo juez y etiquetas humanas.
2. **El material:** 1.068 ofertas, el 84 % de una sola fuente, en inglés y de tecnología; las consultas las escribió el autor.
3. **Decisiones posteriores:** la Iteración 2 se decidió tras la primera corrida; A8 y C2 quedan abiertas a propósito.
4. **El alcance:** sin usuarios reales, con un generador y parámetros fijos. Lo de RAGAS vale para cuatro métricas, un juez y dos fallas probadas.

**Referencias:** Sec. 4.9, Tabla 4.4, Sec. 6.8.6.

---

## Etapa 7 · Conclusiones: cómo se cumplió cada objetivo (28:30–31:50)

Objetivo de la etapa: responder la pregunta y mostrar, uno por uno, por qué se cumplió cada objetivo.

### 37 · Objetivo general: cumplido (`conclusiones`) · ~0:45

**Idea central:** la pregunta respondida en sus tres partes.

1. **¿Cuánto mejora?** nDCG@10 de 0,56 (BM25) a 0,82; **+0,22 aun con los mismos filtros**, robusto a los parámetros de BM25, al juez y a las etiquetas humanas.
2. **¿Qué la explica?** La recuperación densa, los filtros (C@5 de 0,41 a 0,95) y el reordenamiento (+0,10). La híbrida con RRF k = 60 sin ponderar no aportó; el modelo multilingüe no es concluyente.
3. **¿Con qué costo?** Unos 0,8 s por consulta, casi todo del reordenamiento; menos de medio centavo de dólar por consulta.
4. **Criterios de la Sec. 4.1:** (a) supera a BM25 con diferencia significativa: **cumple**; (b) C@5 de 0,97, sin umbral previo; (c) +0,75 s, por debajo de 1.000 ms: **cumple**.

**Referencias:** Sec. 7.1, Sec. 2.3.1, Tablas 6.4, 6.7, 6.12 y 6.22.

### 38 · Objetivos 1 y 2 (`concl-o12`) · ~0:40

**Idea central:** la literatura definió qué medir y el protocolo permitió medirlo con confianza.

- **O1, cumplido:**
  - Revisión estructurada en cuatro bases: 1.395 registros y 149 candidatos.
  - Límite estructural: el desajuste de vocabulario. Componentes que lo atacan: densa, filtros, híbrida, expansión, reordenamiento y modelos multilingües.
  - Vacío: evaluaciones para quien busca sin juez descrito ni medida de cumplimiento.
  - Fijó la comparación con BM25 y las cinco categorías.
- **O2, cumplido:**
  - Corpus congelado de 1.068 ofertas, 100 consultas y un conjunto de desarrollo aparte.
  - Nueve sistemas fijados antes de medir; permutaciones, bootstrap y Holm.
  - **Juez validado con κ 0,79** (el local, 0,51; el alterno, 0,84).
  - Todo publicado.

**Referencias:** Cap. 3, Anexo B, Tablas 3.1 y 4.1; Cap. 4, Tablas 4.2 y 6.1–6.3, Anexo D.

### 39 · Objetivos 3 y 4 (`concl-o34`) · ~0:45

**Idea central:** JobAI se mejoró con el protocolo y el aporte y el costo de cada componente quedaron medidos.

- **O3, cumplido:**
  - La Iteración 1 corrigió el almacenamiento y cinco fallas.
  - La Iteración 2: los componentes suben el nDCG@10 en **+0,138** sobre la densa (Tabla 6.7).
  - Se registraron **20 fallas** (12 del sistema, 10 de ellas silenciosas, y 8 del arnés).
  - Las Tablas 5.6 y 5.7 separan lo preexistente, lo modificado y lo nuevo, y los aportes.
- **O4, cumplido:**
  - Calidad: filtros C@5 0,41 → 0,95, reordenamiento +0,097, híbrida evaluada −0,004.
  - Fidelidad: 0,901 (0,980 en la verificación humana de 20 respuestas), sin cambio entre iteraciones.
  - Costo: 811 de 835 ms en el reordenador; 4,16 USD por mil consultas.
  - Motor (secundario): igual a esta escala; con 500.000 vectores y filtro del 1 %, Qdrant 0,98 y pgvector 0,88.

**Referencias:** Cap. 5, Tabla 6.28; Cap. 6, Tablas 6.7, 6.12, 6.22 y 6.25, Sec. 6.4 y 6.6 (detalle del motor en la diapositiva 44 de respaldo).

### 40 · Aportes metodológicos y científicos (`aportes`) · ~0:30

**Idea central:** además del software, el trabajo deja herramientas reutilizables y resultados acotados.

1. **Metodológicos (sirven para otro sistema):**
   - Evaluación por componentes frente a BM25 con y sin filtros.
   - Material de prueba con un conjunto de desarrollo aparte.
   - Juez validado.
   - Medidas deterministas por etapa.
   - Benchmark de almacenes.
   - Repetibilidad.
2. **Científicos (en las condiciones evaluadas):**
   - +0,22 frente a BM25 con filtros.
   - El aporte y el costo de cada componente.
   - El español, de 0,33 a 0,76.
   - El límite de cuatro métricas de RAGAS.
   - El registro de 20 fallas.
   - El resultado del motor vectorial.

**Referencias:** Sec. 5.5, Tabla 5.7.

### 41 · Trabajo futuro (`futuro`) · ~0:25 · ⏩ Se puede acortar

**Idea central:** confirmar, mejorar y cerrar.

1. **Confirmar:**
   - Consultas escritas por otras personas.
   - Un segundo anotador.
   - Un estudio con usuarios.
   - Ofertas en español.
   - Otras formas de evaluar la respuesta: métricas con referencia, ARES, RAGChecker y un juez de condiciones.
2. **Mejorar:**
   - Optimizar la híbrida antes de retirarla: calibrar k y los pesos, combinación convexa, otra profundidad, BM25 por campos o con traducción, BGE-M3.
   - Reordenar solo cuando la primera etapa sea incierta.
3. **Cerrar:** A8, C2, el contrato de "prácticas" y la conversión de monedas (A5).

**Referencias:** Sec. 7.2.

### 42 · Cierre (`gracias`) · ~0:15

**Idea central:** una frase para recordar.

- "Un pipeline RAG se evalúa **por componentes**: en JobAI no todos aportaron, el que más aportó es el que más cuesta, y las métricas de RAGAS evaluadas sobre la respuesta no vieron las fallas de la recuperación."
- Todo está en el repositorio público. "Gracias; quedo atento a sus preguntas."

---

## Preguntas probables y diapositiva de respaldo

| Si preguntan… | Ir a | Idea para responder |
|---|---|---|
| ¿Por qué esos parámetros de la híbrida? | 43 · `b-hibrida` (Tabla 5.3) | Se fijaron antes de medir; ajustarlos con la prueba la habría sobreajustado. |
| ¿Importa el motor vectorial? | 44 · `motor` (Sec. 6.6, Fig. 6.4) | No a la escala de JobAI; sí con filtros selectivos y muchos vectores. |
| Detalle de la Iteración 1 | 45 · `iter1` (Tabla 5.2) | La lentitud era de la consulta, no del motor. |
| Detalle de la Iteración 2 | 46 · `iter2` (Tablas 5.4 y 5.5) | Pasar de 30 a 20 candidatas: nDCG 0,832 → 0,830 y latencia de 1.184 a 788 ms. |
| ¿Qué se construyó en código? | 47 · `construccion` (Tablas 5.6 y 5.8) | ≈ 2.100 líneas, 8 comandos, 304 pruebas y requisitos RF/RNF verificados. |
| ¿Cuáles fueron todas las fallas? | 48 · `b-fallas` (Tabla 6.28) | 12 del sistema (10 silenciosas) y 8 del arnés. |
| ¿Los resultados dependen del juez? | 49 · `b-jueces` (Sec. 6.3.7) | Se mantienen con el segundo juez y con las etiquetas humanas. |
| ¿Importa el orden de la escalera? | 50 · `b-factorial` (Tablas 6.8–6.9) | Las interacciones son ≤ 0,006. |
| ¿Por categoría de consulta? | 51 · `b-categorias` (Tabla 6.10, Fig. 6.2) | El vocabulario sigue siendo la categoría más difícil. |
| ¿BM25 estaba mal configurado? | 52 · `b-bm25` (Tabla 6.6) | La mejor combinación de la rejilla da 0,60. |
| ¿Y la compuerta y la agregación? | 53 · `b-compuerta` (Sec. 6.3.8–6.3.9) | Dos activaciones erróneas en consultas de vocabulario. |
| ¿Cómo se validó el juez exactamente? | 54 · `b-matriz` (Tabla 6.2) | La matriz de confusión frente a 298 pares a ciegas. |
