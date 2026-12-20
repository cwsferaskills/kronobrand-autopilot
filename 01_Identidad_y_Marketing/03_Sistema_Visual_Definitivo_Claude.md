# KronoBrand · Sistema Visual Definitivo v2.0 (@kronobrand)

**Estado de insumos.** Recibí y analicé `avatar_3d_kronobrand.jpg`, `logo_kronobrand.jpg`, `banner_youtube_kronobrand.jpg` y `logo_kronobrand.svg`. **No recibí** `KronoBrand_Contexto_Maestro_para_Claude.md` ni `personaje_25d_5_vistas_kronobrand.jpg`. Por eso: (a) las reglas de este documento salen de lo que describes en tu mensaje (paleta, zona segura, umbrales QA, Escudo Inauthentic Content); (b) no audito la hoja 2.5D actual, solo defino su especificación y prompts a partir de las anclas del avatar. Si me envías esos dos archivos, ajusto la auditoría y el calendario de rotación.

---

## ENTREGABLE 1 · Auditoría, color y tipografía

### 1.1 Auditoría visual (crítica honesta)

Mediciones reales sobre los archivos (luma Rec.601; umbral QA: ≥245 en ≤45% de píxeles, ≤12 en ≤96%):

| Archivo | Tamaño | Luma media | % píxeles ≥245 | % píxeles ≤12 | Veredicto QA |
|---|---|---|---|---|---|
| logo_kronobrand.jpg | 1024×1024 | 20.6 | 0.94% | 0.48% | Pasa con margen |
| avatar_3d_kronobrand.jpg | 1024×1024 | 51.7 | 0.00% | 0.50% | Pasa con margen |
| banner_youtube_kronobrand.jpg | 2560×1440 | 25.6 | 0.82% | 0.49% | Pasa con margen |

El fondo base de las tres piezas mide aproximadamente `#0A101E` (luma ≈15): está pegado al piso del umbral de frame negro (12). Mantén el piso del vignette en `#09101C` (luma 15.3) y nunca más oscuro.

**logo_kronobrand.jpg**
- *Conservar:* fondo obsidiana limpio, paleta ámbar + cian + blanco, claridad geométrica del wordmark.
- *Mejorar:* (1) el símbolo es una **brújula**, no un cronógrafo con monograma KB; contradice el nombre "Krono" y el concepto de línea de tiempo. (2) El emblema de la banner es otro (reloj con estrella dorada): hay **dos logos distintos** en circulación. (3) El símbolo ocupa ~25% del lienzo y el wordmark ~50% del ancho: a 150 px de marca de agua el texto es ilegible. (4) El único acento de la K es un tajo ámbar diminuto que desaparece en móvil. (5) El SVG actual tampoco coincide con el JPG (anillo con estrella, no brújula).

**avatar_3d_kronobrand.jpg**
- *Conservar:* estilo 3D amable tipo animación, mirada directa, sonrisa de confianza, pin KB en la solapa izquierda del personaje (derecha del espectador), traje azul marino, camisa blanca, corbata azul marino.
- *Mejorar:* (1) **el traje (≈`#242C3D`) y el fondo (≈`#101823`) tienen contraste 1.28:1**: la silueta se funde; hace falta luz de borde (rim light) cian y un fondo ligeramente más claro detrás de los hombros. (2) El pin mide ~36 px de 1024 y su "KB" oscuro sobre dorado (≈`#CAA065`) es ilegible por debajo de 400 px; subirlo a ~60 px con relieve y texto más grueso. (3) Iluminación frontal plana: el rostro se ve más "simpático" que "autoridad documental". Para documentales, la expresión base debe ser más segura/ejecutiva. (4) Falta una versión recortada sin fondo (alfa) para miniaturas.

**banner_youtube_kronobrand.jpg**
- *Conservar:* composición central, wordmark blanco ExtraBold, taglines en ámbar y cian, íconos de línea (reloj, auto, avión, yate, zapatilla) como textura de fondo.
- *Mejorar:* (1) **el retrato es fotorrealista**, no el avatar 3D estilizado: rompe la coherencia de identidad (el sistema depende de "mismo rostro estilizado"). (2) La zona segura móvil (1546×423) está en x 507–2053, y 509–932: la **coronilla del cabello queda en y≈495, ~15 px fuera**, y el hombro izquierdo se corta. (3) Los taglines miden ~26 px de alto: en móvil se muestran a ~6 px, ilegibles. Subir a 44 px y partir en 2 líneas. (4) El emblema del banner (reloj con estrella) no coincide con el logo.

