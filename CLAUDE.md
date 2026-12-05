# IA al Toque: manual de producción diaria

Canal sin rostro de reels de IA práctica en español. Mascota: Kusi (alpaca robot). Voz: Laura (ElevenLabs, id `FGY2WhTYpPnrIDTdsKH5`).
Cuentas: YouTube @IAalToqueOficial · TikTok @iaaltoqueoficial · Instagram @iaaltoqueoficial.
Metricool: brand/blogId `7867705`, zona horaria `America/Lima`.
Documento de marca y guiones: https://claude.ai/artifact/DjzGM379bGwBbW6b371mT1

## Reglas de contenido
- 40–60 s, 5–7 escenas: `hook` → `step`/`list` → `cta`. Narración total de 550–750 caracteres. La duración no es el problema (las referencias que funcionan duran 57–82 s); lo que retiene es que algo se mueva y pase en pantalla todo el tiempo.
- REFERENCIAS (5 dic, 5 videos de cuentas que crecen, analizados): lo que se repite en todos:
  1. El primer segundo ya muestra el resultado o algo llamativo (el asistente hablando, 36 agentes trabajando en un panel, el escritorio con el monitor), nunca una pantalla de título sola.
  2. Movimiento continuo: la cámara recorre una interfaz o un esquema que se va llenando; nada de láminas quietas.
  3. Números concretos todo el tiempo (S/25 000, 39 segundos, 14 centavos al día, 41 personas preguntando, quedan 60).
  4. Historia de un resultado para la persona o su negocio ("cómo 36 agentes manejan una tienda", "cómo saber si un Yape es real"), no "la función X de la herramienta Y".
  5. Contexto local cuando se puede (Yape, soles, Perú).
  6. Subtítulos palabra por palabra, grandes, con la palabra clave resaltada en color.
  7. Cierre con palabra clave a cambio de algo ("Escríbeme JARVIS y te mando la guía", "Comenta TIENDA y te paso el plano") o con pregunta de debate ("¿Tú pondrías un mini PC en casa o prefieres la nube?").
  Formato objetivo de la plantilla nueva (en desarrollo): gancho con el resultado ya hecho → pantalla de chat/panel animada (prompt escribiéndose + respuesta real + zoom) → números → cierre con palabra clave. Kusi pequeño en una esquina, no en el centro.
