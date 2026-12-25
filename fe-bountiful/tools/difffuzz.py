import sys; sys.path.insert(0,"/home/claude/work")
from evmlib import *
from eth_utils import keccak

MF1=sel("moveField(uint256)")
GB1=sel("getBoard(uint256)")
ISS=sel("isSolved()")
MF2=sel("moveField(uint256,uint256)")
GB2=sel("getBoard(uint256,uint256)")

def read_board_1d(e,g):
    b=0
    for i in range(16):
        ok,out=call(e,g,GB1+enc_u(i))
        if not ok: return None
        b|=int.from_bytes(out,'big')<<(i*4)
    return b
def read_board_2d(e,g):
    b=0
    for i in range(16):
        ok,out=call(e,g,GB2+enc_u(i//4)+enc_u(i%4))
        if not ok: return None
        b|=int.from_bytes(out,'big')<<(i*4)
    return b
def solved(e,g):
    ok,out=call(e,g,ISS)
    return ok and int.from_bytes(out,'big')==1

def fresh():
    e=new_evm()
    val=deploy(e,"DummyLockValidator",enc_u(0))
    gs={n:deploy(e,n,enc_addr(val)+enc_u(UNSOLVABLE)) for n in GAMES_1D}
    g2=deploy(e,"Game2D",enc_addr(val)+enc_u(UNSOLVABLE))
    return e,gs,g2

# ---------- Phase A: every first move, clean encoding ----------
print("=== Phase A: every first-move index 0..255 (clean) ===")
anomalies=0
for idx in range(256):
    e,gs,g2=fresh()
    refok,nb=ref_move(UNSOLVABLE,idx)
    for n,g in gs.items():
        ok,_=call(e,g,MF1+enc_u(idx))
        b=read_board_1d(e,g)
        if ok!=refok:
            print(f"  ACCEPT DIVERGE {n} idx={idx} got_ok={ok} ref={refok}"); anomalies+=1
        if b!=nb:
            print(f"  BOARD DIVERGE {n} idx={idx} b={hex(b)} nb={hex(nb)}"); anomalies+=1
        if solved(e,g):
            print(f"  *** SOLVED {n} idx={idx} ***"); anomalies+=1
    # 2d
    ok,_=call(e,g2,MF2+enc_u(idx//4)+enc_u(idx%4))
    b=read_board_2d(e,g2)
    if ok!=refok: print(f"  ACCEPT DIVERGE Game2D idx={idx} got={ok} ref={refok}"); anomalies+=1
    if b!=nb: print(f"  BOARD DIVERGE Game2D idx={idx}"); anomalies+=1
    if solved(e,g2): print(f"  *** SOLVED Game2D idx={idx} ***"); anomalies+=1
print("phase A anomalies:",anomalies)

# ---------- Phase B: raw calldata first-move edge cases (1D) ----------
print("=== Phase B: raw calldata edge cases (first move) ===")
raws=[]
# selector only (no arg)
raws.append(("sel-only", MF1))
# selector + short args of various lengths
for L in (1,2,4,8,16,31):
    raws.append((f"sel+{L}bytes-of-14", MF1+(14).to_bytes(32,'big')[:L]))
# selector + arg + extra trailing bytes
raws.append(("sel+arg14+trailing", MF1+enc_u(14)+b"\xff"*32))
raws.append(("sel+arg14+1trail", MF1+enc_u(14)+b"\x01"))
# arg with dirty high bits but low nibble legal (14)
for hb in (1<<4,1<<8,1<<64,1<<128,1<<255):
    raws.append((f"dirty+{hb.bit_length()}", MF1+enc_u(hb|14)))
# arg exactly 14 and 11 (legal) as controls
raws.append(("clean-14",MF1+enc_u(14)))
bb=0
for tag,cd in raws:
    e,gs,g2=fresh()
    line=[]
    for n,g in gs.items():
        ok,_=call(e,g,cd)
        b=read_board_1d(e,g); sv=solved(e,g)
        line.append(f"{n}:{'OK' if ok else 'rv'}{'/SOLVED' if sv else ''}")
        if sv: print(f"  *** SOLVED {n} via {tag} ***"); bb+=1
    print(f"  {tag:22} "+" ".join(line))
print("phase B solved-hits:",bb)
