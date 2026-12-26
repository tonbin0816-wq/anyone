import json,sys,collections,math
from model2 import build
from dump3 import dur,val
LET='cdefgab'
KEYSHARP={'f','c'}
DOUBLE_AFTER={8,16,24,32,40,48,56,64,72}
REH={9:'A',17:'B',25:'C',33:'D',41:'E',49:'F',57:'G',65:'H',73:'I'}
def lily_name(step,alt):
    d=step+2; l=LET[d%7]; octv=4+d//7
    s=l+({0.5:'is',0:'',-0.5:'es'}[alt])
    marks="'"*(octv-3) if octv>=3 else ","*(3-octv)
    return s+marks
def group_chars(chars,font='OpusTextStd'):
    cs=sorted([c for c in chars if c[2]==font and c[1] in 'mfp'],key=lambda c:(round(c[3]),c[0]))
    out=[];cur=[]
    for c in cs:
        if cur and abs(c[3]-cur[-1][3])<1 and c[0]-cur[-1][0]<9: cur.append(c)
        else:
            if cur: out.append(cur)
            cur=[c]
    if cur: out.append(cur)
    return [(''.join(c[1] for c in g),g[0][0],g[-1][0]+7,g[0][3]) for g in out]
def main():
    syslist=build()
    elems=[]; bars=[]
    slurs=[]    # global slur list: dict(s=elemidx,e=elemidx,side=)
    pend_open=[]
    for si,s in enumerate(syslist):
        if 'multirest' in s:
            bars.append(dict(num=33,mrest=2,sys=si)); bars.append(dict(num=34,mrest=-1,sys=si)); continue
        T=s['T']; B=T+4*4.96
        sys_el=[]
        for b in s['bars']:
            bd=dict(num=b['num'],sys=si,els=[])
            ev=b['ev']
            acc=[e for e in ev if e[1]=='A']
            alt_mem={}
            for e in ev:
                if e[1]=='N':
                    x,_,step=e[0],e[1],e[2]
                    # accidental attach
                    shown=None
                    for a in acc:
                        if a[3]==step and 0<e[0]-a[0]<14 and a[0]>82: shown=a[2]
                    letter=LET[(step+2)%7]
                    if shown=='s': alt=0.5
                    elif shown=='n': alt=0
                    elif shown=='f': alt=-0.5
                    elif step in alt_mem: alt=alt_mem[step]
                    else: alt=0.5 if letter in KEYSHARP else 0
                    alt_mem[step]=alt
                    d,n=dur(e)
                    el=dict(kind='N',x=e[0],step=step,alt=alt,shown=shown,d=d,n=n,up=e[7],gid=e[10],bar=b['num'],sys=si,nb=e[4],half=e[3])
                elif e[1]=='R':
                    el=dict(kind='R',x=e[0],d=e[2],n=e[3],bar=b['num'],sys=si)
                else: continue
                el['idx']=len(elems); elems.append(el); bd['els'].append(el); sys_el.append(el)
            bars.append(bd)
        s['_els']=sys_el
    for bd in bars:
        if 'els' in bd and bd['els']: bd['els'][0]['first']=True
    # tuplets
    for bd in bars:
        if 'mrest' in bd: continue
        tot=sum(val(e['d'],e['n']) for e in bd['els'])
        s=syslist[bd['sys']]
        # find '3' texts within this bar x-range
        xs=[e['x'] for e in bd['els']]
        lo=min(xs)-8; hi=max(xs)+8
        threes=[t for t in s['txt'] if t[1]=='3' and lo<=t[0]<=hi]
        bd['tuplets']=[]
        for t in threes:
            xc=t[0]+2.5
            best=None
            for i in range(len(bd['els'])-2):
                g=bd['els'][i:i+3]
                if not all(e['d']==8 and e['n']==0 for e in g): continue
                mid=g[1]['x']+3
                dd=abs(mid-xc)
                if best is None or dd<best[0]: best=(dd,i)
            above = t[2] < (s['T']+2*4.96)
            bd['tuplets'].append((best[1],above,round(best[0],1)))
        exp=len(bd['tuplets'])*0.125
        if abs(tot-1.0-exp)>1e-6: print('!! bar sum mismatch',bd['num'],tot,exp)
    # beams: groups by gid
    gids=collections.defaultdict(list)
    for e in elems:
        if e['kind']=='N' and e['gid'] is not None: gids[(e['sys'],e['gid'])].append(e)
    for k,g in gids.items():
        g.sort(key=lambda e:e['idx'])
        g[0]['bstart']=True; g[-1]['bend']=True
        if len(g)<2: print('!! single-note beam group',g[0]['bar'])
    # slurs
    segs=[]
    for si,s in enumerate(syslist):
        if 'multirest' in s: continue
        sel=s['_els']; notes=[e for e in sel if e['kind']=='N']
        first=notes[0]['x']
        for c in s['curves']:
            if c['stroke'] and not c['fill']:
                p=c['path']; 
                y0=p[0][1][1]; c1=p[1][1][1]; c2=p[1][2][1]; y3=p[1][3][1]
                side='above' if (y0+3*c1+3*c2+y3)/8 < (y0+y3)/2 else 'below'
                openS=c['x0']<95
                openE=c['x1']>=546
                def near(xv):
                    return min(notes,key=lambda e:abs(e['x']+3.3-xv))
                st=None if openS else near(c['x0'])
                en=None if openE else near(c['x1'])
                segs.append(dict(sys=si,x0=c['x0'],x1=c['x1'],side=side,st=st,en=en,openS=openS,openE=openE))
    # chain open segments
    out=[]
    carry=[]
    for si in range(len(syslist)):
        ss=[g for g in segs if g['sys']==si]
        for g in ss:
            if g['openS']:
                # find carried
                cands=[c for c in carry]
                if not cands: print('!! open start without carry sys',si,g['x0']);continue
                # choose carried with same side
                m=[c for c in carry if c['side']==g['side']] or carry
                c0=m[0]; carry.remove(c0)
                g['st']=c0['st']; g['side']=c0['side']
            if g['openE']:
                carry.append(g)
            else:
                out.append(g)
    if carry: print('!! unresolved carry',len(carry))
    for g in out:
        if g['st'] is None or g['en'] is None: print('!! bad',g); continue
    sl=[dict(s=g['st']['idx'],e=g['en']['idx'],side=g['side']) for g in out if g['st'] and g['en']]
    # classify tie
    for q in sl:
        a=elems[q['s']];b=elems[q['e']]
        q['tie']= (q['e']==q['s']+1 and a['step']==b['step'] and a['kind']=='N')
    # --- 見た目の整理: 二重スラー除去 / タイにかかるスラー終端を延長 / スラー内タイは逆側へ ---
    seen=set(); ded=[]
    for q in sl:
        k=(q['s'],q['e'],q['side'],q['tie'])
        if k in seen: continue
        seen.add(k); ded.append(q)
    sl[:]=ded
    tiemap={q['s']:q for q in sl if q['tie']}
    for q in sl:
        if not q['tie']:
            while q['e'] in tiemap and tiemap[q['e']]['e']>q['e']:
                q['e']=tiemap[q['e']]['e']
    for t in sl:
        if t['tie']:
            for q in sl:
                if not q['tie'] and q['s']<=t['s'] and q['e']>=t['e'] and q['side']==t['side']:
                    t['side']='below' if t['side']=='above' else 'above'; break
    # dynamics / hairpins / accents
    dyn=collections.defaultdict(list); hairs=[]; 
    for si,s in enumerate(syslist):
        if 'multirest' in s: continue
        sel=s['_els']
        B=s['T']+4*4.96
        for (txt,x0,x1,y) in group_chars(s['chars']):
            # only those near this system's own area
            if not (B+3 < y < B+30): continue
            c=(x0+x1)/2
            e=min(sel,key=lambda e:abs(e['x']+3-c))
            dyn[e['idx']].append((txt,'below' if y>s['T'] else 'above'))
        hl=collections.defaultdict(list)
        for l in s['hair']:
            hl[(round(l['x0'],0),round(l['x1'],0))].append(l)
        for (x0,x1),ls in hl.items():
            a=min(sel,key=lambda e:abs(e['x']+3-x0))
            cand=[e for e in sel if e['x']<=x1]
            b=cand[-1]
            hairs.append((a['idx'],b['idx'],x0,x1))
    accents=collections.defaultdict(list)
    real=[(i,s) for i,s in enumerate(syslist) if 'multirest' not in s]
    seen=set()
    for si,s in real:
        B=s['T']+4*4.96
        for x,t,fn,y in s['chars']:
            if fn=='OpusStd' and t=='>' and (round(x,1),round(y,1)) not in seen:
                best=min(real,key=lambda p:abs(y-(p[1]['T']+9.92)) if p[1]['page']==s['page'] else 1e9)
                if best[0]!=si: continue
                seen.add((round(x,1),round(y,1)))
                notes=[e for e in s['_els'] if e['kind']=='N']
                e=min(notes,key=lambda e:abs(e['x']+3.3-(x+3.5)))
                hy=B-e['step']*4.96/2
                accents[e['idx']].append(('^' if y<hy else '_')+'\\accent')
    return syslist,elems,bars,sl,dyn,hairs,accents
