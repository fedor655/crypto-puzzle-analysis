import sys, random; sys.path.insert(0,"/home/claude/work")
from evmlib import *
MF1=sel("moveField(uint256)"); GB1=sel("getBoard(uint256)"); ISS=sel("isSolved()")
MF2=sel("moveField(uint256,uint256)"); GB2=sel("getBoard(uint256,uint256)")

def rb1(e,g):
    b=0
    for i in range(16):
        ok,o=call(e,g,GB1+enc_u(i))
        if not ok: return None
        b|=int.from_bytes(o,'big')<<(i*4)
    return b
def rb2(e,g):
    b=0
    for i in range(16):
        ok,o=call(e,g,GB2+enc_u(i//4)+enc_u(i%4))
        if not ok: return None
        b|=int.from_bytes(o,'big')<<(i*4)
    return b
def solved(e,g):
    ok,o=call(e,g,ISS); return ok and int.from_bytes(o,'big')==1
def mv_cd(name, idx):
    return (MF2+enc_u(idx//4)+enc_u(idx%4)) if name=="Game2D" else (MF1+enc_u(idx))
def rb(name,e,g):
    return rb2(e,g) if name=="Game2D" else rb1(e,g)

e=new_evm()
val=deploy(e,"DummyLockValidator",enc_u(0))
contracts={}
for n in GAMES_1D: contracts[n]=deploy(e,n,enc_addr(val)+enc_u(UNSOLVABLE))
contracts["Game2D"]=deploy(e,"Game2D",enc_addr(val)+enc_u(UNSOLVABLE))
NAMES=list(contracts)

import os; random.seed(int(os.environ.get("SEED","999")))
ref=UNSOLVABLE
STEPS=2500
anomalies=0
for step in range(STEPS):
    # test all 16 moves from current ref board on every contract
    for name in NAMES:
        g=contracts[name]
        for idx in range(16):
            refok,refnb=ref_move(ref,idx)
            sid=e.snapshot()
            ok,_=call(e,g,mv_cd(name,idx))
            if ok!=refok:
                b=rb(name,e,g)
                print(f"[ACCEPT DIVERGE] {name} step{step} board={hex(ref)} idx={idx} got_ok={ok} ref_ok={refok} newboard={hex(b) if b else None}")
                anomalies+=1
            elif ok:
                if solved(e,g) and not is_solved(refnb):
                    b=rb(name,e,g)
                    print(f"[*** SOLVED EXPLOIT ***] {name} step{step} board={hex(ref)} idx={idx} -> {hex(b)}")
                    anomalies+=1
                else:
                    b=rb(name,e,g)
                    if b!=refnb:
                        print(f"[BOARD DIVERGE] {name} step{step} board={hex(ref)} idx={idx} got={hex(b)} ref={hex(refnb)}")
                        anomalies+=1
            e.revert(sid)
    # advance: pick a random legal move, apply to all + ref
    legal=[i for i in range(16) if ref_move(ref,i)[0]]
    idx=random.choice(legal)
    for name in NAMES:
        call(e,contracts[name],mv_cd(name,idx))
    _,ref=ref_move(ref,idx)
    if step%250==0:
        # integrity: contracts match ref board
        bad=[n for n in NAMES if rb(n,e,contracts[n])!=ref]
        print(f"  step {step} ref={hex(ref)} anomalies={anomalies} lockstep_bad={bad}")
print("DONE steps",STEPS,"anomalies",anomalies)
