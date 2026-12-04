import numpy as np
from math import comb
from scipy.stats import beta
from scipy import integrate
def dpfast(n,T,p,delta=0.0):
    R=np.zeros((n+1,T+1)); Q=np.zeros((n+1,T+1)); C=np.ones((n+1,T+1))
    if delta>0:
        B=[[comb(k,j)*(1-delta)**j*delta**(k-j) for j in range(k+1)] for k in range(n+1)]
    g=np.linspace(0,1,401)
    for tau in range(1,T+1):
        if delta>0:
            Rb=[sum(B[k][j]*R[j,tau-1] for j in range(k+1)) for k in range(n+1)]
            Qb=[sum(B[k][j]*Q[j,tau-1] for j in range(k+1)) for k in range(n+1)]
        else: Rb=R[:,tau-1]; Qb=Q[:,tau-1]
        for m in range(1,n+1):
            R1,Q1,R2,Q2=Rb[m-1],Qb[m-1],Rb[m],Qb[m]
            A=(2+p*R1+p*Q1)*m/(m+1); Bc=1+p*Q1
            J=lambda c: A*(1-c**(m+1))-Bc*(1-c**m)+p*(R2+Q2)*c**(m+1)-p*Q2*c**m
            vals=J(g); c=g[vals.argmax()]
            den=(m+1)*(A-p*(R2+Q2))
            if den>0:
                cs=m*(Bc-p*Q2)/den
                if 0<=cs<=1 and J(cs)>=J(c): c=cs
            R[m,tau]=J(c); C[m,tau]=c; Q[m,tau]=(1-c**m)*(1+p*Q1)+c**m*p*Q2
    return R,Q,C
_cache={}
def commit(n,T,p):
    s=0.0
    for t in range(1,min(n,T)+1):
        d=beta(n-t+1,t); s+=p**(t-1)*integrate.quad(lambda x:(2*x-1)*d.pdf(x),0.5,1)[0]
    return s
