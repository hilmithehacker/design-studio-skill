"""Fetch open data for one city and build the map layers + statistics used by build_consult.py.
Sources (no account needed): Sentinel-2 L2A (Earth Search), Copernicus DEM, ESA WorldCover, geoBoundaries file you supply.
Usage: python geodata.py [-o ../assets/examples/consult]     Needs: rasterio, numpy, scipy, pillow.
For another area, edit the CONFIG block. Behind an inspecting proxy set CURL_CA_BUNDLE and GDAL_CURL_CA_BUNDLE."""
import argparse, json, pathlib, tempfile, urllib.request, numpy as np, rasterio
from PIL import Image
from scipy import ndimage as ndi
from rasterio import Affine
from rasterio.features import geometry_mask
from rasterio.transform import from_origin
from rasterio.warp import transform, transform_geom, transform_bounds, reproject, Resampling

# ---------- CONFIG ----------
EX = str(pathlib.Path(__file__).resolve().parent.parent / "assets/examples") + "/"
BOUNDARY, NAME = EX + "centraljava_adm2.geojson", "Semarang City"
EPSG = 32749                                   # UTM zone of the study area
NEW_DATES = ("2026-07-01", "2026-10-31"); OLD_DATES = ("2018-06-01", "2019-10-31")
PLACES = [("port", 110.4215, -6.952), ("airport", 110.3755, -6.972), ("centre", 110.4229, -6.990),
          ("east", 110.472, -6.956), ("ponds", 110.335, -6.955), ("hills", 110.34, -7.08)]
TRANSECT = ((110.405, -6.945), (110.385, -7.110))       # lon/lat, from coast to hills
# ----------------------------
ap = argparse.ArgumentParser(); ap.add_argument("-o", default=EX + "consult"); OUT = pathlib.Path(ap.parse_args().o); OUT.mkdir(parents=True, exist_ok=True)
RAW = pathlib.Path(tempfile.mkdtemp())
def tiles(b, step):
    """south-west corners of the step-degree tiles that cover bbox b"""
    f = lambda v: int(np.floor(v / step) * step)
    return [(la, lo) for la in range(f(b[1]), f(b[3]) + 1, step) for lo in range(f(b[0]), f(b[2]) + 1, step)]
def ns(la): return f"S{-la:02d}" if la < 0 else f"N{la:02d}"
def ew(lo): return f"W{-lo:03d}" if lo < 0 else f"E{lo:03d}"
g=json.load(open(BOUNDARY, encoding="utf-8"))
city=[f for f in g['features'] if f['properties']['name']==NAME][0]['geometry']
def pts(c):
    if isinstance(c[0],(int,float)): yield c
    else:
        for x in c: yield from pts(x)
P=list(pts(city['coordinates'])); lon=[p[0] for p in P]; lat=[p[1] for p in P]
bbox=[min(lon)-.012,min(lat)-.012,max(lon)+.012,max(lat)+.012]; print('bbox',bbox)
# common 10 m UTM 49S grid
from rasterio.warp import transform_bounds
l,b,r,t=transform_bounds('EPSG:4326',f'EPSG:{EPSG}',*bbox); R=10
l,t=np.floor(l/R)*R,np.ceil(t/R)*R; W=int((r-l)/R); H=int((t-b)/R); T=from_origin(l,t,R,R); print(W,H)
def warp(href,res=Resampling.bilinear,dtype='float32'):
    with rasterio.open(href) as s:
        out=np.zeros((H,W),dtype)
        reproject(rasterio.band(s,1),out,dst_transform=T,dst_crs=f'EPSG:{EPSG}',resampling=res)
    return out
def search(d0,d1):
    q={"collections":["sentinel-2-c1-l2a"],"bbox":bbox,"limit":60,"query":{"eo:cloud_cover":{"lt":12}},"datetime":f"{d0}T00:00:00Z/{d1}T23:59:59Z"}
    req=urllib.request.Request("https://earth-search.aws.element84.com/v1/search",json.dumps(q).encode(),{"Content-Type":"application/json"})
    return sorted(json.load(urllib.request.urlopen(req,timeout=60))['features'],key=lambda f:f['properties']['eo:cloud_cover'])
