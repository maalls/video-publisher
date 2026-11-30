import struct, zlib
class N:
    __slots__=('name','props','kids')
    def __init__(s,n): s.name=n; s.props=[]; s.kids=[]
def parse(path):
    d=open(path,'rb').read(); ver=struct.unpack_from('<I',d,23)[0]; assert ver>=7500
    pos=27; root=N('root')
    def node(pos):
        end,np_,pl,nl=struct.unpack_from('<QQQB',d,pos); 
        if end==0: return None,pos+25
        name=d[pos+25:pos+25+nl].decode(); p=pos+25+nl; n=N(name)
        for _ in range(np_):
            t=chr(d[p]); p+=1
            if t=='Y': n.props.append(struct.unpack_from('<h',d,p)[0]); p+=2
            elif t=='C': n.props.append(d[p]); p+=1
            elif t=='I': n.props.append(struct.unpack_from('<i',d,p)[0]); p+=4
            elif t=='F': n.props.append(struct.unpack_from('<f',d,p)[0]); p+=4
            elif t=='D': n.props.append(struct.unpack_from('<d',d,p)[0]); p+=8
            elif t=='L': n.props.append(struct.unpack_from('<q',d,p)[0]); p+=8
            elif t in 'SR':
                l=struct.unpack_from('<I',d,p)[0]; p+=4; b=d[p:p+l]; p+=l
                n.props.append(b.decode('latin1') if t=='S' else b)
            else:
                ln,enc,cl=struct.unpack_from('<III',d,p); p+=12; raw=d[p:p+cl]; p+=cl
                if enc: raw=zlib.decompress(raw)
                fmt={'f':'f','d':'d','l':'q','i':'i','b':'b'}[t]
                n.props.append(struct.unpack('<%d%s'%(ln,fmt),raw))
        while p<end:
            k,p=node(p)
            if k: n.kids.append(k)
        return n,end
    while pos<len(d)-30:
        n,pos=node(pos)
        if n is None: break
        root.kids.append(n)
    return root
def find(n,name): return [k for k in n.kids if k.name==name]
