# Biomedical Review Studio v7.1 · Guía de uso

[English](../../USAGE.md) · [简体中文](zh-CN.md) · [繁體中文](zh-TW.md) · [日本語](ja.md) · [한국어](ko.md) · **Español** · [Français](fr.md) · [Deutsch](de.md) · [Português (Brasil)](pt-BR.md)

[Descargar la herramienta](https://github.com/CHENHANGCN/biomedical-review-studio/releases/download/v7.1/biomedical-review-studio-v7.1.zip) · [Instalación en Codex](https://learn.chatgpt.com/docs/build-skills) · [Repositorio](../../README.md) · [Guía sin conexión](https://github.com/CHENHANGCN/biomedical-review-studio/releases/download/v7.1/biomedical-review-studio-v7.1-guide.html)

Para revisiones narrativas en biomedicina. Si solo tienes un tema, empieza por la sección 2. Para pulir un borrador, ve a la 3. Si ya recibiste comentarios de los revisores, ve a la 5.

## 1. Instalación y primera prueba

Descomprime el ZIP de la versión 7.1 y coloca la carpeta `biomedical-review-studio` completa en el directorio de habilidades de Codex. Para una instalación de usuario, comprueba que exista `~/.agents/skills/biomedical-review-studio/SKILL.md`. En Windows, ~ representa tu carpeta de usuario. Si la herramienta no aparece, comprueba que no haya dos carpetas del mismo nombre una dentro de otra y reinicia Codex.

La conversación empieza en chino de forma predeterminada. Al editar se conserva el idioma del original. Los manuscritos nuevos se redactan en inglés salvo que indiques otro idioma. Puedes elegir idiomas distintos para el texto y las notas. Copia en Codex la instrucción que necesites.

Prueba estas dos instrucciones en orden en la misma conversación. Los datos son ficticios. No necesitas archivos ni acceso a internet.

### Comparar resultados

```text
$biomedical-review-studio
Con estos datos simulados, redacta dos frases en español sobre los resultados y conserva
las etiquetas de las fuentes.
[A] En enero, 12 personas enviaron 60 registros de presión arterial tomados en casa.
[B] En febrero, 18 personas enviaron 90 registros.
Compara el total y la media de registros por persona que envió datos.
```

> El total pasó de 60 a 90. La media fue de 5 registros por persona en ambos meses.

### Corregir una cifra

```text
$biomedical-review-studio
Corrige la fuente simulada [B]. En febrero fueron 15 personas y el total sigue siendo de
90 registros.
Reescribe las dos frases en español. Conserva lo que siga siendo válido. No añadas
valores de presión arterial.
```

> La media de febrero cambia a 6 y el total sigue siendo 90. Las personas pueden variar de un mes a otro. No se aportan valores de presión arterial.

## 2. Del tema a la redacción

Sustituye el ejemplo por tu tema. Compara enfoques y usa la pregunta que elijas en la instrucción siguiente. Las búsquedas en línea dependen de las herramientas y del acceso a las fuentes.

### Elegir la pregunta

```text
$biomedical-review-studio
Planea una revisión narrativa en español sobre el control domiciliario de la presión
arterial para profesionales de atención primaria.
Compara dos preguntas. ¿Quién mantiene el registro a lo largo del tiempo? ¿Dar
información sobre los resultados mejora el control de la presión arterial?
Para cada una, propone comparaciones entre grupos, búsquedas en inglés y un hallazgo que
cambiaría la interpretación. Aún no redactes el texto.
```

### Buscar y planificar

```text
$biomedical-review-studio
Busca en línea estudios sobre la devolución de resultados en la medición domiciliaria de
la presión arterial. Compara revisiones recientes y estudios originales. Prioriza los
que mantienen el mismo protocolo de medición y varían la forma de comunicar los
resultados.
Indica en español las fuentes, las partes leídas, los resultados contradictorios y el
esquema revisado. Si no tienes acceso, entrega solo el plan de búsqueda.
```

### Redactar una sección

```text
$biomedical-review-studio
Usa únicamente los artículos adjuntos. Redacta en español una sección para atención
primaria que compare distintas formas de comunicar los resultados.
Distingue la frecuencia de registro del control de la presión arterial. Explica cómo se
relacionan los hallazgos. Cita cada fuente junto a la afirmación correspondiente.
Enumera las lagunas al final.
```

## 3. Pulir, traducir y actualizar

Adjunta el texto y sus referencias. La revisión de estilo conserva el sentido, la estructura y las limitaciones pertinentes. Para acotar la tarea, pide que solo se corrijan ortografía y puntuación.

### Pulir sin ampliar

```text
$biomedical-review-studio
Pule la sección 6.2 adjunta en el idioma original. Conecta los hallazgos relacionados y
agrupa las salvedades repetidas.
Conserva cifras, citas y matices que afecten a la interpretación. Devuelve solo el texto
revisado.
```

### Traducir

```text
$biomedical-review-studio
Traduce la sección adjunta al inglés académico. Conserva los párrafos, las unidades, las
negaciones, las citas y el grado de incertidumbre.
Explica en español los términos ambiguos en una nota posterior.
```

### Incorporar nuevos datos

```text
$biomedical-review-studio
Compara el nuevo artículo con el borrador y mantén la extensión. Conserva las
comparaciones útiles y retira las explicaciones que hayan perdido sustento.
Revisa título, resumen, pies de figura y conclusión. Mantén el idioma del manuscrito y
explica por separado en español qué hallazgo cambió la interpretación.
```

## 4. Comprobar citas y figuras

Incluye el manuscrito, la bibliografía y los artículos disponibles. Adjunta las figuras originales con sus leyendas. Tras identificar una publicación, comprueba qué afirmaciones respalda.

### Verificar una cita

```text
$biomedical-review-studio
Comprueba las citas de la sección 3 adjunta, frase por frase. Verifica por separado la
identidad de la publicación, las correcciones o retractaciones y el respaldo de cada
afirmación.
Indica en español la frase, la ubicación en la fuente, la valoración y la corrección
sugerida. Distingue entre lectura del resumen, texto completo no disponible y consulta
fallida. Señala saltos de numeración y citas pendientes.
```

### Revisar una figura

```text
$biomedical-review-studio
Contrasta cada flecha de la figura 2 con la leyenda y el manuscrito. Identifica las
asociaciones representadas como efectos causales.
Indica en español la fuente y una corrección concreta. Si solo puedes leer la leyenda,
delimita el alcance de la revisión.
```

## 5. Revisión simulada y respuesta a la revista

Comparte únicamente material autorizado y elimina los identificadores de pacientes. La simulación no sustituye la revisión por pares. Para responder a una revista, adjunta la decisión editorial, los comentarios originales y una versión con ubicaciones estables.

### Pedir una revisión simulada

```text
$biomedical-review-studio
Pide a cuatro revisores virtuales que evalúen por separado la misma versión del
manuscrito, las figuras, las tablas y las referencias.
Reparte la evaluación entre originalidad, evidencia y métodos, mecanismos y
generalización, y argumentación y redacción. Entrega en español los informes
individuales, las discrepancias y las prioridades. No modifiques el texto.
Si no puedes aislar los contextos, identifica el resultado como una evaluación
preliminar de un solo modelo desde cuatro perspectivas.
```

### Responder a los revisores

```text
$biomedical-review-studio
Revisa el manuscrito en inglés según la decisión editorial y los comentarios adjuntos.
Comprueba cada cambio y prepara una carta de respuesta en inglés punto por punto.
Mantén la numeración original. Cita los cambios literalmente e indica dónde están. Si
las líneas varían, usa el título de la sección y las primeras palabras del párrafo.
Enumera en español, en una nota para los autores, los asuntos pendientes y los motivos
de desacuerdo. No atribuyas cambios que no se hicieron.
```

---

Antes del envío, comprueba las cifras clave, las fuentes y los requisitos de la revista. Un texto con citas pendientes sigue siendo un borrador. Las revisiones sistemáticas y los metanálisis requieren métodos específicos de búsqueda, selección y síntesis.

---

[English](../../USAGE.md) · [简体中文](zh-CN.md) · [繁體中文](zh-TW.md) · [日本語](ja.md) · [한국어](ko.md) · **Español** · [Français](fr.md) · [Deutsch](de.md) · [Português (Brasil)](pt-BR.md)
