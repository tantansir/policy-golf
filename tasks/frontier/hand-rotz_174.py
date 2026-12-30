t=0
def play(o):
 global t;t+=1;e=o[6]*o[10]-o[3]*o[13];g=abs(e)>.1 and t<95;z=1j**(t/2)
 return[g and(e<0 or-1)*z.imag or 3*o[14]+.5+4*e,.35+g*(.15-z.real/2),0]+[-1]*8+[0]*9