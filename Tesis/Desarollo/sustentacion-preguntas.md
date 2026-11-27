# Preparación de la sustentación — respuestas a las preguntas probables

Preguntas de la sección V de `revision-jurado-26nov.md`, más otras que la revisión deja abiertas. Cada una tiene una respuesta corta para decir en voz alta (30 a 60 segundos), las cifras que la sostienen, dónde está en el documento y qué decir si el jurado insiste. Las cifras son las de la versión final (agrupamiento e2, juez final GPT-6 Sol salvo que se diga otra cosa).

Regla general: reconocer el límite primero y luego mostrar qué se hizo para acotarlo. Nunca afirmar más de lo que dice el documento.

---

## 1. ¿Qué parte de sus resultados depende de la generación? ¿Por qué es «RAG» y no «recuperación densa con reordenador»?

**Respuesta.** JobAI es un sistema RAG completo: clasifica la consulta, recupera cinco ofertas y un modelo de lenguaje redacta la respuesta a partir de ellas. La tesis se concentra en la recuperación porque es la parte de la que depende todo lo demás: el generador no puede mencionar una oferta que no recibió y redacta con la misma fluidez a partir de un contexto equivocado. Pero la generación sí se midió, y en tres cortes: en la configuración final, entre iteraciones y con cada peldaño de la escalera. El resultado es justamente lo que justifica estudiar la recuperación: con el mismo generador, la fidelidad no cambia con ningún componente (0,910 → 0,901), mientras que la calidad del contexto sí sube (relevancia del contexto 0,934 → 0,994; C@5 de las fuentes 0,400 → 0,962). Lo que mejora la recuperación llega a la respuesta como ofertas que cumplen lo pedido, no como una fidelidad mayor.

**Dónde:** Introducción (párrafo 2), §2.1, §4.2 (PE2), §6.4 (tabla de fidelidad por peldaño), Discusión de PE2.

**Si insisten («entonces es IR neuronal»):** la evaluación compara etapas de recuperación porque eso es lo que se puede comparar contra BM25; la generación no tiene un equivalente léxico con qué compararla. Lo propio de RAG está en medir qué de la recuperación llega a la respuesta, y eso se midió por peldaño.

---

## 2. Usted etiquetó, diseñó y escribió todo. ¿Por qué creer en la referencia humana, sobre todo después de que le mostraron los desacuerdos?

**Respuesta.** Es el límite más serio y está declarado. Por eso la revisión de la calibración solo se usó para elegir el juez, no para medir su validez. La medida de validez son los 298 pares de validación, que etiqueté después de elegir el juez, a ciegas, sin ver ninguna etiqueta de juez y sin volver a tocar el prompt: κ binario de 0,786 [0,706; 0,858]. Además, la conclusión no descansa solo en esas etiquetas: un segundo juez de otra familia (Claude Sonnet 5.5) juzgó todo el agrupamiento, también supera el umbral con las mismas etiquetas (κ 0,839 [0,764; 0,902]) y ordena los 32 sistemas casi igual (Spearman 0,991); con él se mantienen todas las conclusiones principales.

**Dónde:** §6.2 (tablas de calibración, confusión y acuerdo de los dos jueces), §6.3.7 (robustez), §6.8.6 (primer límite), Tabla 4.4 (amenazas a la validez).

**Si insisten («los dos jueces pueden estar sesgados igual»):** sí, los jueces LLM coinciden más entre sí que con personas (Fröbe et al., 2025). Por eso también se midió el aporte del reordenador **solo con etiquetas humanas** (nDCG@10 de lista condensada): +0,091 [+0,020; +0,167], más que con el juez sobre los mismos pares (+0,070). Y la recomendación de trabajo futuro es un segundo anotador humano.

**No decir:** que otras personas etiquetaron la validación. No hay registro que lo respalde y el documento dice que las etiquetas son del autor.

---

## 3. ¿Por qué no usó *context precision* antes de concluir que RAGAS no detecta la falla?

**Respuesta.** Tenía razón la observación, y se corrigió: en la ronda final se calcularon la relevancia del contexto y la precisión del contexto sin referencia sobre las mismas respuestas. La conclusión cambió y quedó más precisa. La relevancia del contexto **sí reacciona** a la falla A4, en la dirección correcta: 0,771 en las 12 respuestas de la Iteración 1 con menos de la mitad de fuentes que cumplían, frente a 0,917 en las otras seis (r = 0,62 con el cumplimiento). Pero está comprimida: un contexto en el que más de cuatro de cada cinco ofertas violan la condición todavía saca 0,771, porque la métrica da la nota máxima si el contexto unido contiene *alguna* información relevante (lo verifiqué en el código de ragas 0.4.3). La precisión del contexto (r = 0,25) y las dos métricas de la respuesta no lo detectan. Solo el cumplimiento de las fuentes (C@5 0,167 en ese grupo) lo señala sin ambigüedad.

