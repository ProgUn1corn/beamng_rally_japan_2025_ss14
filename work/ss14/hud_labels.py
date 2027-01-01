from hud_ocr import *
# Labels for whole-number speed clusters, manually read from both HUD positions.
a=np.fromstring("""66 67 65 38 69 64 68 86 85 70 46 57 72 59
87 62 74 71 54 52 40 41 43 44 45 79 84 63
56 49 32 35 42 48 55 77 82 60 76 81 37 39
50 30 34 61 75 78 80 83 47 51 53 58 73 88
89 90 91 92 93 94 95 96 31 33 36 62""",dtype=int,sep=' ')
b=np.fromstring("""65 66 71 70 69 68 56 67 74 72 55 80 73 78
76 77 54 79 75 63 64 53 57 82 87 81 58 89
61 88 85 60 84 90 59 83 86 51 62 91 52 92
50 49 48 36 93 94 45 95 47 37 43 46 99 97
44 98 96 101 41 100 102 42 106 40 38 35 116 115
104 118 39 114 108 113 109 117 119 105 103 107 111 112
121 16 110 12 122 24 120 15 34 125 13 19 31 20
32 123 14 18 128 26 22 124 17 28 23 29 21 132
147 129 33 133 149 126 144 131 11 27 25 143 150 148
127 140 145 146 130 30 136 139 141 142 134 138 151 10
137 175 135 172 165 168 162 170 173 174 9 161 171 166
169 163 167 160 164 154 158 159 152 176 8 156 157 155
153 178 182 180 50 177 181 51 179 183 184""",dtype=int,sep=' ')
def classify(i):
    t,h,k,r=hud(i)
    v=np.full(len(t),-1); confidence=np.zeros(len(t));ix=np.zeros(len(t),int)
    for key,tags,fn in [(0,a,'a'),(1,b,'b')]:
        mask=k==key
        if not mask.any():continue
        s=normalize(h[mask,:,86:103]) @ normalize(np.load('speed_'+fn+'.npy')[:len(tags)]).T
        idx=s.argmax(axis=1)
        v[mask]=tags[idx]
        ix[mask]=idx
        confidence[mask]=s.max(axis=1)
    v[confidence<.965]=-1
    return t,v,k,ix,confidence
if __name__=='__main__':
    import collections
    print([i for i in range(8,185) if i not in b],[(k,v) for k,v in collections.Counter(b).items() if v>1])
    for i in range(8):
        t,v,k,ix,q=classify(i)
        print(i,'missing',np.count_nonzero(v<0),'max',v.max(),'step',abs(np.diff(v[v>=0])).max(), 'start',v[:80:5])
        print('abnormal',collections.Counter((int(k[j]),int(ix[j]),int(v[j]))for j in np.where((np.abs(np.diff(v))>8)&(v[:-1]>0)&(v[1:]>0))[0]).most_common(8))

