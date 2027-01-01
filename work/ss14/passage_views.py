from west_detail import *
from fabric import xyz
from west_tunnel import axis,pavement
views=[x for x in vis if x[0] in 'cr_d cr_e cr_f cr_a cr_o cr_n cr_k cr_j cr_q cr_l'.split()]
for direction in (-1.,1.):
    for v in (-35.,-19.,-12.,-3.,6.):
        v=v*direction
        a=xyz(br(axis(v),v),pavement(v)+1.52)
        y=v+direction*15.
        b=xyz(br(axis(y),y),pavement(y)+1.31)
        views.append(['low_'+str(len(views)),*a,*b,62])
for name,st,d in [('w1',54,1.3),('w2',105,1.35),('w3',170,0.),('w4',261,1.53),('w5',393,1.53),('w6',484,1.48),('w7',580,1.44),('w8',675,1.42),('w9',776,1.51)]:
    views.append(driving(name,main,st,d,e=36,h=1.2,fov=56))
views+=[['inside_west',-170.,218.,21.,-124.,216.,17.4,49],['slope_b',-109.,300.,25.,-108.,227.,16.,43],['cv_21',-7.,115.,41.,170.,216.,21.,41],
  ['cv_22',-43.,157.,44.,165.,200.,21.,34],['cv_23',39.,115.,43.,165.,225.,23.,41],
  ['cv_24',29.,98.,38.,161.,217.,24.,39],['cv_25',156.,67.,24.,43.,239.,24.,38],
  ['cv_26',151.,297.,55.,128.,209.,16.,49],['cv_27',133.,61.,26.,155.,195.,22.,49]]
if __name__=='__main__':write('passage_views',views)
