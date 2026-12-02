# Computes sequence-derived properties of the three coat proteins from RBPs.csv.
# Pure python/numpy/pandas; no Biopython. pI uses two pKa sets (EMBOSS, Lehninger) -> report a range.
import pandas as pd, numpy as np, itertools, json
rb=pd.read_csv('/mnt/user-data/uploads/RBPs.csv')
mass={'G':57.02146,'A':71.03711,'S':87.03203,'P':97.05276,'V':99.06841,'T':101.04768,'C':103.00919,'L':113.08406,'I':113.08406,'N':114.04293,'D':115.02694,'Q':128.05858,'K':128.09496,'E':129.04259,'M':131.04049,'H':137.05891,'F':147.06841,'R':156.10111,'Y':163.06333,'W':186.07931}
avg={'G':57.0519,'A':71.0788,'S':87.0782,'P':97.1167,'V':99.1326,'T':101.1051,'C':103.1388,'L':113.1594,'I':113.1594,'N':114.1038,'D':115.0886,'Q':128.1307,'K':128.1741,'E':129.1155,'M':131.1926,'H':137.1411,'F':147.1766,'R':156.1875,'Y':163.1760,'W':186.2132}
kd={'A':1.8,'R':-4.5,'N':-3.5,'D':-3.5,'C':2.5,'Q':-3.5,'E':-3.5,'G':-0.4,'H':-3.2,'I':4.5,'L':3.8,'K':-3.9,'M':1.9,'F':2.8,'P':-1.6,'S':-0.8,'T':-0.7,'W':-0.9,'Y':-1.3,'V':4.2}
pk={'EMBOSS':dict(N=8.6,C=3.6,K=10.8,R=12.5,H=6.5,D=3.9,E=4.1,Cys=8.5,Y=10.1),
    'Lehninger':dict(N=9.69,C=2.34,K=10.5,R=12.4,H=6.0,D=3.86,E=4.25,Cys=8.3,Y=10.0)}
def charge(seq,ph,p):
    q=1/(1+10**(ph-p['N']))-1/(1+10**(p['C']-ph))
    for a,key,sgn in [('K','K',1),('R','R',1),('H','H',1)]:
        q+=seq.count(a)*sgn/(1+10**(ph-p[key]))
    for a,key in [('D','D'),('E','E'),('C','Cys'),('Y','Y')]:
        q-=seq.count(a)/(1+10**(p[key]-ph))
    return q
def pI(seq,p):
    lo,hi=0.0,14.0
    for _ in range(80):
        mid=(lo+hi)/2
        if charge(seq,mid,p)>0: lo=mid
        else: hi=mid
    return (lo+hi)/2
codon={}
bases='TCAG'; aas='FFLLSSSSYY**CC*WLLLLPPPPHHQQRRRRIIIMTTTTNNKKSSRRVVVVAAAADDEEGGGG'
for i,(a,b,c) in enumerate(itertools.product(bases,repeat=3)): codon[a+b+c]=aas[i]
def translate(nt): return ''.join(codon[nt[i:i+3]] for i in range(0,len(nt)-2,3))
def nw(a,b,ma=2,mm=-1,gap=-2):
    n,m=len(a),len(b); S=np.zeros((n+1,m+1)); T=np.zeros((n+1,m+1),int)
    S[:,0]=np.arange(n+1)*gap; S[0,:]=np.arange(m+1)*gap; T[1:,0]=1; T[0,1:]=2
    for i in range(1,n+1):
        for j in range(1,m+1):
            d=S[i-1,j-1]+(ma if a[i-1]==b[j-1] else mm); u=S[i-1,j]+gap; l=S[i,j-1]+gap
            S[i,j]=max(d,u,l); T[i,j]=[d,u,l].index(S[i,j])
    i,j=n,m; A=B=''
    while i>0 or j>0:
        t=T[i,j]
        if i>0 and j>0 and t==0: A=a[i-1]+A; B=b[j-1]+B; i-=1; j-=1
        elif i>0 and (j==0 or t==1): A=a[i-1]+A; B='-'+B; i-=1
        else: A='-'+A; B=b[j-1]+B; j-=1
    return A,B
def ident(a,b):
    A,B=nw(a,b); matches=sum(x==y and x!='-' for x,y in zip(A,B)); aligned=sum(x!='-' and y!='-' for x,y in zip(A,B))
    return matches,aligned,len(A),A,B

rows=[]
for _,r in rb.iterrows():
    s,w=r.aa_seq,r.wt_aa_seq
    row=dict(name=r['name'],protein=r['protein'],source_organism=r.source_organism,refseq=r.source_refseq,
      changes_from_wt=r.changes_from_wt,addgene_id=r.addgene_id,
      len_aa_used=len(s),len_aa_wt_in_file=len(w),len_nt=len(r.nt_seq),
      nt_translates_to_aa=(translate(r.nt_seq).rstrip('*')==s),
      MW_avg_Da_monomer=round(sum(avg[a] for a in s)+18.015,1),
      MW_avg_Da_dimer=round(2*(sum(avg[a] for a in s)+18.015),1),
      MW_avg_Da_wt_monomer=round(sum(avg[a] for a in w)+18.015,1),
      pI_EMBOSS_used=round(pI(s,pk['EMBOSS']),2),pI_Lehninger_used=round(pI(s,pk['Lehninger']),2),
      pI_EMBOSS_wt=round(pI(w,pk['EMBOSS']),2),pI_Lehninger_wt=round(pI(w,pk['Lehninger']),2),
      net_charge_pH7_0=round(charge(s,7.0,pk['EMBOSS']),2),net_charge_pH7_4=round(charge(s,7.4,pk['EMBOSS']),2),
      n_K=s.count('K'),n_R=s.count('R'),n_D=s.count('D'),n_E=s.count('E'),n_H=s.count('H'),n_C=s.count('C'),
      n_W=s.count('W'),n_Y=s.count('Y'),n_F=s.count('F'),
      frac_basic_KR=round((s.count('K')+s.count('R'))/len(s),3),frac_acidic_DE=round((s.count('D')+s.count('E'))/len(s),3),
      GRAVY=round(np.mean([kd[a] for a in s]),3),
      aliphatic_index=round(100*(s.count('A')+2.9*s.count('V')+3.9*(s.count('I')+s.count('L')))/len(s),1),
      ext280_M1cm1_reduced=5500*s.count('W')+1490*s.count('Y'),
      GC_percent_nt=round(100*(r.nt_seq.count('G')+r.nt_seq.count('C'))/len(r.nt_seq),1),
      cys_positions_used=';'.join(str(i+1) for i,a in enumerate(s) if a=='C'),
      wt_site_rna=r.wt_binding_site_rna,wt_site_structure=r.wt_binding_site_structure)
    rows.append(row)
pd.DataFrame(rows).to_csv('/mnt/user-data/outputs/protein_features.csv',index=False)
print(pd.DataFrame(rows).T.to_string())
