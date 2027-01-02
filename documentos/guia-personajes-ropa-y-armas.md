# Guía de personajes, ropa y armas — Calle Zombi RD

El juego está en https://claude.ai/artifact/Efy8hRbMeSTyDFhJopC2XC

**Regla:** el repositorio `lotoanalytics/Domino-del-barrio-` se usa solo para leer. Nunca se cambia, ni se sube nada ahí. Todo se copia y se trabaja en este proyecto.

## 1. Qué hay hecho

| Personaje | Ropa | Estado |
|---|---|---|
| Hombre | Ropa común: camuflaje, oliva, caqui, gris o negra | Hecho |
| Hombre | Militar completo: uniforme, chaleco, cargadores, mochila, pistolera, rodilleras y botas | Hecho (27 dic 2026) |
| Mujer | Ropa común, las mismas opciones | Hecho |
| Mujer | Militar completo | Falta: necesita su propia imagen sobre el maniquí de mujer |

| 81. Don Chelo Marte (granjero, hombre) | Overol con parches, camisa de cuadros, cinturón, bolso, soga, pañuelo y botas | Hecho (28 dic 2026) |
| 201. Saqueador armado (hombre y mujer) | Venda, pañuelo rojo, chaleco rojo, hombrera, bolsos, rodillera y botas | Hecho (28 dic 2026) |
| 202. Guardia de la ciudad (hombre y mujer) | Casco, gafas, pasamontañas, camisa gris azul, chaleco con cargadores y radio, hombreras, banda ocre, bolsos, rodilleras y botas | Hecho (28 dic 2026) |

| 300. Guerrero de las sombras (hombre y mujer, para el jugador) | Capucha con visera y máscara, túnica cruzada, hombreras y placas de cadera en láminas, faja, falda, bombacho, rodilleras, espinilleras y botas de dedo partido | Hecho (1 ene 2027) |

De la 200 en adelante es ropa de gente común. Con `"tambien":"m_NN"` en la ficha, la misma plantilla sale para el otro cuerpo. Con `"casco":142` (la fila donde termina el casco) la cabeza sale tapada entera, y en `VESTUARIO` se pone `casco:1` para que no se asome piel ni pelo.

La ropa nueva siempre se suma. No se borra la anterior.

## 2. Cómo pedir ropa nueva

1. Se usa el maniquí fucsia del dominó, que es el cuerpo exacto del personaje. Está en `fuente/ropa/moldes/`: `hombre-cuerpo-completo.png` y `hombre-pies.png`, o `mujer-cuerpo-completo.png` y `mujer-pies.png`.
2. Se le da a la IA de imágenes con el texto de `instruccion-ropa-hombre.txt` o `instruccion-ropa-mujer.txt`, y para zapatos `instruccion-zapatos-….txt`.
3. La imagen vuelve con el maniquí en el mismo sitio, fondo verde y lo destapado en fucsia. Si el maniquí se movió, no sirve.

Medidas del maniquí de hombre en una lámina de 1536 x 1024 (si llega de 1248 x 832, se multiplica por 0.8125):

| Vista | Centro en píxeles | Escala |
|---|---|---|
| Frente | 320, 512 | 505 píxeles por metro |
| Espalda | 955, 512 | 505 |
| Lado (sin brazo) | 1415, 512 | 505 |
| Pie, cinco vistas | en `plantillas-hombre.json` | 1900 |

## 3. Cómo se viste al personaje

El principio es el del dominó: la silueta de la imagen da la forma, el borde se corta donde lo corta la imagen, y la pintura es la imagen misma, sin redibujarla.

1. **Cuerpo.** `saca_cuerpo.py` abre una copia del dominó y saca el cuerpo completo, con sus huesos y las manos medio cerradas.
2. **Comprobar.** Se dibuja el contorno del cuerpo encima de la imagen. Tiene que caer justo en la cabeza y las manos.
3. **Tela.** Desde la orilla del cuerpo se camina hasta la orilla de la ropa en las tres vistas. Eso dice cuánto se separa la tela en cada parte.
4. **Equipo.** Lo que tiene volumen se hace aparte. El contorno sale del frente o la espalda, y el grueso sale de la vista de lado.
5. **Unir.** Tela y equipo se juntan en una sola malla y se aligeran: 36 mil triángulos de cerca y 6,500 de lejos.
6. **Botas.** Se hacen con `botas.py` del dominó, copiado aquí. Se le marcan la línea de la suela, el piso, la boca y la tira de atrás.
7. **Pintura.** Cada punto toma la vista que lo mira de frente y se mezcla con la de lado. En mangas y piernas el dibujo se reparte alrededor para que no salga estirado.
8. **Huesos.** La tela copia los del cuerpo que tapa. El chaleco y la mochila van pegados al pecho, la pistolera al muslo y las rodilleras mitad al muslo y mitad a la pierna.
9. **Piel.** Bajo un traje completo solo se dibujan cara, cuello y manos, para que el cuerpo no se asome.

