"""Capture local BeamNG views for level selection and the private comparison page."""
from passage_views import *
from pathlib import Path
from shutil import copyfile
import sys

picks={'extra_preview':'cv_22','spawn_default':'cv_s5','ss14_south':'cv_d4',
       'ss14_donut':'cv_o2','ss14_bank':'cv_b6','ss14_bridge':'cv_t1','ss14_regroup':'cv_r3'}
also=['cv_s4','cv_13','cv_16','cv_d6','cv_o3','cv_t2','cv_b4','cv_s7','cv_19','cv_23']
verify=[['cleanup_ramp',-67.,301.,20.,-77.,279.,13.32,55],
 ['cleanup_north',38.,508.,43.,26.,446.,12.31,58],
 ['cleanup_south',-24.,-137.,33.,-27.,-60.,12.31,54],
 ['cleanup_start',-173.,-431.,22.,-203.,-447.,9.47,61],
 ['cleanup_301',-153.,-155.,25.,-140.,-177.,12.,51],
 ['cleanup_west',-87.,399.,41.,-153.,322.,13.,54],
 ['cleanup_flood',-29.,267.,47.,-73.,311.,13.,54],
 ['cleanup_town',-149.,-277.,35.,-158.,-154.,12.,57],
 ['cleanup_house',-87.,101.,28.,-116.,142.,12.,57],
 ['cleanup_ball',-15.,363.,22.,-49.,473.,13.,53]]
if __name__=='__main__':
    if '--select' in sys.argv:
        from shots import q
        for name,source in picks.items():copyfile(q/(source+'.jpg'),name+'.jpg')
    else:
        v={s[0]:s for s in shots+vis+views}
        output=[v[s][:8]+[2] for s in list(picks.values())+also]+[camera(i,1) for i in range(len(places))]+verify
        write('delivery_views',output)
        print(len(output),'cameras')
