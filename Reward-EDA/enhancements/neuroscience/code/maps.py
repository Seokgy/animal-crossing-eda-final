from shared import *
import nibabel as nib,tarfile,urllib.request
from scipy import ndimage
from nibabel.processing import resample_from_to
from matplotlib.colors import ListedColormap,Normalize
from matplotlib.patches import Patch
A=D/'atlas'
A.mkdir(exist_ok=True)
u='https://raw.githubusercontent.com/DVS-Lab/istart-socdoors/fe3a4096a8d14b619e155f1844529bbe3baa80f6/derivatives/neurovault/Fig-2_ROIs/'
files={
'aal.tgz':('https://www.gin.cnrs.fr/wp-content/uploads/AAL3v2_for_SPM12.tar.gz','63d08024303dd389671f58a6990dbdfce40c828d33af65f2d63c793e9ee5fef6'),
'mni.nii.gz':('https://raw.githubusercontent.com/nilearn/nilearn/0.12.1/nilearn/datasets/data/mni_icbm152_t1_tal_nlin_sym_09a_converted.nii.gz','421a10e872fd6cadae7f61d358dffbcc1795a497d61ee76c5dda2503e1a1e9e6'),
'seed-VS_thr5.nii.gz':(u+'seed-VS_thr5.nii.gz','90f92a79c2ad48730c0f91f669ff7686657dded8514c9effc67779a273e97528')}
for name,(url,digest) in files.items():
    path=A/name
    b=path.read_bytes() if path.exists() else urllib.request.urlopen(url,timeout=60).read()
    if hashlib.sha256(b).hexdigest()!=digest:raise ValueError(name)
    if not path.exists():path.write_bytes(b)
csv(pd.DataFrame([[k,*v] for k,v in files.items()],columns=['file','url','sha256']),'templates',N/'references')
with tarfile.open(A/'aal.tgz') as ar:
    atlas=nib.Nifti1Image.from_bytes(ar.extractfile('AAL3/AAL3v1_1mm.nii').read())
    labels={int(s.split()[0]):s.split()[1] for s in ar.extractfile('AAL3/AAL3v1_1mm.nii.txt').read().decode().splitlines() if s.strip()}
bg=nib.load(A/'mni.nii.gz')
vs=nib.load(A/'seed-VS_thr5.nii.gz')
z=nib.load(D/'data/raw/brain/map_790566.nii.gz')
meta=json.loads((D/'data/raw/brain/map_790566.json').read_text())
assert meta['is_thresholded'] and meta['number_of_subjects']==44 and 'Social (Decision > Baseline) > Monetary (Decision > Baseline)' in meta['name']
hdr={}
for key,obj in [('z',z),('vs',vs),('t1',bg),('aal',atlas)]:
    hdr[key]=dict(shape=list(obj.shape),mm=list(map(float,obj.header.get_zooms())),axes=nib.aff2axcodes(obj.affine),sform=obj.get_sform().tolist(),qform=obj.get_qform().tolist(),sform_code=int(obj.header['sform_code']),qform_code=int(obj.header['qform_code']),affine=obj.affine.tolist())
    assert nib.aff2axcodes(obj.affine)==('R','A','S')
t1=bg.get_fdata(dtype='float32')
vol=z.get_fdata()
valid=np.isfinite(vol)&(vol!=0)
ijk=np.argwhere(valid)
coords=nib.affines.apply_affine(z.affine,ijk)
peak=coords[vol[valid].argmax()]
assert np.isfinite(vol).all() and len(ijk)==1057 and np.allclose(peak,[20.5,-3.5,-18.5])
assert np.allclose(z.affine,vs.affine) and z.shape==vs.shape
def indices(obj):
    ij=nib.affines.apply_affine(np.linalg.inv(obj.affine),coords)
    return np.floor(ij+.5).astype(int)
def nearest(obj):
    q=indices(obj)
    assert ((q>=0)&(q<obj.shape)).all()
    return obj.get_fdata()[tuple(q.T)]
vox=nearest(atlas).astype(int)
peaklabel=labels.get(vox[vol[valid].argmax()],'unassigned')
overlap=pd.DataFrame({'label':[labels.get(i,'unassigned') for i in vox],'z':vol[valid]}).groupby('label').agg(n=('z','size'),peak_z=('z','max')).reset_index().sort_values('n',ascending=False)
csv(overlap,'atlas_overlap')
griderr=np.linalg.norm(nib.affines.apply_affine(bg.affine,indices(bg))-coords,axis=1)
hdr['summary']=dict(contrast=meta['name'],peak_mm=peak.tolist(),peak_Z=float(vol.max()),peak_AAL=peaklabel,positive=int((vol>0).sum()),negative=int((vol<0).sum()),range_mm=[coords.min(0).tolist(),coords.max(0).tolist()],grid_max_mm=float(griderr.max()),T1_nonzero=int((nearest(bg)>0).sum()),vs_voxels=int((vs.get_fdata()>0).sum()),vs_intersection=int(np.count_nonzero(vs.get_fdata()[valid])),outside_AAL=int((vox==0).sum()))
import itertools
adj=np.array(list(itertools.product(*[(int(np.floor(v)),int(np.ceil(v))) for v in nib.affines.apply_affine(np.linalg.inv(atlas.affine),peak)])))
hdr['summary']['equidistant_labels']=[labels[int(v)] for v in atlas.get_fdata()[tuple(adj.T)]]
print(hdr['summary'])
(N/'tables/geometry.json').write_text(json.dumps(hdr,indent=2),encoding='utf8')
def res(im):
    return np.asanyarray(resample_from_to(im,bg,order=0).dataobj)
