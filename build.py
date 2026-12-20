"""Compiler les éditions natives de Atelier pour les montres Watch Fit et les bracelets Huawei."""
import argparse
import hashlib
from dataclasses import dataclass
from datetime import datetime, timedelta
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from PIL import Image, ImageChops, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parent
from PIL import ImageFont
F=int(sys.argv.pop(1))
TITLE=['En marge','Magnetique','Banquise'][F]
SLUG=['en-marge','magnetique','banquise'][F]

@dataclass(frozen=True)
class Profile:
    name: str
    code: str
    size: tuple
    thumb: tuple
    cover: tuple
    icon: tuple
    version: str
    ambient_limit: float

    def previews(self):
        items = [("cover", self.cover), ("icon_small", self.icon)]
        if self.ambient_limit:
            items.append(("aod", self.cover))
        return items


PROFILES = [
    Profile("watch-fit", "HWHD06", (280, 456), (157, 255), (589, 960), (239, 390), "2.7.1", .10),
    Profile("watch-fit-2", "HWHD11", (336, 480), (188, 269), (672, 960), (273, 390), "2.1.1", .20),
    Profile("watch-fit-mini-band", "HWHD07", (194, 368), (126, 238), (506, 960), (206, 390), "2.1.1", 0),
    Profile("band-8-10-aod", "HWHD07", (194, 368), (126, 238), (506, 960), (206, 390), "2.2.1", .20),
]
CASES = {"actif": "2026-12-03T10:08", "minute-suivante": "2026-12-03T10:09",
         "fin-annee": "2026-12-31T23:59", "minuit": "2027-01-01T00:00",
         "bissextile": "2028-02-29T12:34", "juillet": "2026-07-26T06:57"}
CLOCK = (59, 60, 61, 62)
DATE = (70, 71, 51)
RESAMPLE = Image.Resampling.LANCZOS


