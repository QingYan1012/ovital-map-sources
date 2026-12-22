"""Relative registration in Web Mercator. Run from project root."""
import json, math, time
from datetime import datetime, timezone
from tempfile import TemporaryDirectory
from .field_checks import endpoint
from pathlib import Path
import cv2 as cv
import numpy as np
from ovital_sources.quality import fetch,load_previous_live_sources,render_tile_url,latlon_to_xyz

def mosaic(src,lat,lon,z,cache):
    if src.projection != 0 or not src.min_zoom <= z <= src.max_zoom or src.requires_key:
        raise ValueError("unsupported source")
    x,y=latlon_to_xyz(lat,lon,z,src.projection)
    rows=[]
    for j in range(y,y+2):
        row=[]
        for i in range(x,x+2):
            f=cache/f'{src.map_id}-{z}-{i}-{j}.bin'
            if not f.exists():
                data,_=fetch(render_tile_url(src,i,j,z),10)
                f.write_bytes(data)
                time.sleep(.35)
            tile=cv.imdecode(np.frombuffer(f.read_bytes(),np.uint8),cv.IMREAD_GRAYSCALE)
            if tile is None or tile.shape!=(256,256):raise ValueError("Expected 256px tiles")
            row.append(tile)
        rows.append(np.hstack(row))
    return np.vstack(rows)

def fit(ref,other,lat,z):
    if np.array_equal(ref,other):return dict(status='identical')
    # Local translation on the same XYZ grid, assuming fixed rotation and scale.
    def features(img):
        x=img.astype(np.float32)
        blur=cv.GaussianBlur(x,(0,0),1.0)
        return cv.merge((blur-cv.GaussianBlur(x,(0,0),6),cv.Sobel(blur,cv.CV_32F,1,0)*.35,cv.Sobel(blur,cv.CV_32F,0,1)*.35))
    a,b=features(ref),features(other)
    points=[]
    for y in range(48,465,52):
        for x in range(48,465,52):
            box=b[y-24:y+24,x-24:x+24]
            if box.std()<3:continue
            corr=cv.matchTemplate(a[y-48:y+48,x-48:x+48],box,cv.TM_CCOEFF_NORMED)
            _,v,_,(i,j)=cv.minMaxLoc(corr)
            if v<.38 or not (0<i<48 and 0<j<48):continue
            rest=corr.copy()
            rest[max(0,j-4):j+5,max(0,i-4):i+5]=-1
            if v-rest.max()<.06:continue
            def sub(l,m,r):
                return float(.5*(l-r)/(l-2*m+r)) if l-2*m+r else 0.
            dx=i-24+sub(*corr[j,i-1:i+2])
            dy=j-24+sub(*corr[j-1:j+2,i])
            points.append(((x+dx,y+dy),(x,y)))
    if len(points)<20:return dict(status='insufficient',matches=len(points))
    pts=np.array(points)
    hold=((pts[:,1,0]//52+pts[:,1,1]//52)%2)==0
    delta=pts[:,0]-pts[:,1]
    if min(hold.sum(),(~hold).sum())<8:return dict(status='poor_spread')
    train=delta[~hold]
    med=np.median(train,axis=0)
    good=np.linalg.norm(train-med,axis=1)<=3
    if good.sum()<8 or good.mean()<.6:return dict(status='inconsistent')
    dx,dy=np.median(train[good],axis=0)
    err=np.linalg.norm(delta[hold]-[dx,dy],axis=1)
    mpp=40075016.6856*math.cos(math.radians(lat))/(256*2**z)
    hit=float((err<=3).mean())
    return dict(status='pass' if hit>=.75 else 'review',matches=len(pts),fit_inliers=int(good.sum()),
        holdout=len(err),within_3px=round(hit,4),median_residual_m=round(float(np.median(err))*mpp,3),
        p90_residual_m=round(float(np.percentile(err,90))*mpp,3),shift_east_m=round(float(dx)*mpp,3),
        shift_north_m=round(-float(dy)*mpp,3),pixel_m=round(mpp,4))



def compare(parent, child, x, y):
    """Compare a child against its own quadrant, not the entire parent."""
    if child.std() < 3:
        return "flat"
    if parent is None:
        return "image"
    if np.array_equal(parent, child):
        return "repeat"
    h, w = parent.shape
    left, top = x % 2 * (w//2), y % 2 * (h//2)
    crop = parent[top:top+h//2, left:left+w//2]
    enlarged = cv.resize(crop, child.shape[::-1], interpolation=cv.INTER_CUBIC)
    return "possible_upscale" if cv.absdiff(enlarged, child).mean() < 3 else "detail_candidate"


def run(root):
    src = {s.map_id:s for s in load_previous_live_sources(root/"dist/subscription.json")}
    targets = (200, 203, 210, 215, 216, 219)
    report = dict(time=datetime.now(timezone.utc).isoformat(), levels={}, alignment=[], endpoints={},
                  duplicates=[], location=[39.9042,116.4074])
    lat,lon = report["location"]
    seen = {}
    for mid in targets:
        s = src.get(mid)
        if not s or s.requires_key:
            continue
        report["endpoints"][mid] = endpoint(s)
        levels = report["levels"][mid] = {}
        parent = None
        for z in range(15,23):
            if not s.min_zoom <= z <= s.max_zoom:
                levels[z] = "outside_range"
                continue
            x,y = latlon_to_xyz(lat,lon,z,s.projection)
            try:
                raw,_ = fetch(render_tile_url(s,x,y,z),6)
                tile = cv.imdecode(np.frombuffer(raw,np.uint8),cv.IMREAD_GRAYSCALE)
                if tile is None:
                    raise ValueError("decode")
                levels[z] = compare(parent,tile,x,y)
                key = (z,s.projection,tile.shape,tile.tobytes())
                if key in seen:
                    report["duplicates"].append([seen[key],mid,z])
                seen[key] = mid
                parent = tile
            except Exception as exc:
                parent = None
                levels[z] = str(exc) if isinstance(exc,ValueError) else type(exc).__name__
            time.sleep(.25)
        print(mid,levels,flush=True)
    with TemporaryDirectory(dir=root) as tmp:
        for lat,lon in [(31.2304,121.4737),(23.1291,113.2644)]:
            images = {}
            for mid in (215,216,219):
                if mid not in report["endpoints"]:
                    continue
                try:
                    images[mid] = mosaic(src[mid],lat,lon,15,Path(tmp))
                except Exception as exc:
                    print(mid,type(exc).__name__,flush=True)
            for mid in (216,219):
                result = fit(images[215],images[mid],lat,15) if {215,mid} <= images.keys() else dict(status="no_data")
                result.update(reference=215,moving=mid,lat=lat,lon=lon,z=15,date=report["time"][:10])
                report["alignment"].append(result)
                print(mid,lat,result["status"],flush=True)
    return report


if __name__ == "__main__":
    result = run(Path.cwd())
    target = Path("local-quality")
    target.mkdir(exist_ok=True)
    with (target/("imagery-"+str(time.time_ns())+".json")).open("x", encoding="utf8") as stream:
        json.dump(result,stream,indent=2)