### Ropa civil en un solo paso

`python3 fuente/ropa-y-armas/ropa.py fichas/NN-nombre.json publico/p` hace la ropa completa, zapatos incluidos, desde la lámina guardada en `laminas/`. La ficha solo dice lo que cuelga (bolsos, sogas, pañuelos), qué zonas no cuentan para medir la tela y qué limpiar del costado derecho. Después se suma a `VESTUARIO` en `2b-persona.js` y al personaje con `tr:'h_NN'`. Cada ropa se baja solo cuando el personaje aparece.

### Lo que aprendimos

- La imagen del traje y la de las botas no traen la misma altura de bota. El pantalón se baja hasta tapar la boca de la bota.
- La vista de lado no tiene brazo. Las mangas se pintan solo con frente y espalda.
- La vista de lado enseña el lado izquierdo. El derecho usa la misma, volteada.
- Con chaleco, los brazos se abren un poco más y el arma va más adelante (`ancho` y `lejos` en `TRAJES`).

## 4. Dónde va cada cosa en el juego

- `p/h.js` y `p/m.js`: los dos personajes. `p/h_comando.js`, `h_comando.webp` y `h_comando_botas.webp`: el traje militar.
- En `index.html`, la lista `TRAJES` dice qué trajes hay por personaje. Para sumar uno se agrega una línea ahí y sus archivos en `p/`.
- `S.look.traje` guarda cuál lleva puesto: 0 es ropa común y 1 es el militar.
- `posePer` mueve el cuerpo. `AGARRE` dice dónde va cada mano en cada arma. `arma()` dibuja las armas.

### Las dos cámaras

- `S.cam`: 0 es desde arriba y 1 es de cerca, con horizonte. Se cambia con el botón de la cámara o en Ajustes.
- De cerca, el dedo izquierdo camina y el derecho gira la mirada. `ter` guarda el giro, la altura y la distancia.
- Al construir, tocar un edificio o cambiar el personaje, la cámara cambia sola y luego vuelve.
- El personaje solo dispara mientras se aprieta el botón, en las dos cámaras.

### Controles de la cámara de cerca

- `mando` guarda los botones: `corre`, `ag` (rodilla en tierra), `ac` (acostado), `apunta` y `fuego`.
- `puntoMira` calcula a qué apunta el centro de la pantalla y `tiroCerca` dispara hacia ahí. En la cabeza hace más daño.
- Velocidades: trotar 4.5, correr 6.3, disparando 3.5, apuntando 2.35, agachado 2.5, acostado 1.0.
- **Tamaño en pantalla, medido del video del usuario:** de pie ocupa casi la mitad del alto, con la cabeza a la altura de la mira y un poco a la izquierda. De rodillas y acostado la cámara se acerca (4.12, 3.75 y 3.05).
- **El juego va siempre en horizontal.** El primer toque lo pone en pantalla completa y lo traba de lado. Si no se puede, sale el aviso `#gira`.
- Los botones usan las medidas de la captura del usuario sobre 800 x 360, y crecen con la pantalla (`--u`). La barra Personaje, Equipo, Mapa, Defender y Construir va arriba, al lado de la cámara.

### Cómo camina

