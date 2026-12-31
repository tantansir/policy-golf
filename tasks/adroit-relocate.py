p=0
def play(o):global p;e=o[30:33];g=.7-99*e@e;e=o[33:36]if o[13]>.7else e;x,y,z=85*e-75*p;p=e;z=e[2]-e@e;return[x,-9*z,-y,z+.1,0,-.3]+[g]*24