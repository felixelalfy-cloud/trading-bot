from static import *
for nm,kw in [('static $750 15d',dict(ndays=15)),('static $500 21d',dict(risk=500,ndays=21)),('static $625 21d',dict(risk=625,ndays=21)),('trailing $750 21d',dict(static=False,ndays=21))]:
    print('%-22s %s %s %s'%(nm,sim(a,b,starts,**kw),sim(a,b,e,**kw),sim(a,b,l,**kw)))