meta={'bbox':bbox,'W':W,'H':H,'transform':list(T)[:6]}
mask=~geometry_mask([transform_geom('EPSG:4326',f'EPSG:{EPSG}',city)],(H,W),T)
for tag,d0,d1 in (('new',*NEW_DATES),('old',*OLD_DATES)):
    for s in search(d0,d1)[:10]:
        a=s['assets']; red=warp(a['red']['href'])
        miss=((red==0)&mask).sum()/mask.sum()
        if miss>.01: continue
        bands={'red':red,'green':warp(a['green']['href']),'blue':warp(a['blue']['href']),'nir':warp(a['nir']['href'])}
        rb=a['red'].get('raster:bands',[{}])[0]; sc,off=rb.get('scale',1e-4),rb.get('offset',0)
        for k,v in bands.items(): np.save(RAW/f'{tag}_{k}.npy',(np.clip(v*sc+off,0,1.5)).astype('float32'))
        meta[tag]={'id':s['id'],'date':s['properties']['datetime'][:10],'cloud':s['properties']['eo:cloud_cover'],'scale':sc,'offset':off}
        print(tag,meta[tag]); break
    else: print('NO SCENE',tag)
# elevation
dem=np.full((H,W),np.nan,'float32')
for la,lo in tiles(bbox,1):
    n=f'Copernicus_DSM_COG_10_{ns(la)}_00_{ew(lo)}_00_DEM'
    try:
        with rasterio.open(f'https://copernicus-dem-30m.s3.amazonaws.com/{n}/{n}.tif') as s:
            out=np.full((H,W),np.nan,'float32'); reproject(rasterio.band(s,1),out,dst_transform=T,dst_crs=f'EPSG:{EPSG}',dst_nodata=np.nan,resampling=Resampling.bilinear)
        dem=np.where(np.isnan(dem),out,dem)
    except rasterio.errors.RasterioIOError: print('no DEM tile (open sea?)',n)
np.save(RAW/'dem.npy',dem)
wc=np.zeros((H,W),'uint8')
for la,lo in tiles(bbox,3):
    part=warp(f'https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_{ns(la)}{ew(lo)}_Map.tif',Resampling.nearest,'uint8'); wc=np.where(wc==0,part,wc)
np.save(RAW/'wc.npy',wc); np.save(RAW/'mask.npy',mask)
json.dump(meta,open(OUT/'meta.json','w', encoding="utf-8"),indent=1)
print('area km2',mask.sum()/1e4,'nan dem',np.isnan(dem[mask]).mean(),{int(k):round(v/1e4,1) for k,v in zip(*np.unique(wc[mask],return_counts=True))})

# ---------- layers and statistics ----------
L=lambda n: np.load(RAW/f'{n}.npy'); meta=json.load(open(OUT/'meta.json', encoding="utf-8")); T=Affine(*meta['transform'])
m=L('mask'); wc=L('wc'); dem=L('dem'); H,W=m.shape
nd=lambda a,b:(a-b)/(a+b+1e-6)
def rgb(t,bands=('red','green','blue'),ref=None):
    a=np.stack([L(f'{t}_{b}') for b in bands],-1)
    lo,hi=ref or (np.percentile(a[::7,::7],1,axis=(0,1)),np.percentile(a[::7,::7],99,axis=(0,1)))
    return (np.clip((a-lo)/(hi-lo),0,1)**.68*255).astype('uint8')
edge=ndi.binary_dilation(m,iterations=5)&~ndi.binary_erosion(m,iterations=1)
def save(a,name,dim=True,line=(255,255,255),mode='jpg'):
    a=a.copy()
    if dim: a[~m]=(a[~m]*.45+np.array([247,248,251])*.55).astype('uint8')
    a[edge]=line
    Image.fromarray(a).resize((1500,int(1500*H/W)),Image.LANCZOS).save(OUT/f'{name}.{mode}',quality=88)
