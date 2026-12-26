# Trace the clue-3 "wasd" pointer-grid walks and compare to the beach-sand worked examples.
# grid[y][x] = (value, dir)  with x=col(0..9 left->right), y=row(0..9 top->bottom)
U,D,L,R='U','D','L','R'
ST='*'
grid = [
 [(7,D),(5,R),(2,R),(8,D),(3,D),(1,R),(5,D),(7,L),(4,D),(1,L)],   # y0
 [(2,R),(4,R),(1,U),(3,ST),(5,R),(5,D),(6,D),(6,D),(2,L),(1,D)],  # y1  star@ (3,1) label3
 [(3,D),(6,R),(3,R),(1,R),(4,D),(7,D),(6,D),(1,U),(8,L),(3,L)],   # y2
 [(3,R),(5,R),(5,R),(3,U),(5,R),(2,D),(1,L),(3,D),(2,U),(1,D)],   # y3
 [(1,U),(6,R),(3,R),(3,D),(1,L),(4,U),(1,ST),(4,U),(2,D),(9,L)],  # y4  star@ (6,4) label1
 [(2,R),(3,U),(3,U),(3,U),(4,U),(3,D),(2,D),(4,D),(4,U),(6,R)],   # y5
 [(5,U),(5,U),(4,R),(3,D),(3,L),(5,L),(3,L),(2,R),(6,L),(6,U)],   # y6
 [(2,R),(4,R),(3,U),(5,R),(2,U),(4,L),(2,D),(2,L),(5,U),(4,U)],   # y7
 [(1,D),(4,U),(2,ST),(4,R),(4,U),(4,R),(2,L),(3,U),(4,ST),(8,L)], # y8  star@ (2,8) label2, (8,8) label4
 [(9,R),(4,U),(6,U),(2,L),(2,U),(3,L),(6,L),(1,R),(4,L),(4,U)],   # y9
]
stars = {(3,1):3,(6,4):1,(2,8):2,(8,8):4}
DELTA={U:(0,-1),D:(0,1),L:(-1,0),R:(1,0)}

def cell(x,y): return grid[y][x]

def walk(sx,sy,maxjumps=12):
    x,y=sx,sy
    jumps=[]
    for _ in range(maxjumps):
        v,d=cell(x,y)
        if d==ST:
            jumps.append(('STAR',(x,y),stars[(x,y)]))
            break
        dx,dy=DELTA[d]
        crossed=[]
        nx,ny=x,y
        ok=True
        for step in range(1,v+1):
            nx,ny=x+dx*step,y+dy*step
            if not(0<=nx<10 and 0<=ny<10):
                ok=False; break
            if (nx,ny) in stars:
                crossed.append((stars[(nx,ny)],(nx,ny),step))
        jumps.append(dict(frm=(x,y),val=v,dir=d,to=(nx,ny),off=not ok,crossed=crossed))
        if not ok: break
        x,y=nx,ny
    return jumps

for start in [(1,4),(3,0),(5,6)]:
    print("="*60)
    print("START",start,"cell",cell(*start))
    js=walk(*start)
    for i,j in enumerate(js):
        print(" ",i,j)
