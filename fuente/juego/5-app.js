/* ===== 5. INSTALAR EN EL TELÉFONO: solo va en la página de zombie.guaninstudio.com ===== */
{let oferta=null,visto=0;const app=()=>matchMedia('(display-mode: standalone),(display-mode: fullscreen)').matches||navigator.standalone,manzana=/iPhone|iPad|iPod/.test(navigator.userAgent)||navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1;
window.botonInstalar=()=>app()?'':'<button id="insta">Instalar en el teléfono</button>';
function ofrece(){if(!oferta||visto||app()||document.getElementById('cargando')||!$('vent').hidden||modo!=='campo'||hordaOn)return;visto=1;ventana('Instala el juego','<p class="nota">Queda en tu teléfono como una aplicación, en pantalla completa, y abre también sin internet.</p><div class="col1"><button id="insta" style="background:var(--v)">Instalar</button></div>');$('vX').textContent='Ahora no';$('vX').style.background='var(--p2)'}
async function instala(){$('vX').textContent='Listo';$('vX').style.background='';if(oferta){const o=oferta;oferta=null;$('vent').hidden=true;o.prompt();return}
  ventana('Instalar',manzana?'<p class="nota">En iPhone: ábrelo en Safari, toca el botón de compartir (el cuadro con la flecha hacia arriba) y elige «Agregar a inicio».</p>':'<p class="nota">Ábrelo en Chrome, toca los tres puntos de arriba a la derecha y elige «Instalar aplicación» o «Agregar a la pantalla principal».</p>')}
addEventListener('click',e=>{if(e.target.closest?.('#insta')){e.stopPropagation();instala()}else if(e.target.id==='vX'){$('vX').textContent='Listo';$('vX').style.background=''}},true);
addEventListener('beforeinstallprompt',e=>{e.preventDefault();oferta=e});addEventListener('appinstalled',()=>{oferta=null;aviso('Juego instalado')});setInterval(ofrece,1500);
if('serviceWorker'in navigator)navigator.serviceWorker.register('/sw.js').then(()=>navigator.serviceWorker.ready).then(r=>setTimeout(()=>r.active?.postMessage({guarda:window.ARCHIVOS_P}),6000)).catch(()=>{})}

/* pantalla siempre acostada: con el primer toque se pone completa y se traba de lado */
{const traba=()=>{try{screen.orientation?.lock?.('landscape').catch(()=>{})}catch(e){}},/* instalado ya abre completo y acostado: si además se pide, el teléfono enseña su letrero de «salir de pantalla completa» */ya=matchMedia('(display-mode: standalone),(display-mode: fullscreen)').matches,pide=()=>{const e=document.documentElement;if(ya||document.fullscreenElement||!e.requestFullscreen)return traba();e.requestFullscreen({navigationUI:'hide'}).then(traba).catch(traba)};
if(matchMedia('(pointer:coarse)').matches){traba();addEventListener('pointerup',pide,{once:true})}
document.getElementById('giB').addEventListener('click',pide);document.addEventListener('visibilitychange',()=>{if(!document.hidden)traba()})}