**Dónde:** §6.4 (tabla de métricas de contexto), §6.7.6 (contrafactual), anexo de métricas de RAGAS (fórmulas de las dos métricas).

---

## 4. El OE4 estaba incumplido en parte. ¿Por qué no midió la fidelidad por componente?

**Respuesta.** Se midió. Las 85 consultas se respondieron de nuevo con cada peldaño (denso, + filtros, + híbrida, completo), con el mismo generador a temperatura 0, y se puntuaron con RAGAS. La fidelidad no cambia con ningún componente (0,910 / 0,914 / 0,909 / 0,901; ninguna diferencia significativa); la relevancia del contexto sube de 0,934 a 0,994 (+0,060, p = 0,005 entre el primer y el último peldaño). El OE4 queda cumplido: aporte y costo por componente en calidad de recuperación, en la respuesta, en latencia y en dinero.

**Dónde:** §6.4 (tabla de fidelidad por peldaño), Conclusiones (cuarto objetivo).

**Si insisten («un solo generador»):** es el cuarto límite declarado (§6.8.6): no se sabe si otro generador aprovecharía de otra forma un contexto mejor.

---

## 5. ¿Por qué no volvió a juzgar con Claude Sonnet 5.5, si ya estaba validado?

**Respuesta.** Se hizo en la ronda final: Sonnet juzgó los 2.404 pares del agrupamiento (0 respuestas sin etiqueta) y los 298 de validación. κ binario 0,839 [0,764; 0,902], ponderado 0,906. Con la regla de §4.5 (solo se afirma lo que se mantiene con ambos jueces), se mantienen: completa y densa frente a BM25, con y sin filtros; filtros y reordenamiento en la escalera; la híbrida sin efecto. Dos diferencias pequeñas dependen del juez y no se afirman: HNSW frente a exacto en pgvector (solo significativa con GPT-6 Sol) y la completa frente a la completa sin filtros (solo con Sonnet). Sonnet es más estricto en el nivel (etiqueta 0 en el 40,2 % de los pares frente al 15,5 %), pero ordena igual.

**Dónde:** §6.2 (acuerdo de los dos jueces), §6.3.7 (tabla de robustez). Costo: 6,62 USD en Anthropic.

---

## 6. ¿Su BM25 es comparable con el de Lucene? ¿Ajustó k1 y b?

**Respuesta.** Es una implementación propia con los parámetros habituales (k1 = 1,2, b = 0,75) y la variante de IDF de Lucene; un solo campo (título, habilidades y descripción), minúsculas sin tildes, palabras vacías del inglés y un *S-stemmer* ligero en lugar de Porter para no romper términos técnicos (anexo de configuración de BM25). No se comparó con Pyserini. Para responder si los parámetros explican la ventaja, se evaluó una rejilla k1 ∈ {0,9; 1,2; 1,6} × b ∈ {0,4; 0,75; 0,9}, con y sin filtros: BM25 varía entre 0,550 y 0,560, y BM25 con filtros entre 0,579 y 0,599. Elegir la mejor combinación con el propio conjunto de prueba es una cota optimista para BM25, y aun así queda lejos de la configuración completa (0,599 frente a 0,815).

**Dónde:** §6.3.1 (tabla de sensibilidad de BM25), anexo de configuración de BM25.

**Si insisten («sin traducción en español»):** la tabla por idioma incluye BM25 sobre la contraparte en inglés de cada consulta en español, que equivale a BM25 con una traducción perfecta; la configuración completa en español la supera en 0,15 y empata con BM25 con filtros y reordenamiento sobre esa traducción (§6.3.5).

---

## 7. ¿Cuántos usuarios simultáneos aguanta JobAI con el reordenador? ¿Cuánto cuesta por consulta?

**Respuesta.** En el equipo de evaluación (RTX 3060), la construcción del contexto se satura en unas 1,3 consultas por segundo desde dos trabajadores simultáneos (1,29-1,30), y la mediana crece casi en proporción: 810 ms con uno, 6.195 ms con ocho. El servidor de reordenamiento es un solo proceso que no agrupa solicitudes en lotes, así que las consultas simultáneas se turnan en la GPU. En dinero, las llamadas al modelo de lenguaje cuestan 0,00416 USD por consulta (4,16 USD por mil), el 80 % por la generación; el reordenamiento corre en la GPU propia y no tiene costo por consulta en el proveedor. Los tokens se contaron con el tokenizador oficial del modelo y coincidieron exactamente con lo que reporta Groq en una llamada de verificación.

