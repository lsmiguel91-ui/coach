# Contexto del proyecto — Coach de Luis Miguel

Estado al **12 de diciembre de 2026**. Este archivo cuenta **qué hay y cómo se llegó aquí**.
Las reglas de trabajo (progresión semanal, lectura de métricas, estructura de datos, formato
de `plan.json`) viven en **CLAUDE.md** y mandan sobre cualquier cosa escrita aquí.
Si cambia una regla, se cambia en CLAUDE.md, no en este archivo.

**Privado:** datos personales e ids en el archivo privado de Drive coach_privado_AAAA-MM-DD.md (carpeta Entrenamiento, el más reciente); leerlo al empezar.

---

## 1. Qué es y dónde vive

App PWA para preparar la prueba física oficial de su institución y registrar cada sesión. La copia viva es
este repositorio; no hay ninguna otra.

| | |
|---|---|
| Repositorio | `lsmiguel91-ui/coach`, rama `main` |
| App publicada | https://lsmiguel91-ui.github.io/coach/ (GitHub Pages, main /root) |
| Datos del atleta | Google Drive, carpeta «Entrenamiento», `plan_entrenamiento_notas.json` (id en el archivo privado; movido desde la raíz el 18-nov, el id no cambió) |
| Datos privados | Google Drive, carpeta «Entrenamiento», `coach_privado_AAAA-MM-DD.md` (el más reciente) |
| Reportes PDF | Google Drive, carpeta «Entrenamiento» → "Reportes coach semanales" (id en el archivo privado) |
| Respaldos | El historial de git de `main` (desde 18-nov-2026 no se crean tags: desde la nube no se pueden subir y él no hace nada en git). Antes: OneDrive `_versiones/COACH/` (archivo histórico, no se edita) |
| Dónde se trabaja | En la PC; la rutina del domingo corre en la nube, en la sesión «Coach (nube)» (ver `CLAUDE.md`, "Dónde se trabaja") |

Archivos del repo: `index.html` (la app completa), `plan.json` (el plan, se descarga al abrir),
`sw.js` (service worker), `CLAUDE.md` (reglas), `CONTEXTO.md` (este archivo),
`tools/reporte_coach.py` (PDF semanal), `tools/semana.py` (ver, copiar y validar semanas).

La URL del Apps Script que sincroniza con Drive **no está en el repo a propósito**: el
repositorio es público y ese endpoint no tiene autenticación. Se pega una vez por dispositivo
dentro de la app y queda en `localStorage`.

## 2. Tarea programada

Desde el 23-nov-2026: **"Coach semanal automático: reporte + semana nueva"** (id en el archivo
privado), **domingos 18:40 hora local**, que corre dentro de la sesión permanente «Coach (nube)» (barra
lateral; ahí aparece cada reporte). Se queda en la nube aunque lo principal sea la PC (decisión del
19-dic-2026: a esa hora la PC suele estar apagada). Lee Drive, evalúa la semana con las reglas de CLAUDE.md, escribe la semana siguiente,
valida y **la publica directo en main** (aprobado por él el 23-nov: ya no se espera "aprobado").
El PDF sale **solo el primer domingo de cada mes** y resume el mes (decisión del 19-dic-2026: no llenar
Drive); los demás domingos el reporte es el resumen en el chat «Coach (nube)». Se sube a «Reportes coach semanales». Si la semana siguiente ya está cargada, no
la toca y solo hace el reporte. Si él quiere cambiar algo, lo pide en la sesión y se corrige.

La rutina anterior, "Coach semanal: reporte + propuesta" (15-nov, 18:55, dejaba la semana en una
rama `propuesta/…` esperando "aprobado"), la creó él y debe quedar **desactivada** para que no
corran las dos. La rama `propuesta/2026-11-23` quedó en GitHub: desde la nube no se pueden borrar
ramas remotas; no estorba.

## 3. Estado actual

**Funcionando al 100%:**

