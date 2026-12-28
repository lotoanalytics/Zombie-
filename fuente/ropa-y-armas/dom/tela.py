import sys,numpy as np
sys.path.insert(0,'/home/claude/trajes')
import base
SX='h';_b=base.cuerpo('h');K_={k:i for i,k in enumerate(_b['nom'])}
class B:pass
B.V=_b['P'];B.W=_b['W'];B.R={'cuerpo-':np.zeros_like(B.V),'cuerpo+':np.zeros_like(B.V)};B.bra=B.W[:,[i for k,i in K_.items() if k.startswith(('upperarm','lowerarm','wrist','finger'))]].sum(1);B.T=_b['T'];B.N=_b['N']
cuerpo=lambda:B
