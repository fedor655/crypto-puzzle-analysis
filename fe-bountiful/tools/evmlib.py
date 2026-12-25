# My own harness. Deploys fe-compiled contracts in a local EVM (pyrevm) and
# provides a reference 15-puzzle model for differential testing.
from pyrevm import EVM
import json, os
from eth_utils import keccak, to_checksum_address
OUT="/home/claude/bountiful/contracts/out"
def binhex(name):
    return bytes.fromhex(open(f"{OUT}/{name}.bin").read().strip())
def sel(sig): return keccak(sig.encode())[:4]
def enc_addr(a): return bytes.fromhex(a[2:].rjust(64,'0'))
def enc_u(x): return x.to_bytes(32,'big')
DEPLOYER="0x00000000000000000000000000000000000000AA"
CALLER  ="0x00000000000000000000000000000000000000BB"
UNSOLVABLE=0x0EFDCBA987654321
SOLVED=0x0FEDCBA987654321

def new_evm():
    e=EVM()
    e.set_balance(DEPLOYER,10**24); e.set_balance(CALLER,10**24)
    return e
def deploy(e, name, args=b""):
    addr=e.deploy(DEPLOYER, binhex(name)+args)
    return addr
def call(e, to, data, caller=CALLER):
    try:
        out=e.message_call(caller=caller, to=to, calldata=data)
        return True, bytes(out) if out is not None else b""
    except Exception as ex:
        return False, str(ex)

# ---- reference model (board packed 4 bits/cell) ----
def cell(b,i): return (b>>(i*4))&0xF
def setc(b,i,v): s=i*4; return (b & ~(0xF<<s)) | (v<<s)
def emptyidx(b):
    e=16
    for i in range(16):
        if cell(b,i)==0: e=i
    return e
def adjacent(a,c):
    ra,ca=a//4,a%4; rb,cb=c//4,c%4
    rd=abs(ra-rb); cd=abs(ca-cb)
    return (rd==1 and cd==0) or (rd==0 and cd==1)
def ref_move(b, idx):
    if idx>15: return False,b
    e=emptyidx(b)
    if e>15 or not adjacent(e,idx): return False,b
    v=cell(b,idx); nb=setc(b,idx,0); nb=setc(nb,e,v)
    return True,nb
def is_solved(b): return b==SOLVED

GAMES_1D=["Game","GameEnum","GameBitboard","GameTrait","GameNested","GameMonadic"]

if __name__=="__main__":
    e=new_evm()
    val=deploy(e,"DummyLockValidator", enc_u(0))  # revert_on_validate=false
    print("validator",val)
    g=deploy(e,"Game", enc_addr(val)+enc_u(UNSOLVABLE))
    print("game",g)
    # read board via getBoard
    s=sel("getBoard(uint256)")
    board=0
    for i in range(16):
        ok,out=call(e,g,s+enc_u(i))
        board |= int.from_bytes(out,'big')<<(i*4)
    print("board hex",hex(board),"== UNSOLVABLE",board==UNSOLVABLE)
    ok,out=call(e,g,sel("isSolved()"))
    print("isSolved",int.from_bytes(out,'big'))
    # try a legal move: empty at 15, neighbors 11,14. move 14
    ok,out=call(e,g,sel("moveField(uint256)")+enc_u(14))
    print("move 14 ok",ok, out if not ok else "")
    ok,out=call(e,g,sel("moveField(uint256)")+enc_u(0))
    print("move 0 (illegal) ok",ok)