- App publicada y sincronizando con Drive.
- Plan separado en `plan.json`; el service worker no lo cachea. Versión interna **v15**; él ve «App actualizada 12-dic-2026» (se ve junto al
  estado de sincronización; `APP_VERSION` en index.html y `VERSION` en sw.js van siempre iguales).
- **v12–v15 (12-dic):** fuerza (pecho, abd, piernas) sin FC: rdy, sue, rod, rpe; intervalos sin FC promedio, cadencia ni potencia (solo FC máx, distancia, rdy, sue, rod, rpe); días de descanso muestran rdy, sue y rod para registrar la rodilla todos los días; **aviso de nivel ganado** al guardar la sesión, calculado con el campo `nivel` del plan (regla 12b), con confirmación por la rodilla del día siguiente; `semana.py validar` revisa `nivel` y avisa si no coincide con el primer tip.
- **Enlace «¿Cómo estuvo tu día? →»** (v11, 29-nov): en el día de hoy, con la sesión completada, en
  descanso o desde las 19:00, abre el registro de 10 segundos de la app Diario.
- **Sincronización segura entre dispositivos** (v7 y v8, 15-nov): antes de subir, la app lee
  Drive y combina **campo por campo** con la hora de edición de cada uno (`t`); en datos viejos
  sin `t`, un vacío nunca pisa un valor lleno. Al escribir se guarda solo el campo tocado. No se
  puede editar hasta la primera lectura de Drive (máx. 20 s). Lo que no sube queda pendiente
  (`coach_pend`) y se reintenta solo; aviso rojo si el equipo no está conectado o tiene cambios
  sin subir; el estado distingue "sin conexión" de "Drive respondió error" y muestra la última
  sincronización buena.
- **Auditoría del 15-nov (C1–C8, v8):** además de lo anterior, Progreso grafica solo los tests
  (y el intento único de plancha), sin huecos de semanas; el PDF muestra rodilla con decimal, no
  dibuja carreras sin pulso como 0, ajusta el eje de sueño y acepta semanas incompletas; la app
  vuelve sola al día de hoy, se recarga sola con una versión nueva si no estás escribiendo y
  un plan.json con errores ya no la tumba.
- Recuadro "⌚ Reloj" en cada sesión, con la actividad del reloj y qué alertas usar.
- **Campos de métricas por tipo de día** (desde 4-nov): en pecho y abdomen no aparecen
  cadencia, distancia ni rodilla; en piernas vuelve rodilla; en intervalos y ritmo se agregó
  potencia media de series.
- **Registro por ejercicio** (desde 4-nov): cada ejercicio de fuerza muestra una casilla por
  serie prellenada con lo planificado, casilla de kg donde aplica, y botón "tal cual". Los
  tests van sin prellenar, con la meta como pista. Se guarda en `dias[fecha].e`.
- **Enfoque trote y abdominales (27-dic):** aprobado el 27-dic; desde la semana del 4-ene-2027 rige la regla 6d (sábado «fondo + abdomen corto», escalera de abdominales de 45/60/90 s los viernes, aceleraciones a 13,6 los lunes). Ya en la semana del 28-dic: test de abdominales a 20 cada 30 s y menos push-ups después de los tests.
- **Progreso → Carrera (21-dic):** velocidad por semana de intervalos, ritmo y contrarreloj (con líneas de aprobar 13.6 y meta 14) y pulso promedio de trote y fondo (líneas 145 y 150). Solo sesiones marcadas completas; la contrarreloj se convierte a km/h con su tiempo.
- **Gráficos de Progreso** alimentados con lo registrado, combinados con el histórico fijo
  hasta la semana del 12-18 oct.
- **Las semanas se nombran por fechas** ("2–8 nov"), nunca por número correlativo.

**Reloj Forerunner 265 configurado:** pantalla de Cinta 1 con Tiempo/Distancia/FC/Cadencia y
pantalla 2 con FC media/Cadencia media/Distancia/Tiempo; en Fuerza, Cronómetro de serie/
Repeticiones/FC/Tiempo con series automáticas desactivadas. **Pausa automática desactivada**
desde el 3-nov. Cardio no se usa.