**Dónde:** §6.5 (tablas de carga y de costo). Para escalar: lotes en el servidor de reordenamiento, menos candidatas o reordenar solo cuando la primera etapa es incierta (Discusión, trabajo futuro).

---

## 8. ¿Qué construyó durante la tesis y qué ya existía?

**Respuesta.** La plataforma existía: entre marzo y septiembre de 2026 construí la ingesta de las tres fuentes, la fragmentación tipada, el almacenamiento en pgvector, el clasificador con plantillas SQL, un RAG con una sola búsqueda densa y la aplicación web. Durante la tesis (octubre y noviembre) construí tres cosas: los cambios de las dos iteraciones (interfaz de almacén vectorial con pgvector y Qdrant, consulta e índice corregidos, filtros dentro de cada motor, BM25 con RRF, servidor de embeddings y reordenamiento en GPU con la compuerta, modelo multilingüe, regla de idioma y las correcciones de las fallas; unas 2.100 líneas en 39 archivos del servidor); el arnés de evaluación (ocho comandos de línea de comandos, el juez para varios proveedores, RAGAS y los scripts que generan todas las tablas y figuras); y el benchmark de almacenes vectoriales. Las pruebas unitarias pasaron de 24 a 43 archivos y las 304 pruebas pasan.

**Dónde:** §5.5 (tabla de requisitos y verificación).

---

## 9. ¿Publicar el corpus respeta los términos de Remotive y Findwork?

**Respuesta (oral, no está en el documento por decisión del autor).** El corpus se publicó con fines académicos, para que la evaluación sea reproducible, y son ofertas ya vencidas, que se descargaron de las API públicas de cada fuente, con la fuente y el enlace original de cada oferta. No contiene datos de quienes buscan empleo.

**Si insisten (riesgo conocido):** los términos de Findwork (895 ofertas) no están publicados y Remotive pide no enviar sus ofertas a sitios de terceros. Si alguna fuente lo objeta, la alternativa está preparada: dejar Jobicy completo y, de las otras dos, solo identificadores, URL y el resumen SHA-256, que permiten reconstruir y verificar el corpus sin redistribuir el texto.

---

## 10. ¿Cómo maneja el sesgo y la discriminación un sistema de recomendación de empleo?

**Respuesta.** Es un riesgo real y el documento lo trata en §4.10. Un buscador decide qué ofertas ve cada persona; los modelos de embeddings, el reordenador y el generador se entrenaron con texto de la web y pueden asociar cargos con rasgos como el género o la edad, y esos sesgos son difíciles de detectar desde fuera (Raghavan et al., 2020). El AI Act clasifica como de alto riesgo los sistemas de reclutamiento y selección, incluidos los que dirigen anuncios; JobAI ayuda a quien busca, no a quien selecciona, así que no entra directamente, pero comparte el riesgo. Esta tesis **no mide equidad**: las consultas no expresan atributos personales y la relevancia se juzga frente a la necesidad. Evaluar si el sistema trata distinto a perfiles equivalentes queda como trabajo futuro. Sobre datos: la evaluación no usa currículos; en producción, el currículo lo analiza un proveedor externo, y bajo la Ley 1581 de 2012 eso requiere autorización previa e informada (art. 9) y cuidado con la transferencia internacional (art. 26).

**Dónde:** §4.10.

---

## Otras preguntas que la revisión deja abiertas

### 11. Con 1.068 ofertas y 60 necesidades, ¿qué se puede generalizar? ¿No confirma lo que ya se sabía?

Se generaliza poco y el documento no lo hace: es un estudio de caso. Lo que se sabe ahora que no se sabía: (1) en la búsqueda de empleo desde quien busca, con componentes genéricos y sin datos propios, la ventaja sobre BM25 es grande y robusta (dos jueces, etiquetas humanas, rejilla de BM25, BM25 con los mismos filtros); (2) los filtros sirven si la extracción es buena, al contrario de lo que encontraron Hossain et al. con extracción incompleta; (3) una fusión RRF sin ponderar no aprovecha una lista léxica mucho más débil; (4) la fidelidad no ve la calidad de la recuperación, y las métricas de contexto de RAGAS la ven solo comprimida; (5) los componentes casi no interactúan (factorial). Además del resultado, queda un protocolo repetible y publicado.