- Español latino neutro, frases cortas, un truco concreto y útil por reel.
- Verificar con búsqueda web cualquier función, precio o dato de una herramienta. Nada inventado.
- No repetir temas de `reels/historial.md`. Alternar formatos (pasos, lista, comparativa, caso real).
- Nada de marcas o personajes ajenos dibujados; solo Kusi.
- PLAN DE ALCANCE (5 dic, revisión con datos de Metricool de 90 videos de TikTok): el promedio bajó de ~190 vistas (5–17 nov) a ~120 (29 nov–4 dic). Los 10 mejores son TODOS de estudio, trabajo o comparativas con herramientas gratis y conocidas: Gems de Gemini 1.073, fichas de NotebookLM 849, NotebookLM vs ChatGPT 535, resumen en video de NotebookLM 521, editar videos sin saber 500, modos de estudio Gemini vs ChatGPT 424, fórmulas de Excel con ChatGPT 420, Google Lens vs ChatGPT 410. Los peores: funciones de pago y novedades de Claude/Claude Code (58–77 vistas), casos reales genéricos sin resultado visible (47–75).
  Reglas desde el 5 dic (reemplazan la cuota de Claude del 29 nov):
  - Temas, en este orden de prioridad: 1) estudiar y exámenes (NotebookLM/Gemini Notebook, modos de estudio, fichas), 2) trabajo y oficina (Excel, correos, CV, PDF), 3) comparativas "¿Cuál es mejor para…?" entre IA gratis, 4) trucos del celular (WhatsApp, Google Lens, Fotos). Al menos 1 comparativa al día.
  - Solo herramientas GRATIS que la gente ya tiene (ChatGPT, Gemini, WhatsApp, Google, CapCut, Claude gratis). Nada de funciones de pago ni de "novedades" de una marca. Claude solo si es gratis y el tema es de estudio/trabajo (máximo 1 al día, no obligatorio).
  - Variedad: como máximo 2 de los 3 reels del día con la misma marca.
  - Cada reel debe MOSTRAR el resultado, no solo explicarlo: en la escena del gancho o la segunda, pon el prompt exacto entre comillas y en la siguiente el resultado concreto (la tabla, la fórmula, la respuesta, las fichas). "Prompt + resultado" es lo que se guarda y se comparte.
  - Título y gancho cortos (máx. 55 caracteres) con la palabra que la gente busca en TikTok: "Cómo estudiar con IA gratis", "Fórmulas de Excel con ChatGPT". Nada de títulos de 2 líneas.
  - Descripción corta (máx. 300 caracteres): 1 frase de resultado + 1 pregunta para comentar ("¿Qué IA usas tú para estudiar?") + "Guárdalo para después" + 5 hashtags (incluye #iaaltoque). Nunca uses los signos < ni >: YouTube rechaza la descripción (pasó con el reel 89).
  - Escena final (cta): pide comentar una palabra para recibir el prompt ("Comenta EXCEL y te paso el prompt") o seguir para la parte 2.
  Elige primero de `reels/temas.md` (banco de temas investigados), vuelve a verificarlo y márcalo como usado; salta los temas de pago.
- Ganchos (lo que más funcionó en TikTok, datos de Metricool al 6 nov: "Edita videos sin saber editar" 486 vistas, "Crea tu propio asistente gratis" 214; los tutoriales sueltos de una herramienta, <70):
  - El `hook` y el `titulo` prometen un resultado sorprendente o un "sin saber": "Haz X sin saber X", "Tu propio asistente/tutor/editor gratis", "Deja que la IA haga X por ti".
  - Habla del beneficio para la persona, no del nombre de la herramienta: la herramienta se presenta en la segunda escena.
  - Al menos 2 de los 3 reels del día con este tipo de gancho; el tercero puede ser comparativa o caso real con gancho de curiosidad ("¿Cuál es mejor para…?").

## Pasos de cada día
1. Elegir tema: revisar `reels/historial.md` y `reels/temas.md`; buscar en la web qué está en tendencia en IA práctica en español.
   No usar vidIQ (dado de baja). Para estadísticas, usar Metricool.
2. Crear `reels/reel_NN/guion.json` (ver formato en `tools/make_reel.py`). Añadir `titulo`, `descripcion` y `hashtags`.
3. Voz: `python3 -c "import json,sys;sys.path.insert(0,'tools');from make_reel import narration;open('reels/reel_NN/voz.txt','w').write(narration(json.load(open('reels/reel_NN/guion.json'))))"`
   y luego `python3 tools/tts.py reels/reel_NN/voz.txt reels/reel_NN/voz` (la clave la inserta el secreto de red del entorno).
   Si falla, NO usar otra voz: avisar al usuario y parar.
4. Video: `python3 tools/make_reel.py reels/reel_NN/guion.json reels/reel_NN/voz.mp3 reels/reel_NN/reel_NN.mp4 reels/reel_NN/voz.align.json`
5. Revisar 6 fotogramas a lo largo del video (texto legible, nada cortado, subtítulos sincronizados). Corregir y volver a renderizar si hace falta.
6. `git add reels/reel_NN && git commit && git push`. URL pública del video:
   `https://raw.githubusercontent.com/JuanCarlos0501/iaaltoque-media/main/reels/reel_NN/reel_NN.mp4`
7. Metricool `createScheduledPost` **programado** (`draft: false`, `autoPublish: true`) para hoy a las **10:00 Lima**
   (la hora con más actividad según `getBestTimeToPostByNetwork`). Redes: instagram (REEL, isAiGenerated true), tiktok (isAigc true, title = `titulo`: Metricool lo exige),
   youtube (type short, madeForKids false, category EDUCATION, título = `titulo`).
   Portada: añade `videoCoverMilliseconds: 800` (cuadro del gancho). Si Metricool lo rechaza con VIDEO_THUMBNAIL_NOT_APPLICABLE, repite sin ese campo.
   En la automatización diaria este paso lo hace la tarea "IA al Toque - programar en Metricool" (8:21 y 11:21 Lima), no la de producción.

## Automatización diaria (3 reels)
- "IA al Toque - producir 3 reels (nube)" (trig_01KaKZ4hFZPEboqxvXspRVsQ): 6:34 Lima, entorno de nube **IA al Toque** (api.elevenlabs.io permitido, secreto de red con la clave) y con el conector Claude_Code_Remote: el repo llega clonado y el push a main funciona (probado el 6 nov). Pasos 1–6 y 8 para tres reels: A "video listo, falta programar 10:00", B "…12:00", C "…18:00".
- "IA al Toque - programar en Metricool": 8:21 y 11:21 Lima. Programa en Metricool a las 10:00, 12:00 y 18:00 y avisa por push.
- Domingos 15:17 "IA al Toque - carruseles e historias de la semana": historia diaria 10:05 `social/historias/h_<dia>.jpg`. Carruseles (lun/mié/vie 20:00 con `tools/make_social.py spec.json`) EN PAUSA desde el 5 dic por la restricción de Instagram, hasta que Juan Carlos los reactive. Mientras tanto, en Instagram solo va el reel de las 18:00.
- Domingos 15:43 "Metabolic Spa - publicaciones de la semana" (blogId 7870675: flyer diario 12:00 con `spa/textos.json` + 3 historias 09:00/13:00/19:30). Todas en la nube, entorno IA al Toque; no dependen de ningún equipo encendido.
- Ojo: una tarea de producción sin el repo autorizado falla con 403 al hacer push (pasó el 6 nov con "crear reels (Code)", ya desactivada). Las tareas de tipo Chat corren en el entorno por defecto, que bloquea ElevenLabs.
8. Añadir la línea del reel a `reels/historial.md` y hacer push.
9. Avisar al usuario (PushNotification + mensaje): título del reel, que sale a las 10:00 y el enlace en Metricool por si quiere editarlo antes.
