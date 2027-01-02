# Historia y mundo — cómo está hecho (28 dic 2026)

## Archivos
- `fuente/juego/3b-lugares.js`: monumentos y edificios (`M`), muros (`MUROS`) y el taller `obra()`, que lleva cuenta de lo ocupado para que nada quede encima de nada.
- `fuente/juego/3a-casas.js`: casas con interior. `planoCasa` decide paredes, huecos y muebles; `dibujaCasa` las dibuja y `ponCasa` pone los choques con ese mismo plano.
- `fuente/juego/3c-ciudades.js`: `LUG`, una función por lugar. Coordenadas en metros: x al este, z al sur, 0,0 en el centro.
- `fuente/juego/3d-historia.js`: `PER` (personajes), `HIST` (158 misiones) y `ETAPA`.
- `fuente/juego/4b-historia.js`: nivel, misiones, Saqueadores, jefes, perros, mapa, tiendas y conversaciones.

- `fuente/juego/2d-detalle.js`: ventanas y puertas de lámina (`vent`, `puer`), toldos, techos, balcones, plantas de hojas recortadas (`V`) y montañas del fondo (`mallaLejos`).
- `fuente/juego/3e-fachadas.js`: casas y edificios cerrados, y murallas.
- `fuente/juego/2e-gente.js`: gente, zombis y Saqueadores con el cuerpo del jugador (versión liviana). Se dibujan así los más cercanos (7 en gráficos fluidos); si el teléfono va lento baja solo.
- `fuente/arte/texturas.py` y `cielo.py`: pintan todas las texturas y el cielo (arte propio). Después de cambiarlos, correr `arma.sh`.

## Reglas
- **Alturas:** `Trozos.altura()` saca sola la altura de todo lo construido y `pisoMapa()` dice dónde se pisa. No hay que marcar escalones a mano. Lo que mide entre 0,62 y 1,25 m frena aunque no tenga choque.
- **Agua:** se dibuja con `{ex:5}` y se declara en `E.agua`; el jugador nada, los demás no entran. `E.limS` es el límite del sur (las boyas).
- **Parpadeo:** nunca dos caras en el mismo plano. Cada caja sale unos milímetros distinta y `pruebas/parpadeo.py` lo revisa.
- **Lugares arruinados:** con `VEJ=1` cada material usa su versión vieja (`MV`) y `ruina2()` pone enredaderas, huecos y escombros. Las ciudades de Sobrevivientes van con `VEJ=0`.
- **Helipuertos:** siempre en una explanada despejada. `helipuerto(x,z,color,ancho,fondo)` reserva el terreno y ningún edificio cae dentro.
- **Gráficos:** la referencia son las capturas del dueño del 28 dic 2026: paredes limpias con molduras, techos con alero, aceras con bordillo, árboles llenos, montañas y nubes. Nada de manchones ni cajas lisas.
- **Nivel = misiones.** Dos misiones por nivel: 158 llevan justo del 1 al 80. Matar zombis no sube el nivel. Si se agrega o quita una misión hay que cambiar `niv()`.
- **Los dos bandos nunca comparten ciudad.** `ciu:'sob'` (sur) o `ciu:'saq'` (norte). En las del sur no se puede disparar. Las del norte son hostiles solo cuando la misión es ahí.
- **Todos los lugares salen siempre iguales** (semilla fija). La cuadrícula A-J y 1-10 del mapita es la misma de los planos.
- **Modo libre** (`S.libre`, encendido de fábrica mientras se arma el juego): todo abierto, saltar misiones y empezar en cualquier etapa. Antes de lanzarlo al público hay que apagarlo.
- La persona rescatada vive en el campamento y trae su edificio (`PER[x].b`).

- **Casas abiertas:** cada piso mide 4,3 m y la puerta 3,15 m (el personaje mide 2,2). Las ventanas se saltan. `P1.base` es la altura del piso que pisa y `P1.y` lo que salta por encima. Los zombis y Saqueadores no suben escaleras.
- **Bandera:** la de los Sobrevivientes es la dominicana (`bandera2(...,'RD')`). Los Saqueadores usan la suya.
- `muro()` pone el choque completo de la muralla; `helipuerto()` hace aparecer al jugador del lado del centro.