tc=rgb('new'); save(tc,'true',dim=False); save(rgb('old'),'old',dim=False); save(tc,'true_dim')
save(rgb('new',('nir','red','green')),'false')
def ramp(v,stops):
    xs=[s[0] for s in stops]; return np.stack([np.interp(v,xs,[s[1][i] for s in stops]) for i in range(3)],-1).astype('uint8')
save(ramp(nd(L('new_nir'),L('new_red')),[(-.2,(70,90,140)),(.1,(236,226,205)),(.35,(190,210,140)),(.7,(20,110,80))]),'ndvi',line=(40,50,70))
col={10:(46,125,92),20:(130,170,90),30:(186,210,130),40:(236,200,100),50:(214,84,70),60:(190,175,160),80:(62,122,196),90:(110,190,190),95:(20,105,105)}
lc=np.full((H,W,3),235,'uint8')
for k,c in col.items(): lc[wc==k]=c
save(lc,'landcover',line=(30,40,60))
gy,gx=np.gradient(ndi.gaussian_filter(dem,2),10); az,alt=np.radians(315),np.radians(45)
sl=np.arctan(3*np.hypot(gx,gy)); asp=np.arctan2(-gx,gy)
hs=np.clip(np.sin(alt)*np.cos(sl)+np.cos(alt)*np.sin(sl)*np.cos(az-asp),0,1)
el=ramp(dem,[(0,(28,92,150)),(2,(70,150,190)),(5,(150,200,190)),(10,(214,226,180)),(50,(196,190,120)),(150,(174,132,82)),(440,(120,80,60))]).astype(float)
el=(el*(.55+.6*hs[...,None])).clip(0,255).astype('uint8'); save(el,'elev',line=(30,40,60))
# ground estimate: morphological opening removes roofs/canopy narrower than ~150 m
ground=ndi.grey_opening(dem,size=(15,15)); grey=np.repeat((tc.astype(float)@[.3,.59,.11])[...,None],3,2); grey=(grey*.45+255*.5).clip(0,255).astype('uint8')
ex=grey.copy(); built=wc==50
ex[(ground<5)&m]=(ex[(ground<5)&m]*.55+np.array([80,150,210])*.45).astype('uint8')
ex[built&m]=(120,126,140); ex[built&(dem<5)&m]=(205,40,50); ex[built&(ground<5)&(dem>=5)&m]=(245,150,40); ex[(wc==80)&m]=(52,96,160)
save(ex,'exposure',line=(30,40,60)); 
wo=(nd(L('old_green'),L('old_nir'))>0); wn=(nd(L('new_green'),L('new_nir'))>0)
ch=grey.copy(); ch[wo&wn&m]=(52,96,160)
gain=ndi.binary_opening(wn&~wo&m); loss=ndi.binary_opening(wo&~wn&m)
ch[gain]=(210,45,60); ch[loss]=(245,170,40); save(ch,'change',line=(30,40,60))
S={'area':m.sum()/1e4,'gain':gain.sum()/1e4,'loss':loss.sum()/1e4,'water_old':(wo&m).sum()/1e4,'water_new':(wn&m).sum()/1e4}
names={10:'Tree cover',50:'Built-up',30:'Grassland',80:'Water',40:'Cropland',90:'Wetland',95:'Mangroves',60:'Bare land',20:'Shrubland'}
S['lc']={names[k]:float((m&(wc==k)).sum()/1e4) for k in names}
for key,d in (('dsm',dem),('ground',ground)):
    S[key]={str(t):{'area':float(((d<t)&m).sum()/1e4),'built':float(((d<t)&m&built).sum()/1e4)} for t in (1,2,3,5,10)}
S['bands']=[]
for a,b in ((-99,2),(2,5),(5,10),(10,25),(25,100),(100,200),(200,999)):
    z=m&(ground>=a)&(ground<b); S['bands'].append({'lo':a,'hi':b,'area':float(z.sum()/1e4),'built':float((z&built).sum()/1e4),'tree':float((z&(wc==10)).sum()/1e4),'water':float((z&(wc==80)).sum()/1e4)})