def emit(syslist,elems,bars,sl,dyn,hairs,accents):
    starts=collections.defaultdict(list); ends=collections.defaultdict(list); ties={}
    layer_end={}
    # assign slur layers (0 normal, 1 phrasing) for overlapping non-tie slurs
    ordered=sorted([q for q in sl if not q['tie']],key=lambda q:(q['s'],-q['e']))
    active=[]
    for q in ordered:
        active=[a for a in active if a['e']>q['s']]   # slur ending exactly at start note can chain
        used={a['layer'] for a in active}
        q['layer']=0 if 0 not in used else 1
        if 1 in used and 0 in used: print('!! 3 layers at',elems[q['s']]['bar'])
        active.append(q)
    for q in sl:
        if q['tie']: ties[q['s']]=q['side']; continue
        starts[q['s']].append(q); ends[q['e']].append(q)
    hs=collections.defaultdict(list);he=collections.defaultdict(list)
    for a,b,x0,x1 in hairs: hs[a].append(1); he[b].append(1)
    lines=[]
    cur=[]
    # tuplet index per bar
    syscount=collections.Counter()
    out=[]
    sysbars=collections.defaultdict(list)
    def newsys(bd):
        n=bd['num']
        if 33<=n<=37: return 8
        if 38<=n<=40: return 9
        if 41<=n<=44: return 10
        return bd['sys'] if bd['sys']<8 or bd['sys']>10 else bd['sys']
    for bd in bars: sysbars[newsys(bd)].append(bd)
    for si in sorted(sysbars):
        for bd in sysbars[si]:
            n=bd['num']
            if 'mrest' in bd:
                if bd['mrest']==2: out.append('  \\compressMMRests R1*2 | %% bars 33-34')
                continue
            toks=[]
            if n in REH: toks.append('\\mark "%s"'%REH[n])
            tup={i:(a) for i,a,_ in bd['tuplets']}
            els=bd['els']; i=0
            while i<len(els):
                e=els[i]
                if i in tup:
                    toks.append('\\once \\tuplet%s \\tuplet 3/2 {'%('Up' if tup[i] else 'Down'))
                    grp=els[i:i+3]; i+=3
                    toks.extend(tok(g,starts,ends,ties,dyn,hs,he,accents,True) for g in grp)
                    toks.append('}')
                    continue
                toks.append(tok(e,starts,ends,ties,dyn,hs,he,accents,False)); i+=1
            line='  '+' '.join(toks)+' | %% bar %d'%n
            out.append(line)
            if n==86: out.append('  \\bar "|."')
            elif n in DOUBLE_AFTER: out.append('  \\bar "||"')
        out.append('  \\break' if si!=max(sysbars) else '')
        if si==8: out.append('  \\pageBreak')
    return '\n'.join(out)