- En `posePer`, cada pie apoya el talón, se queda en el piso, empuja con la punta y pasa por delante. La rodilla se dobla sola.
- **La referencia siempre son los videos de Free Fire del usuario.** Todo cambio de movimiento se compara contra ellos, y con el mismo caso: con arma contra con arma. El video sin arma (1001066791) no sirve para decidir los brazos.
- **Con arma, siempre las dos manos:** corriendo, el fusil va delante del pecho con la boca adelante, abajo y a la izquierda, y se mece con los hombros (video 1001066851, segundos 4 a 6 y 28 a 30).
- **Salto con arma (`SALTO`):** cuerpo derecho, fusil arriba en las dos manos, rodilla derecha arriba e izquierda colgando, cae con el pie derecho delante. Dura 0.78 segundos (mismo video, segundos 14 a 18). Nunca con los brazos abiertos.
- El recorrido del pie en el aire está en `VUELO`, copiado cuadro por cuadro del video del usuario: un paso completo dura medio segundo, el talón sube atrás y los pies caen en una misma línea.
- **Los movimientos se revisan en video, no en fotos sueltas.** `fuente/pruebas/graba_movimiento.py` graba el juego a 24 cuadros por segundo para ponerlo al lado de la referencia.
- Los zombis que quedan entre la cámara y el personaje se dibujan transparentes (`c.tapa`).
- `incl` lo ladea al doblar y `empu` lo inclina al arrancar o frenar.
- Si dispara corriendo de lado, las caderas giran hacia donde corre (`c.lg`) y el pecho sigue apuntando. Hacia atrás, el paso se invierte (`c.sg`).
- `paso(v)` da el largo de la zancada según la velocidad, para que los pies no patinen.

### Postura, recarga y cambio de arma

- **Parado con el fusil:** culata arriba en el hombro derecho, boca abajo a la izquierda, atravesado delante del pecho. Es la figura del centro de la lámina del usuario.
- **De cerca, el cuerpo se voltea hacia donde camina.** Al disparar o apuntar mira hacia la mira, y las piernas van hacia los lados o hacia atrás. Parado, los pies se quedan plantados y dan un pasito si gira mucho (`c.pry`).
- **De rodillas:** en descanso, una rodilla abajo y el fusil hacia el piso. Al caminar agachado sube el fusil al hombro (`alza`) y da pasos largos.
- **Acostado:** piernas abiertas y puntas hacia fuera. Al arrastrarse dobla una rodilla y luego la otra, y el fusil se ladea (`rep`). Para acostarse baja primero a las rodillas (`kA` mezcla las piernas).
- **Recarga** (tabla `KF` en `posePer`): agarra el cargador, lo saca, cae al piso, busca otro en el chaleco, lo mete, monta el arma y vuelve. `CARGA` dice por dónde se agarra cada cargador.
- El cargador se dibuja aparte del arma (`arma(B,t,'s')` sin cargador y `arma(B,t,'c')` solo el cargador). Los que caen están en `caidos`.
- **Cambio de arma:** `camb` la pasa por encima del hombro. Las largas que no usa van en la espalda (`lleva` y `c.wb`).
- Al recoger algo se agacha (`toma`).

### Armas (fase de prueba)

- Pistola, Fusil y Fusil mira, libres desde el principio. Están en `W`.
- `armaFoto` las dibuja con el contorno medido sobre las fotos. `AGARRE` dice dónde van las manos, la culata y la boca.
- El machete, la escopeta y la ametralladora están quitados por ahora. Su dibujo sigue en `arma()`.

## 5. Plantillas de armas

Hay cuatro láminas de 1536 x 1024: hombre con pistola, hombre con fusil, mujer con pistola y mujer con fusil. Salen de la postura real del juego, así que el arma dibujada ahí cae en las manos.

| Vista | Centro en píxeles | Escala |
|---|---|---|
| Lado izquierdo | 384, 256 | 455 píxeles por metro |
| Lado derecho | 1152, 256 | 455 |
| De frente | 384, 768 | 455 |
| Como se ve en el juego (41 grados desde arriba) | 1152, 768 | 455 |

- Fucsia es el cuerpo, azul es el sitio exacto del arma y verde es el fondo.
- Se hacen con `posturas.py` y luego `plantilla_armas.py`. Las medidas quedan en `plantillas-armas.json`.
- Si se cambia `posePer`, `AGARRE` o el tamaño de un arma, hay que rehacer las plantillas. 
- **Aviso:** las cuatro láminas son de antes del último cambio de posturas y armas. Hay que rehacerlas antes de usarlas.
- El arma se modela con los dos lados y el frente. La vista del juego sirve para comprobar.

### Texto para la IA de imágenes

Te adjunto un maniquí fucsia sobre fondo verde, en cuatro vistas: lado izquierdo, lado derecho, de frente y desde arriba en diagonal. Sostiene una pieza azul que marca el lugar, el tamaño y el ángulo de un arma de utilería para un videojuego. Cambia la pieza azul por el arma que describo abajo.

EL MANIQUÍ ES LA MEDIDA:
- No lo muevas, no lo gires, no cambies su tamaño, su postura ni sus manos. Las cuatro vistas se quedan donde están.
- El maniquí se queda fucsia, tal como está. No le pongas piel, cara, pelo, ropa ni guantes.