lab=res(atlas)
seed=res(vs)>0
field=res(z)
offset=bg.affine[:3,3]
assert np.allclose(bg.affine[:3,:3],np.eye(3))
planes=['시상면  Sagittal','관상면  Coronal','축상면  Axial']
def orient(ax,d):
    for x,y,s in [(0.04,.5,'P' if d==0 else 'L'),(.96,.5,'A' if d==0 else 'R'),(.5,.95,'A' if d==2 else 'S'),(.5,.05,'P' if d==2 else 'I')]:
        ax.text(x,y,s,color='white',weight='bold',transform=ax.transAxes,ha='center',va='center',bbox=dict(fc='#192F43',ec='none',alpha=.75,pad=1.8))
    ax.set(xticks=[],yticks=[])
    for spine in ax.spines.values():spine.set_visible(False)
def sl(arr,d,mm):
    return np.take(arr,int(np.floor(mm-offset[d]+.5)),axis=d).T
def gray(ax,d,mm):
    ax.imshow(sl(t1,d,mm),origin='lower',cmap='gray',vmin=0,vmax=t1.max()*.94,interpolation='bilinear')
    orient(ax,d)
pal=['#FFBC39','#00D6DF','#FC85D5','#88E762','#88AAFF','#F89F55','#57D9B2']
regions=[('복측선조체 · 연구자 시드','VS seed',[]),('측좌핵','NAcc',[157,158]),('복측피개영역','VTA',[159,160]),('전전두피질 일부','Middle frontal',[5,6]),('안와전두피질 일부','OFC',[25,26,27,28,29,30,31,32]),('등쪽선조체 참고','Caudate & putamen',[75,76,77,78]),('편도체','Amygdala',[45,46]),('해마','Hippocampus',[41,42])]
anatomy=[]
for group in range(2):
    fig,axs=plt.subplots(4,3,figsize=(11,13.6))
    for row,(kor,eng,codes) in enumerate(regions[group*4:group*4+4]):
        mask=np.isin(lab,codes) if codes else seed
        ix=np.argwhere(mask)
        right=ix[ix[:,0]+offset[0]>0]
        center=right[np.argmin(np.square(right-right.mean(0)).sum(1))]+offset
        anatomy.append([kor,eng,','.join(labels[c] for c in codes) if codes else 'seed-VS_thr5',*center])
        for j,ax in enumerate(axs[row]):
            gray(ax,j,center[j])
            tile=sl(mask,j,center[j])
            ax.imshow(np.ma.masked_where(~tile,tile),cmap=ListedColormap([pal[(row+4*group)%7]]),alpha=.92,interpolation='nearest',origin='lower')
            ax.set_title((kor+'  ·  ' if j==0 else eng+'  ·  ' if j==1 else '')+'xyz'[j]+' = '+str(int(center[j])),fontsize=10)
    save(fig,'anatomy','anatomy_'+str(group+1)+'_enhanced','보상 연구에서 살펴보는 뇌 영역  '+str(group+1)+'/2','왼쪽부터 시상면 · 관상면 · 축상면    |    MNI mm    |    색상은 위치 표시, 신호 크기와 무관','AAL3v1  ·  DVS-Lab VS seed  ·  MNI ICBM152 2009a    |    P/A 뒤/앞   L/R 좌/우   S/I 위/아래    |    구조 참고도')
csv(pd.DataFrame(anatomy,columns=['region','name','labels','x','y','z']),'anatomy')
norm=Normalize(0,float(vol.max()))
cmap=plt.get_cmap('inferno')
foot='NeuroVault 790566  ·  Wyngaarden et al. 2024  ·  MNI ICBM152 2009a   |   L/R 좌/우   P/A 뒤/앞   S/I 위/아래'
coord='MNI (20.5, -3.5, -18.5) mm   ·   최대 Z = %.3f   ·   원 역치 유지   ·   n = 44'%vol.max()
for mode,dims in [('sagittal',[0]),('coronal',[1]),('axial',[2]),('triplanar',[0,1,2]),('glass',[0,1,2]),('montage',[2]*6)]:
    cols=min(3,len(dims))
    fig,axs=plt.subplots(len(dims)//cols,cols,figsize=(13 if cols==3 else 8.8,8.9 if mode=='montage' else 5.5 if cols==3 else 6.6),squeeze=False)
    for k,d in enumerate(dims):
        ax=axs.flat[k]
        mm=[-24.5,-18.5,-12.5,-.5,14.5,29.5][k] if mode=='montage' else peak[d]
        if mode=='glass':
            body=ndimage.binary_fill_holes((t1>t1.max()*.25).max(axis=d).T)
            ax.imshow(body,origin='lower',cmap=ListedColormap(['#FFFFFF','#EBEFF4']))
            ax.contour(body,levels=[.5],colors=[grey],linewidths=1)
            orient(ax,d)
            tile=field.max(axis=d).T
        else:
            gray(ax,d,mm)
            tile=sl(field,d,mm)
        im=ax.imshow(np.ma.masked_less_equal(tile,0),origin='lower',interpolation='nearest',cmap=cmap,norm=norm)
        if mm==peak[d]:
            x,y=np.delete(peak-offset,d)
            ax.scatter(x,y,s=175,facecolors='none',edgecolors='#00D7ED',lw=1.6)
        ax.set_title(planes[d]+('  ·  MIP' if mode=='glass' else f'   {"xyz"[d]}={mm:g} mm'),fontsize=10)
        if k%cols==cols-1:fig.colorbar(im,ax=ax,shrink=.78,pad=.03,label='집단 Z')
    name={'glass':'Glass brain · 축별 최대 Z 투영','montage':'축상면 여섯 절편'}.get(mode,'최대 Z 위치 · 청록색 원')
    save(fig,'fmri',mode+'_enhanced','사회 선택 > 금전 선택   |   '+name,coord,foot)