**logo_kronobrand.svg (actual)**
- Wordmark en `<text>` sin trazar: depende de que Montserrat esté instalada en el runner de GitHub Actions; si no, cae a Helvetica/Arial. Corregido en la nueva versión (monograma 100% trazos; wordmark con fallback `DejaVu Sans`/`Liberation Sans` y `apt install fonts-montserrat fonts-inter`).

### 1.2 Sistema Cromático Maestro

| Token | HEX | Luma | Uso permitido |
|---|---|---|---|
| Obsidiana | #0B1120 | 16.9 | Fondo base, superficies profundas, trazo de texto |
| Pergamino | #F4EFE6 | 239.5 | Texto principal sobre oscuro; fondo de Archivo Pergamino |
| Ámbar Crono | #F59E0B | 167.3 | Acento primario, año, aguja cronográfica, palabra clave |
| Cian Blueprint | #06B6D4 | 132.8 | Líneas técnicas, rejilla, rim light, datos |
| Rojo Revelación | #EF4444 | 119.1 | Revelación, alerta, clímax (máx. 1 elemento por escena) |

Tokens de apoyo: **Obsidiana 2 (superficie)** `#111A2E`, **Vignette mínimo** `#09101C`, **Pergamino sombra** `#E8DFCF`, **Tinta pergamino** `#2B2118`, **Ámbar tinta (texto sobre pergamino)** `#9F4506`, **Cian tinta (sobre pergamino)** `#0E7490`, **Sello rojo (pergamino)** `#B91C1C`, **Pizarra texto secundario** `#CBD5E1`, **Pizarra atenuado** `#94A3B8`, **Dorado pin** `#D9A93A`.

**Prohibido:** ámbar o cian como texto sobre pergamino (contraste 1.88:1 y 2.12:1; usar sus versiones "tinta"); blanco puro `#FFFFFF` o `#000000` en áreas ≥2% del frame; rojo como fondo ≥10% del frame; más de un acento dominante por escena; degradados que terminen bajo luma 14 o sobre luma 244; texto sobre fondos con contraste <4.5:1.

Contrastes calculados (WCAG 2.1):

| Par | Ratio | Nivel |
|---|---|---|
| Pergamino sobre Obsidiana | 16.44:1 | AAA |
| Ámbar sobre Obsidiana | 8.77:1 | AAA |
| Cian sobre Obsidiana | 7.76:1 | AAA |
| Rojo Revelación sobre Obsidiana | 5.0:1 | AA |
| Tinta pergamino sobre Pergamino | 13.75:1 | AAA |
| Ámbar tinta sobre Pergamino | 5.51:1 | AA |
| Cian tinta sobre Pergamino | 4.68:1 | AA |
| Ámbar sobre Pergamino (PROHIBIDO) | 1.88:1 | NO CUMPLE (prohibido) |
| Cian sobre Pergamino (PROHIBIDO) | 2.12:1 | NO CUMPLE (prohibido) |
| Rojo sobre Pergamino (solo gráfico) | 3.29:1 | AA-large/UI |
| Traje avatar vs. fondo avatar | 1.28:1 | NO CUMPLE |

**5 sub-paletas rotativas** (todos los fondos y superficies planas están entre luma 14 y 244, por lo que ninguno cuenta como píxel quemado ≥245 ni como frame negro ≤12):

| Sub-paleta | Hora / luz | Fondo | Superficie | Tinta | Acento 1 | Acento 2 | Ink/bg | Acento/bg | Sector sugerido |
|---|---|---|---|---|---|---|---|---|---|
| Amanecer Ámbar | 05:30–07:30 · Rasante cálida desde abajo-izquierda, 3200 K, horizonte ámbar suave | #1A1209 | #2A1C0F | #F4EFE6 | #F59E0B | #06B6D4 | 16.16:1 | 8.62:1 | Origen y fundación (talleres, garajes, primeras fábricas) |
| Estudio Blueprint Diurno | 10:00–15:00 · Cenital neutra-fría, 5600 K, rejilla técnica cian al 18% | #0F2D44 | #15405E | #F4EFE6 | #06B6D4 | #F59E0B | 12.4:1 | 5.85:1 | Ingeniería, tecnología, automoción, aviación |
| Atardecer Portuario | 18:00–19:30 · Contraluz naranja con borde (rim) cian, 3000 K | #1B2340 | #2B2F55 | #F4EFE6 | #F59E0B | #EF4444 | 13.47:1 | 7.18:1 | Logística, moda, comercio global, naval |
| Bóveda Obsidiana | Noche · Foco superior dramático, alto contraste, vignette nunca bajo luma 14 | #0B1120 | #111A2E | #F4EFE6 | #F59E0B | #EF4444 | 16.44:1 | 8.77:1 | Finanzas, lujo, crisis, clímax y revelación |
| Archivo Pergamino | Día (archivo) · Cálida difusa tipo mesa de archivo, 4500 K, sombra suave abajo-derecha | #F4EFE6 | #E8DFCF | #2B2118 | #9F4506 | #0E7490 | 13.75:1 | 5.51:1 | Patentes, mapas, historia, documentos |