LA PIEZA AZUL ES EL SITIO DEL ARMA:
- El arma va exactamente donde está la pieza azul: misma punta, mismo final, misma inclinación y mismo largo.
- La empuñadura queda dentro de la mano derecha. En el fusil, la mano izquierda aguanta el guardamano y la culata queda apoyada en el hombro.
- Las manos quedan por delante del arma en los mismos lugares donde ahora tapan la pieza azul.
- No debe quedar nada azul.

LA IMAGEN:
- Completa, horizontal, en proporción 3:2, en el tamaño más grande que puedas.
- Fondo verde liso, igual al que te mandé. Sin piso, sin sombras en el fondo, sin texto y sin marcas de agua.
- Las cuatro vistas son exactamente la misma arma: mismos colores, mismas piezas y mismo largo.
- Metal, plástico y tela realistas y nítidos. Luz pareja y suave.
- No uses verde brillante, azul brillante ni fucsia en el arma. Sin logos ni marcas.

EL ARMA:
(descríbela aquí: pistola o fusil, color, mira, linterna, cargador, correa y detalles)

## 6. Programas guardados en este proyecto

En `claude/herramientas-ropa-y-armas.md` está el código para repetir todo esto en otra conversación.

## 7. Toques y fluidez

- **Los botones leen el dedo directo (`pointerdown`), no el `click`.** Con otro dedo en la palanca, el teléfono no manda `click`. La prueba es `fuente/pruebas/dos_dedos.py`: un dedo en la palanca y otro tocando cada botón una sola vez.
- **Correr es un candado (`candado(v)`):** al tocarlo corre solo hacia donde mira la cámara. Mover la cámara, saltar o disparar nunca lo apaga. Lo apagan: otro toque, mover la palanca, agacharse, acostarse o apuntar. Con la palanca a fondo siempre va a velocidad de carrera; a medio empujar, camina. Botón amarillo quiere decir que el candado está puesto.
- **De cerca, tocar la pantalla nunca abre un edificio.** Al pararse junto a uno (o al muro) sale el botón `#bJun` con su nombre.
- **Acostado (`tum` en `posePer`):** las piernas van con pies puestos en el piso, una estirada y la otra con la rodilla hacia afuera pegada al suelo. Nunca abrir el muslo girando la cadera de lado: deforma el pantalón.
- **Gráficos fluidos (`FLU`)** es lo normal en el teléfono: menos texturas por punto, tres luces como máximo, sombras más livianas y 600 puntos de alto. Si baja de unos 50 cuadros por segundo, reduce la nitidez sola. En Ajustes se ve a cuántos cuadros por segundo corre.
- Los videos del usuario mostraron 25 cuadros por segundo antes de este cambio, contra 41 de la referencia.


## Sentir del movimiento y fluidez (28 de diciembre de 2026, tarde)

- **La fluidez es parte del movimiento.** Los videos del usuario mostraron 50 cuadros por segundo antes de la gente y los vehículos nuevos y 26 a 28 después. Free Fire en su teléfono va de 40 a 45. Antes de publicar algo pesado hay que contar triángulos y llamadas de dibujo.
- **Carrera (medida de lado contra el video 1001066851, segundo 29):** medio ciclo cada 0.24 s, tronco muy echado adelante, pasos cortos y poco sube y baja. Valores en `paso` y `lean` de `2b-persona.js`.
- **Velocidad real:** `P1.ux` y `P1.uz`. El cuerpo acelera y frena de verdad y las piernas usan esa misma velocidad.
- **Giro:** 90 grados en 1 o 2 cuadros, media vuelta en 3. El cuerpo casi no se acuesta de lado.
- **Cámara:** pegada al personaje. Su atraso depende de la velocidad y nunca de cuánto duró el cuadro; si no, el personaje tiembla.
- **Sol fijo:** la luz cambia de color, no de sitio. Las sombras de lo quieto se pintan una vez y las de la gente en un mapa chico aparte.
- **Mallas:** puntos sin repetir de 32 bytes. Pintura, vidrio, agua y roca van en un programa aparte (`ESP`) para no encarecer el resto.
- **Nitidez automática:** baja si el teléfono no llega y vuelve a subir si le sobra (`S.nit`).
- **Prueba nueva:** `fuente/pruebas/parpadeo_vista.py` busca lo que parpadea en cada lugar.