SWX={1:'swingTripText',44:'swingText',49:'swingTripText'}
def tok(e,starts,ends,ties,dyn,hs,he,accents,intup):
    d='%d'%e['d']+'.'*e['n']
    if e['kind']=='R': base='r'+d
    else:
        base=lily_name(e['step'],e['alt'])+('!' if e['shown'] else '')+d
    s=base
    i=e['idx']
    if e['kind']=='N' and e.get('first') and e['bar'] in SWX:
        s+="-\\tweak X-offset #%s -\\tweak outside-staff-priority ##f -\\tweak staff-padding #0 ^\\%s"%({1:'-4.33',44:'-4.33',49:'2.6'}[e['bar']],SWX[e['bar']])
    if i in ties: s+=('^~' if ties[i]=='above' else '_~')
    for q in ends[i]:
        s+= ')' if q['layer']==0 else '\\)'
    if e.get('bend'): s+=']'
    if i in he: s+='\\!'
    for (t,side) in dyn.get(i,[]): s+=('-\\tweak X-offset #-1.8 ' if (intup and e['bar']==76) else '')+'\\'+t
    for q in starts[i]:
        dirc='^' if q['side']=='above' else '_'
        s+= (dirc+'(') if q['layer']==0 else (dirc+'\\(')
    if e.get('bstart'): s+='['
    if i in hs: s+='\\<'
    for a in accents.get(i,[]): s+=a
    return s
if __name__=='__main__':
    syslist,elems,bars,sl,dyn,hairs,accents=main()
    print(len(elems),'elements',len(bars),'bars',len(sl),'slurs/ties',sum(1 for q in sl if q['tie']),'ties')
    print('dyn',{elems[k]['bar']:v for k,v in dyn.items()})
    print('accents',{elems[k]['bar']:v for k,v in accents.items()})
    print('hairs',[(elems[a]['bar'],elems[b]['bar']) for a,b,_,_ in hairs])
    body=emit(syslist,elems,bars,sl,dyn,hairs,accents).replace('%% bars','% bars')
    hdr='altoTwo = {\n  \\clef treble\n  \\key d \\major\n  \\time 4/4\n  \\once \\override Score.MetronomeMark.extra-offset = #\'(0 . 6.0)\n  \\tempo 4 = 124\n'
    open('/home/user/anyone/score/alto2_music.ily','w').write('% 自動生成: tools/gen_alto2.py (原譜PDFのベクトルデータから)\n'+hdr+body+'\n}\n')
