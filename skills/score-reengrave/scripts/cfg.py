import os
PART=os.environ.get('PART','alto2')
CFG={
 'alto1':dict(pages=(8,9),key='d \\major',keysharp={'f','c'},label='Alto Saxophone 1',var='altoOne',out='alto1',chords=True),
 'alto2':dict(pages=(10,11),key='d \\major',keysharp={'f','c'},label='Alto Saxophone 2',var='altoTwo',out='alto2',chords=False),
 'tenor':dict(pages=(12,13),key='g \\major',keysharp={'f'},label='Tenor Saxophone',var='tenorSax',out='tenor',chords=False),
 'bari':dict(pages=(14,15),key='d \\major',keysharp={'f','c'},label='Baritone Saxophone',var='bariSax',out='bari',chords=False),
 'soprano':dict(pages=(0,1),pdf='/home/user/anyone/score/soprano_orig.pdf',key='g \\major',keysharp={'f'},label='Soprano Saxophone',var='sopranoSax',out='soprano',chords=False),
}
C=CFG[PART]
