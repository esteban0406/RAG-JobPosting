# Revisión de coherencia del PDF (26-nov-2026)

Fuente: `Tesis/Desarollo/borradores/vista-previa-final.pdf` (134 págs., compilado el 26-nov a las 20:30).
Revisión hecha solo sobre el PDF: texto completo, cifras recalculadas desde las tablas y figuras renderizadas.
Las páginas son las impresas en el documento.

**Verificado sin problemas:** sumas del corpus (895+162+11 = 1.068; 682+386), agrupamiento
(1.977+272+155 = 2.404 pares en 32 sistemas), matriz de confusión (márgenes, κ = 0,786, 91 frente a 103
relevantes, 28 desacuerdos), efectos del factorial recalculados desde la Tabla 6.8, costos de la Tabla 6.25
(0,00416 USD por consulta, 80 % en la generación), latencias por etapa, conteos de fallas (12+8; P/I/C = 5/4/3;
FP/Gen.), las 100 consultas de la Tabla A.2 por categoría e idioma, cribado (1.395 → 149) y familias de Holm
(14/9/5/7).

Prioridad: A1–A8 y B12–B13.

**Estado (26-nov, noche):** corregido y pasado a `Plantilla/` (diff 0 líneas, 136 págs.); en los borradores, `tables.py`, `figures.py`, `annexes.mjs`, `referencias.bib`, `apalike-es.bst` y `F01-Approval.tex`; vista previa de 137 págs. sin errores y `check-numbers.py` en 0. Sin commit.

**Hallazgo adicional al verificar en el código:** los filtros del benchmark de almacenes no usan los atributos heredados de la oferta, sino un atributo uniforme asignado al azar (`bucket` en `evaluation/bench/bench.py`). §4.7 decía que los filtros conservaban su correlación con el contenido; se corrigió en §4.7 y el Anexo A.10.

## A. Contradicciones de fondo

- [ ] **A1. Agradecimientos (p. iii):** sigue el texto «[Pendiente: …]». — *pendiente del autor*
- [x] **A2. Configuración evaluada frente a la de referencia (pp. 25, 32, 33):** las Secciones 4.3 y 5.1 dicen
  que la evaluada coincide con la de referencia salvo en el modelo que analizó el corpus. La Tabla 5.1 pone
  pgvector en la de referencia y Qdrant en la evaluada: también difiere el almacén vectorial.
- [x] **A3. «Tres de los cuatro componentes de la Iteración 2» (p. 84):** incluye la recuperación densa, que ya
  existía antes de la tesis. La misma página dice que la Iteración 2 agregó cinco cosas (filtros, híbrida,
  reordenamiento, modelo multilingüe y compuerta).
- [x] **A4. Resumen y Abstract: «El reordenamiento fue lo que más aportó (+0,097)» (pp. v–vi):** la recuperación
  densa aporta +0,120 frente a BM25. En el cuerpo siempre se matiza con «sobre la recuperación densa». Lo mismo
  en la p. 84 («el reordenamiento, el que más aporta»).
- [x] **A5. 6.8.1: «se mantienen todas las de la escalera» con el segundo juez (p. 79):** HNSW frente a exacto
  pertenece a la familia de la escalera y es una de las dos diferencias que cambian (Tabla 6.15).
- [x] **A6. Consultas con restricciones: 24 / 21 / 18 / 15 no se reconcilian.**
  - 24 consultas anotadas (p. 24); «2 de las 24 que lo requerían» (p. 54); «22 de 24» (p. 78).
  - Las Tablas 6.20 y 6.21 usan 18 y 21 «con restricción esperada»; C@5 (Tabla 6.12) se calcula sobre las
    15 necesidades de la categoría.
  - La Tabla A.2 y el Anexo A.3 lo explican: algunas tienen el conjunto de filtros vacío (por ejemplo,
    en-co-06, Europa, sin filtro posible), y en-no-02 y es-no-02 tienen filtro aunque son ruidosas.
  - Por tanto «que lo requerían» es falso y la población de la Tabla 6.12 no es la de la 6.21.
  - Arreglo: una frase que fije la composición (cuántas de las 24 tienen filtro no vacío) y definir C@k
    cuando Fq está vacío (A.7 no lo define).
- [x] **A7. «Recuperación real de la Iteración 1» (pp. 56, 38–39, 64–65):** la Tabla 5.3 y la Sección 5.4
  describen dos rutas en la Iteración 1: búsqueda semántica sin restricciones si había señales de recuperación,
  y filtro SQL por subcadena del título si el clasificador extraía restricciones. La p. 65 dice que 29 de 30
  consultas pasaban por el clasificador LLM. La «regla real» solo reproduce la ruta semántica sin filtros, así
  que «la falla A4 medida sobre la regla real» (p. 56) no es exacta para las consultas con restricciones.