## Pruebas (`fuente/pruebas/`)
- `alturas.py`: camina por los 18 lugares y busca dónde se hunde o se traba.
- `parpadeo.py`: busca superficies encimadas.
- `encimadas.py`: cuenta las caras encimadas de TODO el lugar, también entre mallas distintas, de cerca y de lejos. `separa()` en `1-motor.js` las aparta sola al armar cada lugar; los vehículos se limpian con `fuente/vehiculos/encimadas.py`. Antes: 40.309 pares; ahora quedan restos sueltos de centímetros.
- `camara_malla.py`: tira rayos del personaje al lente contra lo que de verdad se dibuja. La cámara usa el mapa de cubos de 25 cm (`cubos`, `rayoCubo`).
- Las ventanas de las casas se corren solas para no dar contra una pared o un mueble alto (`planoCasa`). El agua no echa sombra. La orilla de la hombrera se corta en la malla (`FILO` en `ropa.py`).
- `casas.py`: entra a todas las casas, sube las escaleras, salta por una ventana y revisa que nadie aparezca dentro de un muro.
- `historia.py`: juega las 158 misiones de verdad. También acepta un tramo: `historia.py 0 80`. Si empieza después de 0 pueden faltar edificios de la base.
- `planos.py carpeta`: saca los planos con cuadrícula.
- `partida_guardada.py`: una partida vieja tiene que abrir igual.
- `dos_dedos.py`, `juega.py`, `juega_bot.py`, `juega_cam.py`.

## Gente con oficio, encargos y vehículos (28 de diciembre de 2026)

- `fuente/juego/3f-oficios.js`: las 64 personas con oficio (`OFICIO`), 8 por ciudad. El número de cada una es fijo y es el mismo de la lista de ropas. También están los puestos (`puesto`), lo que venden (`VENTA`) y dónde se colocan (`ponOficios`).
- 33 dan un encargo: traer materiales, eliminar enemigos, recoger cargas o llevar algo a otra persona. Pagan monedas y experiencia una sola vez. Marca `!` = tiene encargo; `?` = listo para cobrar o entregar.
- Nivel: 200 de experiencia por nivel. Cada misión de la historia da 100; los encargos suman aparte.
- Toda la gente, los zombis y las estatuas usan los dos cuerpos (`2e-gente.js`). El muñeco de bloques ya no se dibuja. De lejos se usa el mismo cuerpo con menos puntos. Quien queda entre la cámara y el jugador se ve transparente.
- Accesorios en `ROPAS`: gorra, sombrero de paja, casco, gorro de cocina, pañuelo, boina, gafas, delantal, chaleco y mochila.
- Traje de plantilla: se agrega a `TRAJES` y se pone con `traje: n` en la ficha (`l:{traje:n}`) de la persona.
- `2f-vehiculos.js`: carro (4 tipos), jeep, guagua, camión, motor y helicóptero por etapas.
- Prueba nueva: `fuente/pruebas/gente.py`.

## Cómo se mueve la gente en las ciudades (pedido del 28 dic 2026)

Regla: nadie camina al azar ni se pega de las paredes. Todo va por la red de calles de `fuente/juego/3g-calles.js`.

- **Entradas:** dos guardias firmes en cada puerta de la muralla y dos donde aterriza el helicóptero. No dejan el puesto; miran a un lado, al frente y al otro, y siguen con la vista a quien se acerca.
- **Esquinas:** cuatro guardias por ciudad. Vigilan una calle y después la otra, y cada medio minuto o más cambian de esquina.
- **Rondas:** dos parejas que caminan por su lado de la calle. En los cruces a veces se paran, miran a los dos lados y siguen.
- **Vecinos:** caminan de esquina a esquina, se paran un rato y siguen.
- En las ciudades de Sobrevivientes usan la ropa 202. En las de Saqueadores hacen lo mismo con la ropa 201.

Se revisa con `fuente/pruebas/guardias.py`: tres minutos en cada ciudad, midiendo quién se pega o se traba.

## El jeep y la carretera a Santo Domingo (29 dic 2026)

