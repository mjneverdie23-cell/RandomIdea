"""quick look from above: every placed part as a flat shape"""
import sys, pickle, build as B; from build import poly, hgt
from PIL import Image, ImageDraw
RGB={0:(38,40,46),15:(245,245,245),71:(160,165,169),72:(99,95,98)}
def draw(M, out, k=20, dbg=False):
    im=Image.new('RGB',(40*k,66*k),(214,226,232)); d=ImageDraw.Draw(im)
    for q in sorted(M,key=lambda q:q['l']+hgt(q)):
        for o in getattr(poly(q),'geoms',[poly(q)]): d.polygon([((a+20)*k,(b+56)*k) for a,b in o.exterior.coords],fill=RGB[q['c']],outline=(120,130,150) if q['c']==0 else (40,40,45))
    im.save(out)
if __name__=='__main__':
    M,g=pickle.load(open('out/model.pkl','rb')); B.G.update(g); L=sys.argv[2:]; draw([q for q in M if not L or str(q['l']) in L],sys.argv[1])