## El traje 300 y lo que quedó nuevo en `ropa.py` (1 de enero de 2027)

La meta del dueño: que la ropa se vea en el personaje igual que en la lámina. De este resultado depende cambiar a los demás personajes. Claves nuevas de la ficha:

- `capucha` y `ojos`: cabeza en óvalos sacados de las tres siluetas, con el hueco de los ojos donde la lámina es fucsia. En `TRAJES` se pone `capucha:1`; debajo solo va la parte `cara`.
- `piernas`: cada pierna con el ancho exacto de la lámina, fila por fila.
- `lames`: láminas de la hombrera medidas en el eje del brazo. `cuelga`: placas de la cadera. `falda`: falda hueca. `anillo`: correas y fajas.
- `hombro_lado`: la lámina no trae el lado de afuera del brazo; se pinta con una pieza igual que sí sale de lado.
- `limpia_orilla`: quita el reflejo verde y fucsia de las orillas.

## Zapatos (1 de enero de 2027)

Queja del dueño: los pies salían cuadrados y con la pintura aplastada. Dos causas:

- **Ropas de lámina:** el pie se hacía cruzando las siluetas, y eso da una caja. Ahora lo hace `zapato.py`: horma de pie, punta y talón redondos, suela y tacón sacados de la vista de lado. La punta vista desde arriba no sale en ninguna vista, así que se pinta en un parche propio con el color de la misma bota. Ajustes en `pie` de la ficha: `suela` (alto en píxeles), `vira`, `dedo` (dedo partido), `punta` (`frente` si el dibujo de la punta se ve bien de frente), `gris`.
- **Militar y ropa común:** el teléfono usaba el zapato simplificado. De cerca va siempre el detallado (`peDibuja`).

Cada ropa nueva se revisa con los pies de cerca, desde arriba y corriendo, antes de publicarla.

## 8. Manos y armas con la foto del dueño (2 de enero de 2027)

- **Manos:** cada mano tiene 15 huesos de dedos (19 a 33 la izquierda, 34 a 48 la derecha). `fuente/ropa-y-armas/pon_dedos.py` los amarra a las mallas; correrlo después de hacer ropa nueva. Los gestos sueltos están en `GESTO` (`2b-persona.js`).
- **Agarre:** `fuente/ropa-y-armas/agarres.py [arma]` calcula dónde va la muñeca y cuánto dobla cada dedo, sin atravesar el arma, para hombre y mujer. Escribe `juego/2c-manos.js`. Se corre cada vez que cambie la forma de un arma; en `INFO` van el gatillo, la empuñadura y la mano de apoyo.
- Si el brazo no alcanza, `posePer` corre la mano izquierda o acerca el arma. Prueba: `fuente/pruebas/manos.py` (300 posturas).
- **Plantillas de armas:** `fuente/armas/plantillas.py` hace las seis láminas de `fuente/armas/laminas/`. Traen los dos lados, porque las armas no son iguales por la izquierda y la derecha: nunca usar un lado volteado para el otro. El texto para la IA es `fuente/armas/instruccion.txt`. Las medidas están en `plantillas-dos-lados.json`. La de la pistola la hace `plantilla_pistola.py`, con su diseño puesto; `pistola.py` todavía usa `plantillas.json`, la lámina vieja de un lado, hasta que llegue el lado derecho.
- **Un diseño nuevo:** se guarda en `fuente/armas/disenos/<clave>.jpg` y se hace `fuente/armas/<clave>.py` con las piezas medidas sobre la lámina (`mira.py` es el ejemplo; lo común está en `foto_arma.py`). Cada lado se pinta con su propia vista. Después: sumarlo a `ARF` en `2c-armas.js` y a la lista de `arma.sh`, poner el nombre que trae la lámina en `W`, ajustar `INFO` en `agarres.py` y correrlo. Tiene que quedar igualito a la foto.
- **Hecho:** `pistola`, Beretta 92FS Inox, el arma con que empieza la partida nueva (falta su lado derecho). `mira`, M4A1 Carbine: el diseño trae miras de hierro, así que ya no usa el lente 2X. `rifle`, HK416 A5. `sub`, B&T APC9. `fran`, Sako TRG-42 (la única con lente, 4X). `escopeta`, Mossberg 590M. Cada una tiene su programa en `fuente/armas/` y sus dos lados; solo a la pistola le falta el derecho.
- Las piezas de las armas se dibujan con `FINO=2`: sin eso salen hinchadas.
