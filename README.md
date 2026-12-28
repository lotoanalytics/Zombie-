# Calle Zombi RD

Juego de zombis en 3D en las calles dominicanas: campamento, salidas por recursos y hordas. Se juega en el navegador y se instala en el teléfono. Va en zombie.guaninstudio.com.

- `publico/`: el juego, tal como se publica. `index.html` se genera, no se cambia a mano.
- `fuente/juego/`: las partes del juego, en orden: página, motor, modelos, armas, personajes, mundo, juego e instalación.
- `fuente/pruebas/`: juegan solas con Chrome y sacan fotos. Usan Python y Playwright.
- `fuente/ropa-y-armas/` y `fuente/traer-personajes/`: los programas que hicieron el traje, las botas, las plantillas y los personajes. Tienen rutas de la máquina donde se hicieron (`/home/claude/...`) y algunos leen una copia del repo del dominó; ajústalas antes de usarlos.
- `documentos/`: la guía de personajes, ropa y armas.
- `wrangler.jsonc`: la configuración para publicarlo en Cloudflare.

Después de cambiar algo en `fuente/juego` o en `publico/p`, corre `sh fuente/arma.sh`.

El repositorio del dominó (`Domino-del-barrio-`) se usa solo para leer. De ahí salieron los personajes, hechos con datos libres (CC0) de MakeHuman.
