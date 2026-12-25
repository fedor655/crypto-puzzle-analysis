import sys; sys.path.insert(0,"/home/claude/work")
from evmlib import *
from eth_utils import keccak
# selectors
def S(sig): return keccak(sig.encode())[:4]
REG={
 'lock':S('lock(address)'),'isLocked':S('isLocked(address)'),
 'register':S('registerChallenge(address,uint128)'),
 'isOpen':S('isOpenChallenge(address)'),'claim':S('claim(address)'),
 'fund':S('fund()'),'getBal':S('getBalance()'),'getPrize':S('getPrizeAmount(address)'),
}
GAME={'isSolved':S('isSolved()'),'move':S('moveField(uint256)'),'getBoard':S('getBoard(uint256)')}
def a32(addr): return bytes.fromhex(addr[2:].rjust(64,'0'))
def u(x): return x.to_bytes(32,'big')

e=new_evm()
ADMIN=DEPLOYER
# registry init(admin, lock_deposit) payable
reg=e.deploy(ADMIN, binhex("BountyRegistry")+a32(ADMIN)+u(10**16))  # deposit 0.01 eth
print("registry",reg)
# deploy a game with the registry as lock_validator, UNSOLVABLE board
game=e.deploy(ADMIN, binhex("Game")+a32(reg)+u(UNSOLVABLE))
print("game",game)
# admin registers challenge with prize 0.25 eth
ok,o=call(e,reg,REG['register']+a32(game)+u(25*10**16//100), caller=ADMIN)
print("register ok",ok, "" if ok else o[:120])
# fund registry with 1 eth
e.set_balance(ADMIN,10**20)
ok,o=call(e,reg,REG['fund'],caller=ADMIN)  # fund() is payable but pyrevm call has no value; set balance directly
e.set_balance(reg,10**18)
ok,o=call(e,reg,REG['getBal']); print("reg balance", int.from_bytes(o,'big') if ok else o)
# PLAYER locks (needs value = deposit). pyrevm message_call value?
PLAYER=CALLER
# lock requires ctx.value()>=deposit. Need to send value. Use message_call with value via set_tx? 
# pyrevm message_call signature: try with value kwarg
try:
    out=e.message_call(caller=PLAYER,to=reg,calldata=REG['lock']+a32(game),value=10**16)
    print("lock with value ok", bytes(out))
except Exception as ex:
    print("lock err:", str(ex)[:200])
# check locked
ok,o=call(e,reg,REG['isLocked']+a32(game)); print("isLocked", int.from_bytes(o,'big') if ok else o)
ok,o=call(e,game,GAME['isSolved']); print("game isSolved", int.from_bytes(o,'big') if ok else o)
# claim (should revert: not solved)
try:
    out=e.message_call(caller=PLAYER,to=reg,calldata=REG['claim']+a32(game))
    print("CLAIM SUCCEEDED (unexpected!)", bytes(out))
except Exception as ex:
    print("claim reverted (expected):", str(ex)[:150])

print("\n--- positive control: a SOLVED game pays out ---")
e2=new_evm()
reg2=e2.deploy(ADMIN, binhex("BountyRegistry")+a32(ADMIN)+u(10**16))
gsolved=e2.deploy(ADMIN, binhex("Game")+a32(reg2)+u(SOLVED))  # SOLVED board
call(e2,reg2,REG['register']+a32(gsolved)+u(25*10**16//100),caller=ADMIN)
e2.set_balance(reg2,10**18)
ok,o=call(e2,gsolved,GAME['isSolved']); print("solved game isSolved", int.from_bytes(o,'big'))
e2.message_call(caller=PLAYER,to=reg2,calldata=REG['lock']+a32(gsolved),value=10**16)
bal_before=e2.get_balance(PLAYER)
try:
    e2.message_call(caller=PLAYER,to=reg2,calldata=REG['claim']+a32(gsolved))
    bal_after=e2.get_balance(PLAYER)
    print("CLAIM on solved game SUCCEEDED; player balance delta =", (int(bal_after)-int(bal_before)))
    print("=> registry pays IFF isSolved()==true. The only gate is a solved board.")
except Exception as ex:
    print("claim on solved game reverted (would be a harness bug):", str(ex)[:150])