### 12. ¿Retirar la búsqueda híbrida no es una conclusión sobre una sola configuración (RRF, k = 60)?

Sí, y así se dice: el resultado es que una fusión RRF sin ponderar no aporta cuando una lista es mucho más débil, no que la información léxica sea inútil. El factorial 2³ confirma que la híbrida no aporta en ninguna combinación (efecto +0,000 [−0,019; +0,019]) y que no hay interacciones relevantes (|·| ≤ 0,006). Las alternativas (combinación convexa, k calibrado, traducir la consulta antes de BM25) se recomiendan decidirlas con el conjunto de desarrollo.

### 13. La Iteración 1 nunca se midió de verdad.

Ahora sí: se reprodujo su regla real (e5-base-v2, 15 fragmentos, similitud ≥ 0,5, hasta cinco ofertas). En las cinco primeras posiciones equivale a la aproximación anterior (nDCG@5 0,650 frente a 0,651; P@5 0,477 frente a 0,473), y frente a la Iteración 2 el nDCG@5 sube a 0,815 y el C@5 de 0,360 a 0,973 (§6.3.6, tabla de la Iteración 1 real).

### 14. Los criterios de éxito se fijaron después de medir, y la Iteración 2 se decidió después de ver la prueba.

Está declarado (§4.1 y Limitaciones). Lo que sí se fijó antes de la corrida final: las reglas de decisión del conjunto de desarrollo (reordenador, candidatas, umbral), la corrección por comparaciones múltiples y la unidad de análisis. Los análisis agregados después forman familias de pruebas aparte y no cambiaron el sistema; las fallas vistas en la prueba solo se corrigieron si la corrección no dependía del texto de las consultas (A7), y A8 y C2 quedaron abiertas a propósito.

### 15. La configuración del desarrollo se eligió con un juez que no pasó el umbral (κ 0,508).

Es cierto y está dicho (§5.4): era el único juez disponible entonces. La regla se aplicó con el juez de desarrollo, y el aporte del reordenamiento se confirmó después en el conjunto de prueba con el juez final, con el alternativo y con etiquetas humanas.

### 16. Se evalúa una configuración que no es la desplegada.

Sí: la desplegada usa embeddings de Gemini y no tiene reordenador. Se evalúa la configuración de referencia, definida en el repositorio, porque es la que se puede reproducir con modelos locales y versiones fijadas (Tabla 5.1). El corpus se analizó con Llama 3.1 8B y no con gpt-oss-120b; también está declarado.

### 17. La comparación de latencia mezcla CPU y GPU, días y un proveedor externo.

Por eso se compara por etapa y con la misma definición: el embedding baja de 54 a 13,5 ms por la GPU, no por el modelo; el retraso que agrega la Iteración 2 es el reordenamiento (~0,8 s). Las mediciones del proveedor son de días distintos y se reportan como tales. La prueba de carga del sistema completo ahora existe (pregunta 7).

### 18. ¿Por qué un juez LLM y no anotadores humanos para todo?

Juzgar 2.404 pares a mano no era viable para una persona, y la literatura muestra que un LLM puede predecir preferencias humanas (Thomas et al., 2024), siempre que se valide. Se validó con 298 pares a ciegas, se eligió con una regla fijada antes de anotar, es de otra familia que el generador y el reordenador, y se confirmó con un segundo juez y con las etiquetas humanas.

---

## Cifras para tener a mano

| Qué | Cifra |
|---|---|
| nDCG@10: completa / BM25 / BM25 + filtros | 0,815 / 0,557 / 0,595 |
| Completa − BM25 | +0,258 [+0,202; +0,315] |
| Completa − BM25 + filtros + reordenamiento | +0,121 |
| Escalera: filtros / híbrida / reordenamiento | +0,044 / −0,004 / +0,097 |
| C@5: denso → + filtros → completa | 0,407 → 0,953 → 0,973 |
| κ binario validación: GPT-6 Sol / Sonnet | 0,786 / 0,839 |
| Spearman entre jueces (32 sistemas) | 0,991 |
| Reordenador con etiquetas humanas | +0,091 [+0,020; +0,167] |
| Fidelidad por peldaño | 0,910 → 0,901 (sin cambio) |
| Relevancia del contexto por peldaño | 0,934 → 0,994 |
| Reordenamiento: latencia / capacidad | ~0,8 s / ~1,3 consultas/s |
| Costo por consulta (LLM) | 0,00416 USD (4,16 USD por mil) |
| Retraso añadido hasta el primer token | 0,75 s |
| Fallas encontradas | 20 (12 del sistema, 8 del arnés) |