Reglas QA por frame: highlights (luma ≥245) <8% del área en práctica (el límite duro es 45%); sombras (luma ≤12) <20% en práctica (límite duro 96%); el primer y último frame comparten paleta; nunca mezclar dos sub-paletas en la misma escena.

### 1.3 Jerarquía tipográfica (open-source, Ubuntu)

Instalación en el runner: `sudo apt-get install -y fonts-montserrat fonts-inter fonts-jetbrains-mono fonts-oswald` (si algún paquete no existe en la imagen, descargar el TTF de Google Fonts al repo en `assets/fonts/` y apuntar Pillow a esa ruta; los fallbacks son DejaVu Sans / Liberation Sans).

**short_1080x1920** · zona segura de texto: x 60–910, y 220–1480

| Rol | Fuente / peso | Tamaño (px) | Interlineado | Tracking | Regla | Contorno / sombra |
|---|---|---|---|---|---|---|
| Hook / título de apertura | Montserrat ExtraBold 800 | 88 | 1.04 | -0.01em | MAYÚSCULAS, máx. 2 líneas × 13 caracteres | trazo 8 px #0B1120 + sombra 0 6 16 rgba(0,0,0,.55) |
| Placa de época (año) | Oswald Bold 700 | 140 | 1.0 | 0.02em | tabulares, 1 año o rango | relleno ámbar sobre placa obsidiana, borde 4 px |
| Subtítulo cinético | Inter SemiBold 600 | 60 | 1.18 | 0 | máx. 3 líneas × 14–19 car. (según layout), palabra clave 72 px ámbar | trazo 6 px #0B1120 + sombra 0 4 12 rgba(0,0,0,.6) |
| Dato in-world (fecha, cifra, sello) | JetBrains Mono Bold 700 | 38 | 1.25 | 0.04em | mayúsculas, 1 dato por placa | sin trazo; sobre placa con contraste ≥7:1 |
| Barra cronográfica (etiquetas) | JetBrains Mono Bold 700 | 30 | 1.2 | 0.06em | solo año inicial y final | sombra suave 0 2 6 |
| Marca de agua | SVG (sin fuente) | 150 | - | - | 150×150 px, opacidad 0.55 | esquina superior derecha, dentro de la zona segura |

**doc_1920x1080** · zona segura de texto: x 96–1824, y 54–1026

| Rol | Fuente / peso | Tamaño (px) | Interlineado | Tracking | Regla | Contorno / sombra |
|---|---|---|---|---|---|---|
| Título de capítulo | Montserrat ExtraBold 800 | 120 | 1.05 | -0.01em | máx. 2 líneas | trazo 6 px #0B1120 |
| Tercio inferior (nombre del tema) | Oswald Bold 700 | 72 | 1.05 | 0.02em | 1 línea | placa obsidiana 90% + filete ámbar 6 px |
| Subtítulo | Inter SemiBold 600 | 48 | 1.2 | 0 | máx. 2 líneas × 42 car., fondo caja #0B1120 al 70% opcional | trazo 4 px #0B1120 |
| Dato in-world | JetBrains Mono Bold 700 | 30 | 1.25 | 0.04em | mínimo permitido 30 px | sobre placa con contraste ≥7:1 |

**thumb_1280x720** · zona segura de texto: x 40–1240, y 40–680

| Rol | Fuente / peso | Tamaño (px) | Interlineado | Tracking | Regla | Contorno / sombra |
|---|---|---|---|---|---|---|
| Palabras gancho (máx. 3) | Montserrat ExtraBold 800 / Oswald Bold 700 | 128 | 0.98 | -0.01em | MAYÚSCULAS, 2 líneas × 12 car. máx. | trazo exterior 12 px #0B1120 + interior 0 |
| Fecha ancla | JetBrains Mono Bold 700 | 56 | 1.1 | 0.04em | 1 sola fecha | placa obsidiana + texto ámbar (≥8:1) |
| Marca (KB) | SVG | 96 | - | - | esquina inferior izquierda | opacidad 0.9 |

Todo texto sobre imagen lleva trazo obsidiana o placa con contraste ≥7:1 (AAA) para tamaños <24 px equivalentes y ≥4.5:1 (AA) mínimo en cualquier caso. Los subtítulos cinéticos animan por palabra (entrada 6 frames, sin rebote) y la palabra clave cambia a ámbar y 72 px.

---

