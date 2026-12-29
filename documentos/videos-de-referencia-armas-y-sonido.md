# Videos de referencia: armas, miras y sonidos (28 de diciembre de 2026)

Seis videos que mandó el dueño del juego. **Cada vez que diga «eso no me cuadra», se mira primero esta página** y, si los videos siguen a mano, el segundo exacto. No va a grabar más.
Este repositorio es público, por eso aquí están las medidas y no los videos (son de otro juego).

| Video | Dura | Qué enseña |
|---|---|---|
| 1001067302 | 32 s | Subfusil de 30 balas, sin mira. Apuntar, ráfagas caminando, correr de lado con las dos manos, voltearse |
| 1001067303 | 47 s | Fusil de asalto con mira 2X. Entrar y salir de la mira, ráfagas, bajas |
| 1001067304 | 40 s | Francotirador de cerrojo, 5 balas, mira 8X |
| 1001067305 | 31 s | Escopeta de 7 tiros con mira 2X |
| 1001067306 | 41 s | Cambio fusil, pistola y subfusil visto de lado (0 a 12 s). Pistola a dos manos (12 a 41 s) |
| 1001067307 | 67 s | El único **con sonido**. Los otros cinco se grabaron en silencio |

## Cambiar de arma (306, segundos 3,2 a 6,8)
- El arma que suelta aparece en la espalda a los 0,13 s. No se ve el viaje.
- **Pistola**: la mano derecha baja al **muslo derecho**, la saca y sube. A los 0,55 s está arriba.
- **Arma larga**: la mano derecha va por encima del **hombro derecho**, el arma sale con la boca hacia atrás y baja al frente en unos 0,3 s.
- Lleva dos largas cruzadas en la espalda y la pistola en el muslo.
- En el nuestro: 0,52 s, `equipa()` y `posePer()` (`sube`, `aD`, `Wh`).

## Cómo sujeta cada una
- **Larga, parado**: culata en el hombro derecho, boca abajo a la izquierda, dos manos.
- **Pistola, parado**: arriba, cerca de la barbilla, dos manos, boca al cielo (306, 4,0 s).
- **Corriendo**: siempre con las dos manos.

## La mira (303 en 14,55 s; 304 en 16,12 s; 305 en 11,81 s)
- Aparece **de un cuadro al otro**. El personaje se esconde y la cámara pasa al ojo. Los botones se quedan.
- Lo suave es el acercamiento: unos 0,15 s.
- Lente 2X: el cristal mide la mitad del alto de la pantalla. Francotirador: siete décimas del alto.
- Alrededor del tubo se sigue viendo el mundo.
- Punto **verde** si no hay nadie, **rojo** si está sobre un enemigo. El botón se pone amarillo.
- Al tocar la mira con un enemigo delante, el punto cae encima de él.
- Pistola y subfusil no tienen lente. Números de daño amarillos y sello de baja arriba al centro.
- En el nuestro: `ponIman`, `pasoIman`, `porLente`, `pintaLente`, `reticula`. El diseño de los lentes es propio.

## Aspecto de miras y botones (pedido del dueño, 28 dic: «parecen juguetes»)
- Las miras son piezas 3D propias pintadas con luz: `fuente/arte/miras.py` hace `publico/p/mira_1.webp` y `mira_2.webp`. El retículo fino lo traza `pintaLente` y el punto encendido `reticula`.
- Los iconos de correr, saltar, agacharse, acostarse y las seis armas son siluetas sacadas del propio personaje y de nuestras armas (`fuente/arte/iconos.py`, `4c-siluetas.js`). Nada de muñequitos de palitos.
- El botón de disparar lleva el cargador alrededor: una rayita por bala y el número debajo. Blanco, naranja cuando queda un tercio y rojo casi vacío (`balasHud`).
- Las señales del mapa no se dibujan encima del lente.

## Disparar en movimiento (302 en 7,2 s, 13,2 s, 15,7 s y 18,2 s)
- Apretar corriendo: se voltea en 0,08 s y el primer tiro sale en unos 0,25 s.
- Soltar moviéndose: a los 0,04 s ya baja el arma y **a los 0,15 s va corriendo** hacia donde diga la palanca. Nunca se queda apuntando.
- En el nuestro: tiro a los 0,08 a 0,12 s, baja el arma en 0,13 s. Un toque corto siempre saca su tiro (`dispara()`). Parado se queda apuntando 0,55 s.
- Prueba: `fuente/pruebas/combate.py`.
- Queja del dueño (28 dic, video 1001067337): sonaba a cascabel al disparar. Eran los casquillos cayendo. **No volver a ponerlos.**

## Sonidos (307)
- Ráfaga de 62,8 a 63,9 s: un tiro cada **0,10 s**.
- Reparto del tiro: grave 6 %, medio grave 27 %, **medio (500 a 1500 Hz) 52 %**, medio alto 12 %, brillo 3 %.
- Seco: baja unos 13 dB en 0,1 s.
- Tiros graves y largos en 50,1 s; pasos y recoger entre 13 y 40 s.

## De dónde salen los nuestros
No se copió ningún sonido del video. `fuente/sonidos/arma_sonidos.py` los arma con dos colecciones de **dominio público (CC0)**:
- *Free Firearm Sound Library*, de Ben Jaszczak: armas reales grabadas en un campo de tiro.
- *Impact Sounds*, de Kenney: pasos y golpes.

Zombis, sirena, explosión y roce de ropa se hicieron con cuentas. A los tiros se les puso la caída medida en el video.

## Lo que mide la prueba `fuente/pruebas/mira.py`
La mira llega al enemigo en 0,13 a 0,20 s hasta 16 grados de desvío, no agarra a través de paredes, se suelta si mueves el dedo y no se mueve sola si no hay nadie.
