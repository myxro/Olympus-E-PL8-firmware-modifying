import sys, json
S='/path/to/workspace'
sys.path.insert(0,S+'/handoff/epl8_toolkit'); sys.path.insert(0,'/path/to/workspace/w/frame45')
from epl8fw import container
import build_frames as BF
d=open(S+'/p74/sd_p74/DCOLYMP/E1269999.BIN','rb').read(); bl=container.parse(d)
m=bytearray(bl[0].payload); com=bytearray([b for b in bl if b.kind==0x106][0].payload)
rep=BF.apply(m,com)
assert bytes(m[0x194cb0:0x194cb8]) == bytes.fromhex('f8bc5e28c0f8c401'); m[0x194cb4] = 0x80   # p105: Polaroid date on the settings line
open('/path/to/workspace/w/frame45/main_test.bin','wb').write(m); open('/path/to/workspace/w/frame45/com_test.bin','wb').write(com)
syms={k:v for k,v in rep['syms'].items() if not k.startswith('.')}
json.dump(dict(syms=syms),open('/path/to/workspace/w/frame45/syms.json','w'))
print({k:v for k,v in rep.items() if k!='syms'})
json.dump([list(r) for r in BF.LAST_ROWS], open('/path/to/workspace/w/frame45/rows.json','w'))