## ENTREGABLE 2 · Dirección artística e Identidad Dual

Colores medidos del avatar actual (para fijar las anclas): piel ≈ `#D6A083` (luz) / `#976247` (sombra), cabello ≈ `#211913`, traje ≈ `#242C3D`, camisa ≈ `#E5E4E0`, corbata ≈ `#252F46`, pin ≈ `#CAA065`.

**Anclas obligatorias de ambos personajes:** mismo rostro estilizado, cabello corto oscuro, traje azul marino, camisa blanca, corbata azul marino y pin circular dorado KB en la solapa izquierda del personaje.

### 2.1 Avatar 3D Principal · prompts maestros (inglés)

**A. Retrato maestro (1:1, 2048×2048, también base de la foto de perfil 800×800+)**
```
Stylized 3D animated-film character portrait of the same man as the reference image (identity lock: same face shape, eyes, nose, eyebrows, smile lines), head and shoulders, centered, eyes at 40% of frame height. same stylized face, short dark hair, navy blue suit, white shirt, navy blue tie, small circular gold "KB" pin on the LEFT lapel (viewer's right). Pin is clearly legible: raised gold disc, bold dark "KB" letters, about 6% of image width. Confident, executive, approachable expression, slight smile, direct eye contact. Soft cinematic key light from upper-left (5600K), cyan rim light (#06B6D4) from the right back edge separating the navy suit from the background, subtle amber fill (#F59E0B) from lower-left. Background: deep obsidian blue #0B1120 with soft radial lift to #14213A behind the shoulders (never pure black, no pixel below luma 14). Camera: 85mm portrait lens, f/2.8, shallow depth of field, subtle subsurface skin scattering, fine fabric texture. Premium Pixar-like finish, clean edges, no noise. --ar 1:1 --style raw
Negative prompt: no text, no watermark, no extra logos, no glasses, no beard, no facial hair change, no different hairstyle, no red tie, no pin on the right lapel, no distorted hands, no blown highlights, no pure black background, no oversaturation
```
**B. Tres expresiones para miniaturas 16:9 (1920×1080; recorte alfa o fondo #0B1120)** — usar el prompt A y sustituir solo el bloque de expresión; cámara 70mm, torso hasta el pecho (el pin debe verse), rostro ≥55% de la altura del frame, rim light cian reforzado.
- *Seguro / ejecutivo:* `calm confident expression, chin slightly raised, closed-lip smile, one eyebrow neutral, arms relaxed, steady gaze into camera`
- *Asombro / revelación:* `wide-eyed amazed expression, eyebrows raised high, mouth slightly open, one hand rising into frame palm-up as if revealing something off-camera, warm amber light spilling from the hand side, red accent (#EF4444) kicker light behind`
- *Análisis / intriga:* `focused investigative expression, one eyebrow raised, slight smirk, head tilted 8 degrees, eyes looking sideways toward an object off-frame, cool cyan blueprint glow from the side`
Parámetros: `--ar 16:9`, generar 4 variantes y elegir la que conserve mejor el rostro; validar luma (≥245 <8% del área; ≤12 <20%).

### 2.2 Alter Ego Narrador 2.5D · hoja de 5 vistas

**Especificación de la hoja:** lienzo 5120×1536 px (5 celdas de 1024×1536), fondo plano `#F4EFE6` (luma 238, sin degradado, sin sombra proyectada, para recorte alfa limpio), personaje de cuerpo entero con 8% de margen interior, misma altura de cabeza en las 5 vistas, línea de suelo común en y=1440.
- **Trazo:** contorno `#141B2B` de 6 px (0.4% del alto) exterior y 3 px interior, terminaciones redondeadas, sin variación de grosor aleatoria.
- **Cel-shading 2.5D:** 3 tonos por material (base / sombra / luz), luz principal arriba-izquierda, sombra proyectada al interior del personaje, cero degradados suaves, 1 línea de brillo en pelo y zapatos.
- **Paleta fija:** piel `#D6A083` / sombra `#B97B5C` / luz `#EBC2A6`; cabello `#211913` / `#120D0A` / `#3A2D24`; traje marino `#1F3A6B` / `#162A4F` / `#2F5190` (más saturado que el avatar 3D para separarlo del fondo obsidiana); camisa `#F1F3F7` / `#C9D0DC` (luma ≤243); corbata `#1B2B52` / `#121C38`; pin `#D9A93A` con "KB" `#3A2A06`; zapatos `#141B2B`.

**Prompt maestro de la hoja:**
```
Character turnaround sheet, 5 views side by side in one row on a flat solid #F4EFE6 background: (1) frontal, (2) three-quarter, (3) side profile walking mid-stride, (4) back view, (5) reveal pose with right arm extended presenting an off-screen object. Same character in every view: same stylized face, short dark hair, navy blue suit, white shirt, navy blue tie, small circular gold "KB" pin on the LEFT lapel (viewer's right). 2.5D flat cel-shaded illustration with slight volume, uniform 6px dark navy (#141B2B) outline, three-tone shading (base, shadow, highlight), light from upper left, no gradients, no cast shadows on the background, full body, same head height and ground line in all views, simplified hands, friendly confident proportions slightly stylized (head 1/6 of body height). Palette: skin #D6A083, hair #211913, suit #1F3A6B, shirt #F1F3F7, tie #1B2B52, gold pin #D9A93A. Clean vector-like edges ready for alpha cutout. --ar 10:3
Negative prompt: no text, no watermark, no extra logos, no glasses, no beard, no facial hair change, no different hairstyle, no red tie, no pin on the right lapel, no distorted hands, no blown highlights, no pure black background, no oversaturation, no background texture, no floor shadow, no perspective distortion, no different outfit between views
```
**Prompt para nuevas poses/props (reutilizable):** `Same character as the reference sheet (same stylized face, short dark hair, navy blue suit, white shirt, navy blue tie, small circular gold "KB" pin on the LEFT lapel (viewer's right)), [POSE: ...], holding [PROP: ...], flat #F4EFE6 background, 2.5D cel shading, 6px #141B2B outline, three-tone shading, light from upper left, full body, ground line at 94% of frame height, no cast shadow --ar 2:3`

**Matriz de uso de las 5 vistas por beat narrativo**

| Beat | Vista primaria | Vista alternativa | Función | Entrada / animación | Posición (layout) |
|---|---|---|---|---|---|
| 01 Gancho (0–3 s) | frontal | tres_cuartos | Contacto visual y promesa del gancho | Pop-in 6 fotogramas, sin rebote | Zona narrador del layout |
| 02 Contexto | tres_cuartos | perfil_caminata | Explica y señala la zona de prop | Giro de frontal a 3/4 en 8 fotogramas | Zona narrador, mira al prop |
| 03 Obstáculo / Giro | espalda | perfil_caminata | Enfrenta el obstáculo o camina hacia el giro | Caminata en bucle de 8 fotogramas, desplazamiento ≤120 px | Dentro de la zona narrador; nunca fuera de la zona segura |
| 04 Payoff / Bucle | revelacion | frontal | Entrega el payoff; el último fotograma regresa a frontal | Brazo extendido 10 fotogramas y retorno a frontal | Zona narrador; el cierre iguala el primer fotograma |

Reglas de consistencia: no combinar más de 2 vistas por beat; nunca espejar horizontalmente (el pin debe quedar siempre en la solapa izquierda del personaje); escala fija por layout (alto del narrador = alto de su zona); sombras 2.5D siempre desde arriba-izquierda; el avatar 3D y el alter ego nunca aparecen a la vez en tamaño grande (el 3D va en medalla de 120×120).

### 2.3 Banner YouTube 2560×1440

| Elemento | Caja (x0, y0, x1, y1) | Regla |
|---|---|---|
| Zona segura móvil (centro) | (507, 509, 2053, 932) | 1546×423: todo lo esencial dentro |
| Zona segura escritorio/tablet | (0, 509, 2560, 932) | 2560×423 |
| Avatar 3D (busto) | (560, 509, 900, 1100) | Coronilla en y≥545, rostro y pin dentro de y≤932; el pecho puede extenderse para TV |
| Emblema cronógrafo | (980, 590, 1160, 770) | Mismo símbolo del logo SVG |
| Wordmark KRONOBRAND | (1200, 600, 2040, 740) | Montserrat ExtraBold ≈150 px, pergamino con K y B en ámbar |
| Taglines | (1200, 770, 2053, 900) | Línea 1 EN 44 px ámbar; línea 2 ES 36 px cian |
| Íconos de línea decorativos | solo x<507 o x>2053 | Opacidad 0.16, trazo 3 px cian |

Fondo: obsidiana `#0B1120` con halo cian `#06B6D4` al 14% detrás del avatar y vignette que no baje de `#09101C`. El retrato debe ser el **avatar 3D** (no fotografía) para mantener la identidad.

### 2.4 Composición del Avatar 3D en otras piezas

- **Foto de perfil (800×800 mínimo, exportar 1600):** recorte circular; ojos al 40% de altura; rostro ocupa 55% del ancho; la corbata y el pin pueden quedar fuera del círculo, por eso se usa la medalla KB como alternativa en tamaños pequeños.
- **Miniatura documental 1280×720:** `tercios x=427/853, y=240/480; objeto en la intersección derecha; rostro ≥45% de la altura; ≤3 palabras; 1 fecha`. Cajas: avatar (20, 60, 560, 720), objeto ancla (700, 290, 1160, 640), palabras (560, 30, 1240, 270), fecha (700, 650, 1160, 710), marca KB (40, 610, 136, 706).
- **Sello circular intro/cierre (1080×1080 transparente; centro en 540, 960 dentro del Short):** diámetro 520 px, aro ámbar 14 px, 60 marcas de minutero cian, busto del avatar recortado dentro, "KB" 64 px en la parte inferior; el aro gira 360° en exactamente la duración del sello para que el bucle sea perfecto.

### 2.5 SVG vectoriales

Entregados como archivos: `assets/logo_kronobrand.svg` (cronógrafo con monograma KB, 1000×1000) y `assets/watermark_150x150.svg` (solo símbolo, sin fuentes, opacidad 0.55 desde el pipeline). El código completo está al final del documento (apéndice A).

---

## ENTREGABLE 3 · 5 layouts rotativos (1080×1920)

Zona segura: x 60–910, y 220–1480. Todas las cajas están dentro, y la herramienta de validación confirmó que **no se solapan**. Coordenadas `(x0, y0, x1, y1)`:

| Layout | Nombre | Componente | Coordenadas | Tamaño |
|---|---|---|---|---|
| A | Blueprint Cutaway Vertical | placa_epoca | (60, 220, 410, 320) | 350×100 |
| A | Blueprint Cutaway Vertical | medalla_avatar | (790, 220, 910, 340) | 120×120 |
| A | Blueprint Cutaway Vertical | prop_3d | (60, 360, 910, 940) | 850×580 |
| A | Blueprint Cutaway Vertical | narrador_25d | (60, 970, 380, 1480) | 320×510 |
| A | Blueprint Cutaway Vertical | subtitulos_cineticos | (410, 990, 910, 1340) | 500×350 |
| A | Blueprint Cutaway Vertical | barra_cronografica | (410, 1400, 910, 1460) | 500×60 |
| B | Split Cronológico Antes/Después | placa_epoca | (60, 220, 760, 320) | 700×100 |
| B | Split Cronológico Antes/Después | medalla_avatar | (790, 220, 910, 340) | 120×120 |
| B | Split Cronológico Antes/Después | prop_3d_antes | (60, 360, 910, 720) | 850×360 |
| B | Split Cronológico Antes/Después | barra_cronografica | (60, 740, 910, 800) | 850×60 |
| B | Split Cronológico Antes/Después | prop_3d_hoy | (60, 820, 910, 1180) | 850×360 |
| B | Split Cronológico Antes/Después | subtitulos_cineticos | (60, 1210, 690, 1430) | 630×220 |
| B | Split Cronológico Antes/Después | narrador_25d | (710, 1210, 910, 1480) | 200×270 |
| C | Mesa de Evidencia / Objeto Ancla | placa_epoca | (60, 220, 380, 320) | 320×100 |
| C | Mesa de Evidencia / Objeto Ancla | prop_3d | (60, 340, 910, 1040) | 850×700 |
| C | Mesa de Evidencia / Objeto Ancla | narrador_25d | (60, 1070, 330, 1480) | 270×410 |
| C | Mesa de Evidencia / Objeto Ancla | subtitulos_cineticos | (350, 1070, 910, 1330) | 560×260 |
| C | Mesa de Evidencia / Objeto Ancla | barra_cronografica | (350, 1380, 770, 1440) | 420×60 |
| C | Mesa de Evidencia / Objeto Ancla | medalla_avatar | (790, 1350, 910, 1470) | 120×120 |
| D | Dossier de Archivo Pergamino | placa_epoca | (60, 220, 910, 310) | 850×90 |
| D | Dossier de Archivo Pergamino | prop_3d | (60, 330, 620, 920) | 560×590 |
| D | Dossier de Archivo Pergamino | narrador_25d | (640, 330, 910, 920) | 270×590 |
| D | Dossier de Archivo Pergamino | medalla_avatar | (60, 950, 200, 1090) | 140×140 |
| D | Dossier de Archivo Pergamino | subtitulos_cineticos | (220, 950, 910, 1250) | 690×300 |
| D | Dossier de Archivo Pergamino | barra_cronografica | (60, 1290, 910, 1350) | 850×60 |
| E | Clímax Cinemático Obsidiana | placa_epoca | (60, 220, 910, 300) | 850×80 |
| E | Clímax Cinemático Obsidiana | prop_3d | (60, 320, 910, 1060) | 850×740 |
| E | Clímax Cinemático Obsidiana | narrador_25d | (60, 1090, 360, 1480) | 300×390 |
| E | Clímax Cinemático Obsidiana | subtitulos_cineticos | (390, 1110, 910, 1360) | 520×250 |
| E | Clímax Cinemático Obsidiana | barra_cronografica | (390, 1380, 770, 1440) | 380×60 |
| E | Clímax Cinemático Obsidiana | medalla_avatar | (790, 1380, 910, 1480) | 120×100 |

- **Layout A · Blueprint Cutaway Vertical** (paleta por defecto: Estudio Blueprint Diurno): Corte técnico 3D arriba, narrador abajo izquierda y subtítulos cinéticos a la derecha. *Bucle:* El corte 3D realiza una rotación completa de 360° en la duración exacta del video; las líneas de corte parten y terminan en el mismo ángulo.
- **Layout B · Split Cronológico Antes/Después** (paleta por defecto: Atardecer Portuario): Dos paneles apilados (época vs. imperio actual) separados por la barra cronográfica que actúa de bisagra. *Bucle:* El cursor de la barra viaja de la época al presente y el último fotograma regresa a la época mediante un cross-dissolve de 12 fotogramas igual al arranque.
- **Layout C · Mesa de Evidencia / Objeto Ancla** (paleta por defecto: Bóveda Obsidiana): Zoom cenital al prop físico con sello y fecha in-world; narrador pequeño como testigo. *Bucle:* La cámara cenital hace un barrido circular de 360° sobre el prop; el sello in-world aparece en el primer y último fotograma con la misma opacidad.
- **Layout D · Dossier de Archivo Pergamino** (paleta por defecto: Archivo Pergamino): Estética diurna editorial cálida: mapa o patente a la izquierda, narrador en columna derecha. *Bucle:* Una pestaña del dossier se pasa y la siguiente página es idéntica a la primera (page-flip simétrico); el sello rojo reaparece en la misma posición.
- **Layout E · Clímax Cinemático Obsidiana** (paleta por defecto: Bóveda Obsidiana): Enfoque dramático de alto contraste con acento rojo/ámbar y el prop en tamaño héroe. *Bucle:* El foco de luz hace un latido (pulso 0→100→0%) que cierra exactamente en el nivel inicial; el acento rojo se apaga en el fotograma final.

**Reglas universales de bucle perfecto:** (1) duración total múltiplo exacto de la animación de fondo; (2) el último fotograma replica el primero con diferencia media por píxel <1.0 / 255; (3) todos los elementos terminan en su transform inicial (posición, escala, opacidad); (4) la barra cronográfica vuelve a 0 con ease-in-out en los últimos 12 fotogramas; (5) audio sin cortes: fade de 6 fotogramas al final igual al del inicio; (6) los subtítulos se vacían 6 fotogramas antes del final.

**Rotación (Escudo Inauthentic Content):** `layout = (ep-1) mod 5` y `paleta = ((ep-1) + floor((ep-1)/5)) mod 5`. Verificado: los 15 episodios del piloto generan 15 combinaciones únicas (y 25 combinaciones únicas en 25 episodios). Además, variar por episodio: prop distinto, dirección de cámara, estructura de subtítulos y orden de beats; nunca repetir la misma pareja layout+paleta en episodios consecutivos. Ejemplo: el episodio 07 usa **Layout B · Atardecer Portuario**.

**Props físicos in-world (render procedural):** billetes, planos isométricos, placas metálicas con año, sellos bancarios, patentes y líneas de tiempo se dibujan con Pillow/SVG: luz direccional única (arriba-izquierda en layouts A, B, C y E; abajo-derecha de sombra en D), sombra proyectada de 24 px a 35% de opacidad, relieve con borde claro de 2 px arriba-izquierda y oscuro abajo-derecha, grano al 3%. Ninguna zona del prop supera luma 244 ni baja de luma 14.

---

## ENTREGABLE 4 · Contrato y preview

- `blueprint_visual.json` v2.0 (válido, con paletas, tipografías, coordenadas, identidad dual, rotación y umbrales QA).
- `brand_system_preview.html` (autocontenido, CSS + SVG): paleta, sub-paletas, escala tipográfica, zona segura, 5 layouts con selector de episodio y miniaturas 16:9 y 9:16.

**Límites de lo que verifiqué:** medí los píxeles de las 3 imágenes, calculé todos los contrastes y comprobé por código zona segura, solapamientos y rotación. **No ejecuté** `pipeline/qa_validator.py`, ni el motor `visual_3d_cutaway.py`, ni los dry-run (no tengo tu repo); los prompts de imagen no están probados en ningún generador.

---

## Apéndice A · SVG

### assets/logo_kronobrand.svg
```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000" width="1000" height="1000" role="img" aria-label="KronoBrand · Origin of Iconic Brands">
  <title>KronoBrand</title>
  <desc>Cronógrafo con monograma KB. Requiere fuentes Montserrat e Inter instaladas para el wordmark (apt: fonts-montserrat fonts-inter).</desc>
  <defs>
    <radialGradient id="kb-glow" cx="50%" cy="40%" r="42%">
      <stop offset="0" stop-color="#F59E0B" stop-opacity="0.16"/>
      <stop offset="1" stop-color="#F59E0B" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="kb-gold" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#FBBF24"/>
      <stop offset="1" stop-color="#D97706"/>
    </linearGradient>
  </defs>
  <rect width="1000" height="1000" fill="#0B1120"/>
  <rect width="1000" height="1000" fill="url(#kb-glow)"/>
  <!-- Símbolo: cronógrafo + monograma KB (caja 100x100 escalada x4.4) -->
  <g transform="translate(280 160) scale(4.4)">
    <rect x="42" y="2" width="16" height="7" rx="2" fill="url(#kb-gold)"/>
    <circle cx="50" cy="52" r="42" fill="none" stroke="url(#kb-gold)" stroke-width="6"/>
    <circle cx="50" cy="52" r="34" fill="none" stroke="#F4EFE6" stroke-opacity="0.12" stroke-width="0.6"/>
    <g stroke="url(#kb-gold)" stroke-width="4" stroke-linecap="round">
      <path d="M50 17v6M50 81v6M15 52h6M79 52h6"/>
    </g>
    <g stroke="#F59E0B" stroke-width="1.6" stroke-linecap="round" stroke-opacity="0.7">
      <path d="M32.5 21.7l2 3.5M67.5 21.7l-2 3.5M21.7 32.5l3.5 2M78.3 32.5l-3.5 2M21.7 71.5l3.5-2M78.3 71.5l-3.5-2M32.5 82.3l2-3.5M67.5 82.3l-2-3.5"/>
    </g>
    <path d="M82.5 28.5A42 42 0 0 1 91 46" fill="none" stroke="#06B6D4" stroke-width="4" stroke-linecap="round"/>
    <circle cx="87" cy="37" r="0" fill="#06B6D4"/>
    <g fill="none" stroke="#F4EFE6" stroke-width="6" stroke-linecap="square" stroke-linejoin="miter">
      <path d="M33 38v28"/>
      <path d="M33 52l13-14M33 52l13 14" stroke-linecap="butt"/>
      <path d="M54 38v28M54 38h7.5a7 7 0 0 1 0 14H54M54 52h9a7 7 0 0 1 0 14H54"/>
    </g>
  </g>
  <!-- Wordmark -->
  <text x="500" y="760" text-anchor="middle" font-family="Montserrat, 'DejaVu Sans', 'Liberation Sans', Arial, sans-serif" font-weight="800" font-size="94" letter-spacing="10" fill="#F4EFE6"><tspan fill="#F59E0B">K</tspan>RONO<tspan fill="#F59E0B">B</tspan>RAND</text>
  <rect x="330" y="792" width="340" height="4" rx="2" fill="#06B6D4"/>
  <text x="500" y="838" text-anchor="middle" font-family="Inter, 'DejaVu Sans', 'Liberation Sans', Arial, sans-serif" font-weight="600" font-size="24" letter-spacing="8" fill="#CBD5E1">ORIGIN OF ICONIC BRANDS</text>
</svg>
```

### assets/watermark_150x150.svg
```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="150" height="150" role="img" aria-label="KronoBrand">
  <title>KronoBrand</title>
  <!-- Marca de agua: sin texto ni fuentes. Aplicar opacidad 0.55 desde el pipeline -->
  <rect x="42" y="2" width="16" height="7" rx="2" fill="#F59E0B"/>
  <circle cx="50" cy="52" r="42" fill="none" stroke="#F59E0B" stroke-width="6"/>
  <g stroke="#F59E0B" stroke-width="4" stroke-linecap="round">
    <path d="M50 17v6M50 81v6M15 52h6M79 52h6"/>
  </g>
  <path d="M82.5 28.5A42 42 0 0 1 91 46" fill="none" stroke="#06B6D4" stroke-width="4" stroke-linecap="round"/>
  <g fill="none" stroke="#F4EFE6" stroke-width="6" stroke-linecap="square" stroke-linejoin="miter">
    <path d="M33 38v28"/>
      <path d="M33 52l13-14M33 52l13 14" stroke-linecap="butt"/>
    <path d="M54 38v28M54 38h7.5a7 7 0 0 1 0 14H54M54 52h9a7 7 0 0 1 0 14H54"/>
  </g>
</svg>
```