- [x] **A8. Anexo A.5, segundo criterio (p. 92):** dice que se descartaron los modelos cuyo razonamiento no puede
  desactivarse y exige temperatura 0, pero Claude Sonnet 5.5 («no admite una temperatura fija», razonó en una
  cuarta parte de los pares) fue candidato. El criterio no puede ser a la vez filtro previo y desempate (p. 45).
- [x] **A9. Huella de deduplicación:** la Figura 5.3 (p. 36) usa título, empresa y descripción; el Anexo C.2
  (p. 102) agrega la ubicación.
- [x] **A10. Anexo B, Semantic Scholar (pp. 98–99):** «los 50 más citados de cada cadena» con «202 de C1» da
  8×50 + 202 = 602, no los 547 de la Tabla B.2; el texto también contradice el «(los 202 de C1)».
- [x] **A11. «Nueve cadenas, una por tema del capítulo» (p. 11):** la Tabla B.1 no cubre bases vectoriales,
  text-to-SQL, filtros ANN, búsqueda híbrida ni modelos multilingües, y C3–C5 caen en una sola sección (3.7).

## B. Afirmaciones que van más allá de la evidencia

- [x] **B12. Reordenamiento y etiquetas humanas (pp. 79, 86):** en la Tabla 6.16 solo 1 de las 4 comparaciones
  del reordenador muestra ganancia (+0,091); sobre denso + filtros, BM25 + filtros y denso da +0,007, −0,001 y
  +0,028. El juez sobre los mismos pares tampoco ve ganancia ahí: es la lista condensada la que pierde
  sensibilidad. Decirlo así en lugar de «se confirma».
- [x] **B13. «La ventaja se mantiene … con las etiquetas humanas» (p. 84):** vale frente a BM25 (p = 0,007), no
  frente a BM25 + filtros (p = 0,059). En esa fila el IC excluye el cero pero p > 0,05: explicarlo.
- [x] **B14. «Los filtros elevan … de 0,400 a 0,962» (p. 86):** 0,962 es la configuración completa; con solo
  filtros es 0,933.
- [x] **B15. Marco metodológico:** la Sección 2.4 dice seguir Design Science Research (Hevner) y la 4.1 se define
  como estudio de caso (Runeson y Höst); DSR no vuelve a aparecer.
- [x] **B16. «La mayoría en la ingesta» (p. 37):** las correcciones de la Iteración 1 (A1, A2, B1, B2, C1) son de
  RAG, agregación y búsqueda vectorial; A5, la de ingesta, es de la Iteración 2.

## C. Inconsistencias menores de datos y definiciones

- [x] Redondeo en el resumen: «BM25 con filtros 0,59» con 0,595 en la tabla; con el criterio que lleva 0,815 a — *sin cambio: 0,5948 → 0,59 y 0,815 → 0,82 son redondeos correctos*
  0,82, sería 0,60.
- [x] p. 47: 0,667 / 0,91 = 73 %, no 74 %.
- [x] Valores p: la Tabla 6.7 da p_Holm = 0,001 (reordenamiento; completa frente a denso) y la 6.15 da
  «< 0,001». La Tabla 6.7 dice «Iteración completa frente al denso»; el resto dice «completa».
- [x] p. 68: «Qdrant ≥ 0,97 desde efsearch = 64 con todos los filtros y escalas», pero con 500.000 vectores sin
  filtro da 0,950.
- [x] Anexo A.9 (p. 95): anuncia «dos métricas» y lista cuatro. La escala de relevancia del contexto («1 si la
  contiene en parte, 2 si contiene alguna») es ambigua, y sobre ella descansa el argumento de compresión de 6.7.6.
- [x] Anexo A.6: la ficha dice `Remote: yes` literal, no un marcador.
- [x] Anexo A.10: el vector sintético interpola dos ofertas pero «hereda los atributos de la oferta»; ¿de cuál?
- [x] Sección 4.10 (p. 31): «solo se enviaron ofertas, consultas y respuestas», pero el cribado bibliográfico
  envió registros a un asistente de IA; «las consultas las redactó el autor», pero las 15 fuera de dominio las
  escribió otra persona; promete la equidad como trabajo futuro y la 7.2 no la retoma.
- [x] Sección 5.2 (p. 34): «tres reglas corrigen la salida cuando etiqueta y plantilla se contradicen»; solo una
  de las tres reglas del Anexo C.3 hace eso.