## 4. Decisiones tomadas (no revertir)

0. **Prueba física objetivo: junio 2027** (decisión del 12-dic-2026; fecha meta de la ruta de velocidad, regla 12c).
1. **El examen 2026 no se rinde.** Entrena con intensidad moderada-alta, sin fecha límite,
   solo de madrugada (horario exacto en el archivo privado).
2. **Estructura semanal fija:** lunes trote · martes intervalos · miércoles pecho + abdomen
   con tests · jueves ritmo · viernes piernas que protegen la rodilla + abdominales de
   velocidad · sábado fondo + pecho corto · domingo descanso.
3. El plan se aplica **solo** cada domingo; él confirma o ajusta después.
4. Los entregables de las tareas programadas van a **Google Drive, nunca a carpetas de la PC**:
   la computadora puede estar apagada cuando la tarea corre.
5. **Netlify ya no se usa.** GitHub es la copia viva.
6. Alertas en Cinta: FC alta 150 solo en trote y fondo; cadencia baja 160 siempre activa;
   cadencia alta desactivada.
7. **Los tests del miércoles van al inicio, en fresco** (aprobado el 8-nov, aplicado desde el
   11-nov): activación corta, abdominales militares, 3 min de descanso, AMRAP de push-ups, y
   después el pecho. Antes iban al final y el número salía castigado por el cansancio.
   **Ojo con la comparación:** los tests desde el 11-nov no son comparables con los anteriores.
   El salto de esa semana no es mejora real; la línea base limpia empieza ahí. Está escrito como
   regla 6b y 6c en CLAUDE.md.

## 5. Problemas resueltos (no reinventar)

- La tarea programada vieja terminaba en 5 s porque seguía atada a una carpeta de OneDrive.
  Se creó una nueva sin carpeta; la vieja quedó desactivada.
- Push a GitHub rechazado → él agregó el repo `coach` a la app de Claude en GitHub
  (Settings → Installations).
- GitHub Pages se activa a mano en Settings → Pages (main, /root); el proxy no lo permite por API.
- Los emojis en el PDF no los dibuja la fuente: se eliminaron de los textos.
- LAP en Cinta solo marca vueltas, no pausa. La pantalla de descanso existe solo en Fuerza.
- Readiness se toma de "Predisposición para entrenar", no de la puntuación de sueño.
- FC máx no va en la pantalla de datos del reloj: se lee en el resumen al terminar.
- **El reloj no puede escribirse desde aquí.** El conector de Drive lee contenido y edita
  metadatos, pero no sobrescribe el contenido de un archivo existente: las correcciones al
  JSON de datos las hace él en la app, que además es la fuente y sobrescribiría cualquier
  edición hecha por debajo.
- Garmin no tiene "hollow body hold" en su catálogo y no permite crear nombres propios. Lo
  más cercano es "Hollow rock", en la categoría Abdominales. Da igual: el dato que cuenta ya
  queda en la app.

- **Datos del celular que no llegaban a Drive (15-nov):** el lunes 9-nov quedó en Drive sin
  nota, cadencia ni "completada", y la PC (Edge) no tenía configurada la URL del Apps Script.
  Causas: cada guardado reemplazaba el archivo completo, los fallos de subida eran silenciosos
  y lo local más nuevo no se volvía a subir. Corregido en v7.

## 6. Semana 2–8 nov — conclusiones

Las cifras de esa semana (FC, sueño, readiness, potencia, tests) están en el archivo privado de
Drive. Aquí solo lo que entra en la progresión:

- **Lunes 2, trote:** FC prom sobre el tope de los días suaves → **no sube velocidad**.
  Enfriamiento corto.
- **Martes 3, intervalos:** 5 series completas con RPE ≤8 → **puede avanzar**. (Creyó haber
  hecho 6: un intervalo de Garmin de 5.7 s es un LAP pulsado dos veces.)
