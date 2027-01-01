"""Estimate the start from the side photograph and the first frames in ref/.

External photo: https://minkara.carview.co.jp/userid/563049/blog/48756433/
Second SS14 picture (image ends 418abdb6d0), 960 x 720, x shifted +160.
All readings are in pixels. Photograph is not stored or included in the map.
The post pitches, lateral position, camera intrinsics and distortion are
estimates. The scan reports sensitivity, not survey accuracy.
"""
import numpy as np
from scipy.optimize import least_squares

def vp(x,k=None):
    if k is None:k=np.arange(len(x))
    a,b,c=least_squares(lambda p:p[0]-p[1]/(k+p[2])-x,
        [1350.,9600.,8.] if x[0]<x[-1] else [1140.,-4000.,6.],loss='soft_l1').x
    return a,b,c
def measure():
    # The pier and the white guard are parallel to the kerb. There is a
    # tree in front of the fourth gap. Fill no data behind the trunk.
    a,b,c=vp(np.array([247.,360.,456.,535.,656.,704.,747.]),np.array([0,1,2,3,5,6,7]))
    print('Street vanishing x',a,'S scale in pixel*m',b*2)
    print('Length between white posts at stair toes and pier',b*2*(1./(a-734.)-1./(a-361.)))
    # Project the car nose back onto the line of the white railing.
    # Y measures depth toward school, X points west along the street.
    # sin^2(heading)/(focal_length*Y) is the projective inverse-depth scale.
    f,d,px,pitch=np.meshgrid([690.,760.,838.,904.],[1.25,1.50,1.75],[938.,942.,946.],[1.96,2.00,2.04])
    scale=b*pitch;cot=(a-640.)/f
    y=scale/(f*(1+cot*cot))
    dy=3.91+d
    station=scale*((1-dy/y)/(a-px)-1./(a-734.))+dy*cot
    print('Bumper west of pier for the assumed geometry (m)',np.percentile(station,[0,25,50,75,100]).round(2))
    # Additional check. The camera sees both the lit lamp and the foot of
    # the southern stairs ahead of it. Project the rows independently.
    a,b,c=vp(np.array([1848.,1742.,1662.,1604.,1551.,1514.]))
    print('i20 deck camera to nearest visible school-side post (rough, m)',round(2*c,1))
    print('i20 deck camera to school rail beside the stair (rough, m)',round(2*b/(a-1644.),1))
    # The brown rails in the foreground have longer spans.
    a,b,c=vp(np.array([581.,775.,877.,932.,970.,1000.,1022.,1042.]))
    print('i20 to brown post at lamp (rough, m)',round(3*b/(a-775.),1))
if __name__=='__main__':measure()