- [x] p. 59: las dos activaciones erróneas de la compuerta están exactamente en 0,082; si es un máximo, decirlo.
- [x] Sección 6.7.6 (p. 77): «las demás fallas» no menciona A3, A7, A8, C1 ni C2.
- [x] Tabla 4.3 (p. 28): no incluye relevancia y precisión del contexto, la verificación humana de la fidelidad
  ni nDCG@5, que se reportan después.
- [x] Tabla 3.1 (p. 13), fila «Este trabajo»: «ofertas …, inglés y español»; las ofertas están solo en inglés.
- [x] Anexo B: el texto dice que las cadenas se aplicaron a título y resumen; la fila de ACM dice «todos los
  campos».
- [x] Verificar (p. 34): «el límite de 512 tokens del modelo» para Qwen3-Reranker-0.6B; el modelo admite un
  contexto mucho mayor, probablemente es un límite configurado.
- [x] Cronología: la Tabla 5.1 no da la fecha de la generación de la Iteración 1. Entre el corpus del 10-oct y la — *sin cambio: la Tabla 5.1 ya da el 14-oct para las dos generaciones (It. 1 a las 00:32, It. 2 a las 20:15)*
  corrida del 14-oct caben la Iteración 1, su primera corrida, la Iteración 2 y la selección en desarrollo;
  posible pregunta del jurado.

## D. Redacción

- [x] p. 7: «cuanto menos documentos» → «cuantos menos».
- [x] p. 36: «compuerta de sin resultados» → «de ausencia de resultados».
- [x] p. 20: «el riesgo que documenta Li et al.» → «documentan» (plural en el resto del texto).
- [x] pp. 53 y 78: «Esa categoría sigue siendo la más difícil» viene justo después de «exactas»; parece decir que
  las exactas son las más difíciles.
- [x] p. 47: «Estos conteos son por consulta» aparece antes de los conteos.
- [x] p. 14: «La evaluación de este trabajo reúne esos elementos. Falta, por tanto, …» invierte el orden lógico
  (primero el vacío, después cómo se cubre).
- [x] p. 6 (Sección 2.5): la frase de los motores vectoriales mezcla la no generalización a dominios e idiomas.
- [x] Redundancia: Cranfield y agrupamiento explicados tres veces (2.6.4, 3.7, 4.5); BM25 dos veces (2.6.1, 3.2); — *hecho (27 recortes): cada concepto se explica una vez y el resto remite a esa sección*
  «Thakur … 18 colecciones» cuatro veces.
- [ ] Términos mezclados: «hojas de vida» / «currículos»; «Denso» / «Densa» (Figura 6.1); identificadores de — *parcial: Tabla 6.8 sin identificadores; «hojas de vida» se mantiene para TalentCLEF y «Densa» en la figura queda igual*
  código en la Tabla 6.8 (qdrant-hybrid-rerank-nofilter…).
- [x] Tabla 4.4 (p. 30): cita A7, A8 y C2 antes de que se definan.

## E. Forma y maquetación

- [ ] Índice: «Lista de siglas» y «Glosario» sangrados como subentradas; romanos en mayúscula (X, XI) frente a — *parcial: siglas y glosario sin sangría; romanos y «A.10.Datos» vienen de la clase de la plantilla*
  minúscula en el pie (x, xi); falta espacio en «A.10.Datos».
- [ ] Siglas: «MS MARCO» partido en dos filas; faltan RF/RNF, FP, IDF y ACORN. Glosario: espacio antes de los dos — *parcial: siglas agregadas; el espacio del glosario es corrección itálica, no visible*
  puntos en «BENCHMARK :», «TOKEN :», «(CHUNK ):».
- [x] Tabla 3.1: el rótulo «Para comparación» queda solo al pie de la p. 12.
- [x] Figura 6.2: barras de error sin explicar en el pie.
- [x] Figura 6.4: «pgvector» y «pgvector, barrido iterativo» solo se distinguen por el trazo.
- [ ] Espacios en blanco grandes por flotantes en las pp. 35 y 52. — *pendiente: flotantes*
- [x] Bibliografía: mayúsculas perdidas por BibTeX («Task a», «in europe», «? a big bench», «? investigating», — *hecho salvo el corte «ar- Xiv»*
  «? a comprehensive», «Text2sql»); «vol. … of» en bibliografía en español; corte «ar- Xiv».
- [x] «Bogotá D.C.» en la portada y «Bogotá D. C.» en la hoja de aceptación.
