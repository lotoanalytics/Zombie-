#!/bin/sh
# Junta las partes de fuente/juego en publico/index.html y pone la versión a los archivos de publico/p.
set -e
cd "$(dirname "$0")/juego"; P=../../publico
F=$(TZ=America/Santo_Domingo date '+%d/%m/%Y %I:%M %p')
V=$(cat $P/p/* | sha256sum | cut -c1-8)
L=$(cd $P/p && ls | grep -v "^[hm]_[0-9]" | sed "s#.*#\"/p/&?v=$V\"#" | paste -sd, -)
CAB='<link rel="manifest" href="/manifest.webmanifest"><meta name="theme-color" content="#1b1c18"><link rel="icon" href="/iconos/icono-192.png"><link rel="apple-touch-icon" href="/iconos/icono-180.png"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-status-bar-style" content="black-translucent"><meta name="apple-mobile-web-app-title" content="Calle Zombi"><meta name="description" content="Juego de zombis en 3D en las calles dominicanas: levanta tu campamento, sal por recursos y aguanta las hordas.">'
{ sed "s|<title>Calle Zombi RD</title>|&$CAB<script>window.VERSION_P=\"$V\";window.FECHA_P=\"$F\";window.ARCHIVOS_P=[$L]</script>|;/claude:search/d" 0-pagina.html
  cat 1a-graficos.js 1-motor.js 1b-sencillo.js 2s-son.js 2-modelos.js 2f-vehiculos.js 2d-detalle.js 2c-armas.js 2c-pistola.js 2c-mira.js 2c-rifle.js 2c-sub.js 2c-fran.js 2c-escopeta.js 2c-manos.js 2b-persona.js 2e-gente.js 3-mundo.js 3a-casas.js 3b-lugares.js 3c-ciudades.js 3e-fachadas.js 3d-historia.js 3f-oficios.js 3g-calles.js 3h-datos.js 3h-ciudades.js 3h-afueras.js 4a-sonido.js 4c-siluetas.js 4-juego.js 4b-historia.js 4d-jeep.js 4f-vuelo.js 4g-perro.js 4h-caballo.js 4j-faenas.js 4e-mapa.js 4i-ajustes.js 5-app.js; printf '</script>\n</body></html>\n'; } > $P/index.html
wc -c $P/index.html; echo "versión $V"