def px(lon,lat):
    X,Y=transform('EPSG:4326',f'EPSG:{EPSG}',[lon],[lat]); c,r=~T*(X[0],Y[0]); return int(c),int(r)
S['px']={}
# 1 km cells
cells=[]
for i in range(0,H,100):
    for j in range(0,W,100):
        z=m[i:i+100,j:j+100]
        if z.sum()>2000:
            v=(built&(ground<5)&m)[i:i+100,j:j+100].sum()/1e4
            cells.append([(j+50)/W,(i+50)/H,float(v)])
S['cells']=cells
for name,lon,lat in PLACES:
    c,r=px(lon,lat); S['px'][name]=[c/W,r/H]
    Image.fromarray(tc[r-150:r+150,c-200:c+200]).resize((600,450),Image.LANCZOS).save(OUT/f'z_{name}.jpg',quality=90)
# transect north to south
a,b=TRANSECT; n=400
lon=np.linspace(a[0],b[0],n); lat=np.linspace(a[1],b[1],n); X,Y=transform('EPSG:4326',f'EPSG:{EPSG}',list(lon),list(lat))
idx=[(int((~T*(x,y))[1]),int((~T*(x,y))[0])) for x,y in zip(X,Y)]
S['transect']={'km':float(np.hypot(X[-1]-X[0],Y[-1]-Y[0])/1000),'elev':[float(dem[r,c]) for r,c in idx],'ground':[float(ground[r,c]) for r,c in idx],'lc':[int(wc[r,c]) for r,c in idx]}
S['transect_px']=[[(~T*(x,y))[0]/W,(~T*(x,y))[1]/H] for x,y in (( X[0],Y[0]),(X[-1],Y[-1]))]
# regencies of Central Java: share of land below 5 m (GLO-90)
g=json.load(open(BOUNDARY, encoding="utf-8"))
from itertools import chain
def flat(c): return [c] if isinstance(c[0],(int,float)) else list(chain.from_iterable(flat(x) for x in c))
allp=[p for f in g['features'] for p in flat(f['geometry']['coordinates'])]
w,s,e,n_=min(p[0] for p in allp),min(p[1] for p in allp),max(p[0] for p in allp),max(p[1] for p in allp)
res=.0015; WW,HH=int((e-w)/res),int((n_-s)/res); TT=Affine(res,0,w,0,-res,n_)
big=np.full((HH,WW),np.nan,'float32')
for la,lo in tiles((w,s,e,n_),1):
    nm=f'Copernicus_DSM_COG_30_{ns(la)}_00_{ew(lo)}_00_DEM'
    try:
        with rasterio.open(f'https://copernicus-dem-90m.s3.amazonaws.com/{nm}/{nm}.tif') as src:
            o=np.full((HH,WW),np.nan,'float32'); reproject(rasterio.band(src,1),o,dst_transform=TT,dst_crs='EPSG:4326',dst_nodata=np.nan,resampling=Resampling.nearest)
        big=np.where(np.isnan(big),o,big)
    except Exception: print('skip',nm)
reg={}
for f in g['features']:
    z=~geometry_mask([f['geometry']],(HH,WW),TT); v=big[z]; cov=np.isfinite(v).mean(); v=v[np.isfinite(v)]
    cell=(res*111.32)**2*np.cos(np.radians((s+n_)/2))
    reg[f['properties']['name']]={'share':float((v<5).mean()*100),'km2':float((v<5).sum()*cell),'total':float(len(v)*cell),'cov':float(cov)}
S['reg']=reg
json.dump(S,open(OUT/'stats.json','w', encoding="utf-8"))
print(json.dumps({k:S[k] for k in ('area','gain','loss','water_old','water_new','lc','dsm','ground')},indent=None))
print(S['bands']); print(sorted([(k,round(v['share'],1),round(v['km2']),round(v['cov'],2)) for k,v in reg.items()],key=lambda x:-x[1])[:10])
