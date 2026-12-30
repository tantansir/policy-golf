from cmath import*
def play(e):
 r=exp(1j*e[4]);b=e[2]+1j*e[3]+45j*r;V=(e[0]+1j*e[1]-b)/r
 return max(((N:=((p-((362+45j+p)*1j**.5-b)/r)/n).real)*(3-abs(d:=phase((p+27*n)/V))),(z:=b+r*(p+n*(15-N)if abs((V-p)/n-20)<9 else p+27*n if d*d<.06 else 99*V/abs(V)*exp(1j*tanh(d)))).real,z.imag)for s in(1,-1)for p,n in((60*s-45j,-1j),(60*s-30j,s),(75j,1j)))[1:]