- **Campamento aparte:** es el comienzo. Se sube al jeep, se sale por el portón (se corre solo) y al llegar al final de la calle la imagen se apaga, el juego carga y se aparece en Santo Domingo.
- **Jeep:** `fuente/juego/4d-jeep.js`. Palanca arriba acelera, abajo frena y da reversa, a los lados dobla. Máximo 45 km/h en carretera y unos 27 en el monte: el dueño lo quiere más lento que la referencia (allá marca de 86 a 139). Botones Manejar, Bajarse y corneta. Atropella zombis. Hay jeep manejable en el campamento, El Barrio y las demás zonas de peligro.
- **Afueras de El Barrio:** `fuente/juego/3h-afueras.js`. Terreno con lomas, tres carreteras, 11 ruinas, monte y provisiones. El Barrio está dentro del mismo terreno, sin cortes. Las salidas a La Autopista y a Villa Ámbar tienen un muro hasta que se construyan.
- **Para añadir otro lugar:** se agrega en `AFU` su caja, sus carreteras (en metros desde el centro del lugar) y sus ruinas. El piso del lugar es plano hasta 75 m del centro.
- **Para que no pese:** solo se dibuja lo que la cámara ve; las hierbas se ven hasta 78 m; los carros botados cambian a una versión liviana a los 95 m; la niebla tapa el final.
- Motor y corneta: hechos aquí en `fuente/sonidos/arma_sonidos.py`.
- Se revisa con `fuente/pruebas/jeep.py`.

## El mapa del mundo (pedido del 29 dic 2026)

- Se abre al lado de la lista de viajes y, en las zonas de peligro, con el botón que está junto a la cámara. Código: `fuente/juego/4e-mapa.js`.
- Un dedo lo arrastra, dos dedos o los botones lo acercan y alejan. Alejado sale el país con su forma; acercado, Santo Domingo con sus lugares.
- Rojo = Saqueadores, azul = Sobrevivientes, amarillo = zona de peligro. Tocar un lugar lo señala en la lista o enseña a qué distancia queda. La flecha azul es el jugador. El campamento no va en el mapa.
- Las posiciones están en `SITIO`. Las láminas `mapa_sd.webp` y `mapa_rd.webp` se hacen con `fuente/arte/mapa/` en orden: fotos de arriba, piezas, Santo Domingo, láminas. El Barrio y su carretera son la foto real del juego: si cambian, hay que repetirla.
- Se revisa con `fuente/pruebas/mapa.py`.

## La gente del campamento (2 ene 2027)
- Nadie anda regado. Cada persona tiene su puesto al lado de su construcción, con su herramienta y su trabajo (`fuente/juego/4j-faenas.js`). Uno se acerca, la persona para, se voltea y sale el botón de hablar.
- Si se mueve la construcción, su gente se va con ella. Los vecinos también tienen nombre y oficio (porteros, aguatera, leñador, inventario, jardinera, guardia y ayudante de cocina).
- `puestos.py` lo revisa en bases armadas al azar; `casas_visibles.py` entra a las casas mirando la pantalla.

## Misiones con la gente (2 ene 2027)
- Como en World of Warcraft: la misión se coge y se entrega hablando con quien la da. `S.ac` = aceptada, `S.con` = la persona que aparecía ya llegó. Marca `!` = tiene misión, `?` = lista para entregar.
- No hay misiones para buscar a la gente del campamento: cada persona aparece dentro de otra misión (`con:` en `3d-historia.js`). Orden: Don Chelo (agricultor), Mona (albañil), Braulio (armero) y después los demás.
- El huerto lo pide Don Chelo; la base nueva empieza sin él.
- Las armas se fabrican y se mejoran solo en la Armería. Se empieza solo con la pistola; las demás se fabrican en la Armería. Nivel máximo = 2 + 2 por nivel de Armería.
- Qué hace cada quien al hablarle (`INV` en `4b-historia.js`): Doña Fella, la comida que sube la salud; la doctora, curarse y botiquines; Tuerca, subir de nivel y modificar el jeep; Mona, construir y mejorar los edificios; Teniente Nairobi, muralla, torres y hordas; Braulio, las armas; Omar, los vuelos. Los demás conversan y dan misiones.
- El jeep (`S.jeep`) tiene 5 niveles, hasta uno más que el taller, defensa, faros de techo y 7 colores. Su arma y su carga están pendientes: las explica el dueño.
- El helipuerto abre las ciudades: al entregar esa misión, Omar da enseguida «Vuelo 213» a Nueva Colonial. Se vuela desde el campamento y sin pasaje. Las del sur abren juntas; las del norte, con la historia.
- Al cambiar algo de esto, correr `fuente/pruebas/oficios.py` y `historia.py`.
- Quien vive lejos manda su recado por la radio de Kiara; también se le puede hablar en su ciudad.
- `historia.py` juega las 158 misiones sin modo libre, tocando los botones de aceptar y entregar.