- **Miércoles 4, pecho y abdomen:** ejercicios registrados pero **sin ninguna métrica**.
  Abdominales con pausas (no es un test limpio); push-ups por debajo del mínimo de aprobar.
- **Jueves 5, ritmo:** RPE sobre el tope de 8 → **se mantiene**.
- **Viernes 6, piernas:** RPE muy bajo y superó todo lo planificado → **esa sesión está corta,
  hay que subirla**.
- **Sábado 7, fondo + pecho corto:** FC justo sobre el tope; molestia inicial de rodilla yendo
  muy lento y con mala cadencia, que se fue después.
- **Rodilla en la semana:** la mejor racha registrada.

## 7. Pendientes

1. **Domingo 13-dic, 18:40:** primera corrida de la rutina con la regla 12b (tip «Para subir de nivel» + campo `nivel`). El parte semanal de la oficina (19:30) revisa que la semana 14–20 dic los traiga. **Intervalos del 15-dic: 5×400 m a 12,7 km/h** (regla 12c: el 8-dic completó las 5 series a 12,5 con RPE 6,5 y rodilla 1), con tip «Para subir de nivel» y `nivel` coherentes (la semana del 21-dic es descarga: 4×400 m a 12,7; si el 15-dic cumple, el 28-dic pasa a 12,9). Si hay un registro posterior que lo contradiga, manda el dato. Ritmo del 17-dic según la regla 4 (el 10-dic: 2×1 km a 12,2 con RPE 7 → 12,4); cuando el ritmo llegue a la velocidad de las series, alargar el bloque en vez de subir. La rutina llena `ultima_descarga` cuando toque.
2. **Calibración de la cinta:** ya calibra antes de guardar y el total es confiable, pero el ritmo por intervalo que muestra Garmin sigue subestimando. Las series se miden por tiempo × velocidad de banda.
3. Recordatorios vivos para él: completar los 5 min de enfriamiento y dormir 6 h o más (regla 8).

Cerrados el 12-dic: gripe del 10–15 nov y semana de retorno; primera corrida de la rutina (15-nov); línea base de tests (25-nov: 54 abd., 45 push-ups); Strava cancelado (confirmado por él el 12-dic): no se usa como fuente.

## 7b. Apps Script de Drive (18-nov-2026, solo contexto)

El Apps Script «Ejercicio fisico Script» tenía un reporte que llamaba a la API de Anthropic; esa
clave ya fue eliminada. El 18-nov él lo reemplazó con `Coach_GAS_limpio.txt` (carpeta
«Entrenamiento» en Drive), que solo lee y guarda los datos y abre el archivo por id, así que
moverlo de carpeta no lo afecta. La app (`index.html`) no usa la API
de Anthropic: no hay nada que tocar en ella por esto.

## 7c. Historial de git reescrito (18-nov-2026)

Se reescribió todo el historial de `main` para quitar datos personales e ids (los mismos que
pasaron al archivo privado de Drive). Todos los commits cambiaron de identificador; el tag `v8`
viejo (historial anterior) ya se borró en GitHub y queda solo `v9`, el último tag: desde ahí
no se crean más. Respaldo completo del historial anterior: bundle de git en
Drive, carpeta «Entrenamiento». Si alguna copia local (PC) es anterior al 18-nov, no hacer
`git pull`: volver a clonar.

## 8. Cómo trabajar con él

Respuestas cortas y precisas, sin preámbulo. Preguntar antes de diseñar o ejecutar cambios.
En cambios técnicos, decir qué cambió y por qué, sin mostrar código ni salidas de terminal; si
algo falla, el problema en una línea. Señalarle los problemas que se detecten aunque no sean lo
que se estaba conversando. Si falta un acceso, decirlo claro desde el inicio. No es experto en
métricas: explicar simple.

**Al tocar `index.html` hay que subir `VERSION` en `sw.js`** (v6, v7…) o el teléfono se queda
con la versión vieja en caché.
