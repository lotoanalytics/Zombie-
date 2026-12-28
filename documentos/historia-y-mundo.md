# Historia y mundo — cómo está hecho (28 dic 2026)

## Archivos
- `fuente/juego/3b-lugares.js`: monumentos y edificios (`M`), muros (`MUROS`) y el taller `obra()`, que lleva cuenta de lo ocupado para que nada quede encima de nada.
- `fuente/juego/3c-ciudades.js`: `LUG`, una función por lugar. Coordenadas en metros: x al este, z al sur, 0,0 en el centro.
- `fuente/juego/3d-historia.js`: `PER` (personajes), `HIST` (158 misiones) y `ETAPA`.
- `fuente/juego/4b-historia.js`: nivel, misiones, Saqueadores, jefes, perros, mapa, tiendas y conversaciones.

## Reglas
- **Nivel = misiones.** Dos misiones por nivel: 158 llevan justo del 1 al 80. Matar zombis no sube el nivel. Si se agrega o quita una misión hay que cambiar `niv()`.
- **Los dos bandos nunca comparten ciudad.** `ciu:'sob'` (sur) o `ciu:'saq'` (norte). En las del sur no se puede disparar. Las del norte son hostiles solo cuando la misión es ahí.
- **Todos los lugares salen siempre iguales** (semilla fija). La cuadrícula A-J y 1-10 del mapita es la misma de los planos.
- **Modo libre** (`S.libre`, encendido de fábrica mientras se arma el juego): todo abierto, saltar misiones y empezar en cualquier etapa. Antes de lanzarlo al público hay que apagarlo.
- La persona rescatada vive en el campamento y trae su edificio (`PER[x].b`).

## Pruebas (`fuente/pruebas/`)
- `historia.py`: juega las 158 misiones de verdad. También acepta un tramo: `historia.py 0 80`. Si empieza después de 0 pueden faltar edificios de la base.
- `planos.py carpeta`: saca los planos con cuadrícula.
- `partida_guardada.py`: una partida vieja tiene que abrir igual.
- `dos_dedos.py`, `juega.py`, `juega_bot.py`, `juega_cam.py`.