def compose(images, layers, instant, ambient, size):
    values = dict(zip((*CLOCK, *DATE), (instant.hour // 10, instant.hour % 10, instant.minute // 10,
                    instant.minute % 10, instant.day // 10, instant.day % 10, instant.month)))
    canvas = Image.new("RGBA", size, "black")
    for layer in layers:
        if layer["ambient"] != int(ambient):
            continue
        index = layer["digits"][values[layer["source"]]] if layer["kind"] == "digit" else layer["image"]
        canvas.alpha_composite(images[index], (layer["x"], layer["y"]))
    return canvas.convert("RGB")


def design(profile,work):
    w,h=profile.size
    size,thumb=profile.size,profile.thumb
    s=3
    x=lambda f:round(f*w*s)
    y=lambda f:round(f*h*s)
    colors=['#ffe6b9','#ede6d7','#9ce5f4']
    day=Image.new('RGBA',(w*s,h*s),colors[F])
    d=ImageDraw.Draw(day)
    def line(points,c,width):
        d.line([(x(a),y(b)) for a,b in points],fill=c,width=width*s)
    def polygon(points,c):
        d.polygon([(x(a),y(b)) for a,b in points],fill=c)
    if F==0:
        line([(.234,.105),(.234,.895)],'#d33321',3)
        for i in range(13):
            line([(.09,.27+i*.036),(.153 if i%3==0 else .128,.27+i*.036)],'#b85f38',1)
        line([(.075,.76),(.16,.76)],'#43142c',3)
    if F==1:
        for i in range(15):
            for j in range(29):
                cy=j/28
                if .124<cy<.876 and 1<=i<=13:continue
                d.ellipse((x(i/14-.013),y(cy)-x(.013),x(i/14+.013),y(cy)+x(.013)),fill='#c5bca9')
        line([(.085,.5),(.27,.5)],'#283636',2)
        line([(.73,.5),(.915,.5)],'#283636',2)
    if F==2:
        for j in range(h*s):
            t=j/(h*s)
            a,b,u=((21,117,166),(195,241,245),t*2) if t<.5 else ((14,124,187),(5,23,67),(t-.5)*2)
            d.line((0,j,w*s,j),fill=tuple(round(a[k]*(1-u)+b[k]*u) for k in range(3)))
        d.ellipse((x(.689),y(.31)-x(.135),x(.959),y(.31)+x(.135)),fill='#ffda91')
        polygon([(0,.49),(.19,.429),(.32,.454),(.62,.27),(.75,.38),(.81,.344),(1,.468),(1,.5),(0,.5)],'#efffff')
        polygon([(.34,.48),(.62,.27),(.56,.437),(.43,.48)],'#55c8e5')
        polygon([(.62,.27),(.75,.38),(.69,.406),(.74,.48)],'#89deee')
        polygon([(.47,.48),(.63,.361),(.79,.48)],'#b5f0f3')
        polygon([(0,.473),(.53,.473),(.41,.724),(.34,.578),(.19,.59)],'#39b0da')
        polygon([(.18,.48),(.53,.48),(.34,.578)],'#76d6eb')
        polygon([(.41,.724),(.34,.578),(.53,.48)],'#1479ba')
        polygon([(0,.49),(.64,.48),(1,.467),(1,.5),(.33,.51),(0,.5)],'#e5fbff')
        line([(.56,.53),(.91,.514)],'#a5faff',2)
        line([(.61,.55),(.78,.543)],'#a5faff',1)
        fish='#07192c'
        polygon([(.04,.65),(.13,.695),(.24,.696),(.28,.627),(.33,.702),(.43,.717),(.49,.75),(.45,.765),(.34,.75),(.2,.713),(.13,.702),(.06,.728),(.085,.693)],fish)
        polygon([(.18,.706),(.42,.742),(.46,.761),(.34,.75)],'#d3f5ff')
        polygon([(.29,.718),(.35,.775),(.368,.724)],fish)
        d.ellipse((x(.386),y(.724),x(.428),y(.737)),fill='white')
        for a,b in [(.48,.704),(.45,.666),(.49,.645)]:
            d.ellipse((x(a)-6,y(b)-6,x(a)+6,y(b)+6),outline='#a0ebf2',width=2)
    day=day.resize(size,RESAMPLE)
    images=[Image.new('RGBA',thumb),day]
    layers=[]
    def add(im):
        images.append(im)
        return len(images)-1
    def fixed(index,ambient):
        layers.append(dict(kind='image',image=index,x=0,y=0,ambient=int(ambient),group=0))
    def digit(src,ids,fx,fy,ambient=False,group=1):
        layers.append(dict(kind='digit',source=src,digits=ids,x=round(fx*w),y=round(fy*h),ambient=int(ambient),group=group))
    def glyph(v,wide,tall,ink,outline=False,grid=False,serif=False):
        tw,th=round(wide*w),round(tall*h)
        if grid:
            pic=Image.new('RGBA',(tw*s,th*s))
            pen=ImageDraw.Draw(pic)
            rows=['75557','26227','71747','71717','55711','74717','74757','71111','75757','75717'][int(v)]
            for j in range(5):
                for i in range(3):
                    a,b=(i+.5)*tw,j*th*.6+th*.3
                    r=(.31 if outline else .43)*min(tw,th*.6)
                    lit=int(rows[j])&(4>>i)
                    if outline and not lit:continue
                    pen.ellipse((a-r,b-r,a+r,b+r),fill=None if outline else (ink if lit else '#d3cabb'),outline=ink if outline else '#c3bbaa',width=3)
            pic=pic.resize((tw,th),RESAMPLE)
            if outline:pic.putalpha(pic.getchannel("A").point(lambda x:x if x>40 else 0))
            return pic
        font=ImageFont.truetype(str(ROOT/('DejaVuSerif.ttf' if serif else 'DejaVuSans-Bold.ttf')),260)
        left,top,right,bottom=font.getbbox(v)
        pic=Image.new('RGBA',(right-left+16,bottom-top+16))
        ImageDraw.Draw(pic).text((8-left,8-top),v,font=font,fill=(0,0,0,0) if outline else ink,stroke_width=3 if outline else 0,stroke_fill=ink)
        return pic.resize((tw,th),RESAMPLE)
    fixed(1,False)
    if profile.ambient_limit:
        night=Image.new('RGBA',size,'black')
        n=ImageDraw.Draw(night)
        if F==0:n.line((round(w*.234),round(h*.15),round(w*.234),round(h*.81)),fill='#b85f38')
        elif F==1:n.line((round(.25*w),h//2,round(.75*w),h//2),fill='#b85f38')
        else:n.line([(0,h//2),(round(w*.32),round(h*.45)),(round(w*.62),round(h*.29)),(w,h//2)],fill='#3978a1')
        fixed(add(night),True)
    options=[
        (.31,.239,[(.31,.167),(.61,.167),(.31,.445),(.61,.445)],'#331528','#331528',.617,.777),
        (.35,.29,[(.127,.155),(.52,.155),(.127,.555),(.52,.555)],'#12272c','#e9471b',.5,.5),
        (.247,.157,[(.085,.137),(.341,.137),(.478,.63),(.731,.63)],'#092441','#ffffff',.5,.867)
    ]
    wide,tall,xy,first,second,cx,cy=options[F]
    for ambient in ([False,True] if profile.ambient_limit else [False]):
        for row in range(2):
            ink=['#ffce98','#f9af74','#9adbe8'][F] if ambient else (first if row==0 else second)
            numbers=[add(glyph(str(i),wide,tall,ink,ambient,F==1,F==0)) for i in range(10)]
            for col in range(2):
                k=2*row+col
                digit(CLOCK[k],numbers[:(3,10,6,10)[k]],*xy[k],ambient)
    ink=['#a93220','#1c3238','#cff7ff'][F]
    dw=.066
    dh=.043
    dates=[add(glyph(str(i),dw,dh,ink)) for i in range(10)]
    digit(70,dates[:4],cx-.154,cy-dh/2,False,2)
    digit(71,dates,cx-.088,cy-dh/2,False,2)
    ids=[add(Image.new('RGBA',(round(.156*w),round(dh*h))))]
    for m in range(1,13):
        ids.append(add(glyph(f'{m:02}',.132,dh,ink)))
    digit(51,ids,cx+.022,cy-dh/2,False,2)
    ImageDraw.Draw(day).rectangle((round((cx-.009)*w),round(cy*h)-1,round((cx+.009)*w),round(cy*h)+1),fill=ink)
    instant = datetime.fromisoformat(CASES["actif"])
    active = compose(images, layers, instant, False, size)
    idle = compose(images, layers, instant, True, size)
    images[0] = active.resize(thumb, RESAMPLE).convert("RGBA")
    for filename, dims in profile.previews():
        frame = idle if filename == "aod" else active
        frame.resize(dims, RESAMPLE).save(work / (filename + ".jpg"), quality=92)
    resources = []
    for index, bitmap in enumerate(images):
        filename = f"{index:03d}.rgba"
        (work / filename).write_bytes(bitmap.tobytes())
        resources.append({"w":bitmap.width,"h":bitmap.height,"file":filename})
    (work / "projet.json").write_text(json.dumps({"title":TITLE, "code":profile.code,"aod":bool(profile.ambient_limit),"layers":layers,"images":resources}))
    shutil.copyfile(ROOT / "licence-chiffres.txt", work / "licence-chiffres.txt")
    return images, layers


def rgb565(image):
    # Le format du bracelet utilise 5, 6 et 5 bits avec arrondi au plus proche.
    data = bytearray()
    for r, g, b in image.convert("RGB").get_flattened_data():
        word = (((r * 31 + 127) // 255) << 11) | (((g * 63 + 127) // 255) << 5) | ((b * 31 + 127) // 255)
        data.extend(word.to_bytes(2, "little"))
    return bytes(data)


def verify(profile, work, reader, originals, source_layers):
    size, thumb = profile.size, profile.thumb
    code, version, limit = profile.code, profile.version, profile.ambient_limit
    package = work / "cadran.hwt"
    with ZipFile(package) as z:
        assert z.testzip() is None and len(z.namelist()) == len(set(z.namelist())) == 4 + len(profile.previews())
        xml, binary = z.read("description.xml"), z.read("com.huawei.watchface")
        assert z.read("hashCode").decode().lower().split(",") == [hashlib.sha256(data).hexdigest() for data in (xml,binary)]
        desc = ET.fromstring(xml)
        for tag, value in (("title", TITLE),("screen", code),("author","Norulab"),("designer","Norulab"),("version",version)):
            assert desc.findtext(tag)==value
        assert z.read("licence-chiffres.txt")== (ROOT/"licence-chiffres.txt").read_bytes()
        for filename, dims in profile.previews():
            with z.open(f"preview/{filename}.jpg") as f, Image.open(f) as jpg:
                assert jpg.size==dims and jpg.format=="JPEG"
    _, _, decoded = reader.parse(binary)
    images = [reader.to_png(*item) for item in decoded]
    assert len(images)==len(originals) and images[0].size==thumb
    for index, (received, source) in enumerate(zip(images, originals)):
        if code == "HWHD07" and index in (0, 1):
            fmt, w, h, raw = decoded[index]
            expected = rgb565(source)
            assert fmt == reader.RGB565 and raw[:w*h*2] == expected
            source = Image.frombytes("RGB", (w, h), expected, "raw", "BGR;16").convert("RGBA")
            originals[index] = source
        # Les pixels totalement transparents n’ont pas de couleur affichée.
        for matte in ("black","white"):
            base = Image.new("RGBA", source.size, matte)
            assert Image.alpha_composite(base, received).tobytes() == Image.alpha_composite(base, source).tobytes()
    layers = json.loads((work / "calques-relus.json").read_bytes())
    states = (False, True) if limit else (False,)
    assert {layer["ambient"] for layer in layers} == set(states)
    if code == "HWHD07":
        assert len(layers) <= 25 and len(binary) <= 808960 and package.stat().st_size <= 1300000
    qa = {}
    for case, stamp in CASES.items():
        instant = datetime.fromisoformat(stamp)
        for ambient in states:
            frame = compose(images,layers,instant,ambient,size)
            expected = compose(originals,source_layers,instant,ambient,size)
            assert not ImageChops.difference(frame,expected).getbbox()
            qa[case + ("-veille" if ambient else "")] = frame
    minutes = {state: set() for state in states}
    peak = 0
    base = datetime(2028,1,1)
    for minute in range(1440):
        time = base + timedelta(minutes=minute)
        for ambient, seen in minutes.items():
            frame = compose(images, layers, time, ambient, size)
            seen.add(hashlib.sha256(frame.tobytes()).digest())
            if ambient:
                red,green,blue = frame.split()
                max_channel = ImageChops.lighter(red, ImageChops.lighter(green,blue))
                peak = max(peak, size[0] * size[1] - max_channel.histogram()[0])
    assert all(len(values) == 1440 for values in minutes.values())
    dates = {hashlib.sha256(compose(images, layers, base + timedelta(days=day), False, size).tobytes()).digest()
             for day in range(366)}
    assert len(dates) == 366
    if limit:
        assert 0 < peak < size[0] * size[1] * limit
    return qa, {"edition":profile.name,"profil":code,"taille":list(size),"version_format":version,"images":len(images),
                "calques":len(layers),"rendus_verifies":len(qa),"minutes_actif":1440,"minutes_veille":1440 if limit else 0,"dates_distinctes":366,"pixels_veille_max":peak,
                "octets":package.stat().st_size,"sha256":hashlib.sha256(package.read_bytes()).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("editeur",type=Path)
    args=parser.parse_args()
    editor=args.editeur.resolve()
    module=importlib.util.spec_from_file_location("hwbin", editor/"hwbin.py")
    reader=importlib.util.module_from_spec(module)
    module.loader.exec_module(reader)
    totals=[]
    for profile in PROFILES:
        name = profile.name
        with TemporaryDirectory() as temp:
            work=Path(temp)
            originals,layers=design(profile,work)
            subprocess.run(["node",ROOT/"emballer.cjs",editor,work],check=True)
            frames,stats=verify(profile,work,reader,originals,layers)
            out=ROOT/"qa"/SLUG/name
            out.mkdir(parents=True,exist_ok=True)
            for view in ("actif","actif-veille","bissextile","minuit"):
                if view in frames:
                    frames[view].save(out/(view+".png"))
            shutil.copyfile(work/"cadran.hwt",ROOT/f"{SLUG}-{name}-0.1.0.hwt")
            totals.append(stats)
    print(json.dumps(totals,ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
