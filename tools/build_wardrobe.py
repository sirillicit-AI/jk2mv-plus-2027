#!/usr/bin/env python3
"""Build the shared wardrobe PK3 from the original Reborn 1337 Precision art."""
import argparse
import io
import itertools
from pathlib import Path
import zipfile

from PIL import Image, ImageDraw, ImageEnhance, ImageOps

PREFIX = "models/players/reborn"
ART = f"{PREFIX}/wardrobe"
COUNTS = (3, 5, 3, 3, 4, 5, 4, 3)


def load(pack, name, size):
    path = f"{PREFIX}/skin1337/{name}.png"
    return Image.open(io.BytesIO(pack.read(path))).convert("RGB").resize(size, Image.Resampling.LANCZOS)


def write_image(pack, name, image):
    buffer = io.BytesIO()
    image.save(buffer, "JPEG", quality=91, subsampling=0)
    pack.writestr(f"{ART}/{name}.jpg", buffer.getvalue())


def tinted(image, shadow, highlight):
    return ImageOps.colorize(ImageOps.grayscale(image), shadow, highlight)


def face_variant(face, color, eyewear, ears):
    tones = ((1, 1, 1), (1.26, 1.11, 1.05), (.75, .72, .72))
    variant = Image.merge("RGB", tuple(channel.point(lambda p: min(255, int(p * factor)))
                                       for channel, factor in zip(face.split(), tones[color])))
    draw = ImageDraw.Draw(variant)
    if color == 1:
        draw.line((333, 102, 344, 131, 355, 151), fill=(167, 109, 95), width=2)
    elif color == 2:
        draw.line((235, 292, 244, 304, 260, 309), fill=(52, 30, 33), width=3)
    if eyewear == 1:
        for x in (220, 373):
            draw.rounded_rectangle((x-43, 109, x+43, 150), radius=12, outline=(75, 103, 124), width=5)
        draw.line((263, 120, 291, 115, 330, 120), fill=(117, 154, 180), width=4)
    elif eyewear == 2:
        draw.polygon([(161,110),(212,98),(293,110),(377,100),(434,113),
                      (419,150),(374,166),(294,148),(223,166),(174,151)],
                     fill=(22, 42, 55), outline=(113, 207, 220), width=4)
        draw.line((175,120,226,113,294,123,372,111,423,123),fill=(80,142,168),width=3)
    if ears:
        for x,y in ((118,183),(466,185)):
            if ears == 1:
                draw.ellipse((x-5,y-4,x+5,y+6),fill=(205,224,229),outline=(59,86,98),width=2)
            else:
                draw.ellipse((x-7,y-2,x+8,y+20),outline=(237,167,70),width=4)
    return variant


def head_variant(hood, style):
    colors = [((11,17,29),(132,161,178)),((14,23,29),(147,164,171)),
              ((13,17,36),(128,157,191)),((29,22,18),(185,138,85)),((27,13,22),(151,96,123))]
    image = tinted(hood, *colors[style])
    d = ImageDraw.Draw(image)
    if style in (1, 4):
        tone = (110,142,150) if style == 1 else (176,104,125)
        d.line([(284,58),(315,20),(403,9),(465,42),(482,75)], fill=tone, width=9, joint="curve")
        d.line([(265,160),(302,168),(318,184),(389,192),(458,165)], fill=tone, width=4)
        for x in range(314,417,10):
            d.line((x,21,x-8,42),fill=(54,55,66),width=1)
    elif style == 2:
        d.arc((272,14,488,218),194,348,fill=(98,169,199),width=8)
        for x,y in ((281,136),(470,137),(42,203),(215,220)):
            d.ellipse((x-13,y-18,x+13,y+18),fill=(20,31,49),outline=(101,184,213),width=4)
    elif style == 3:
        d.line([(16,214),(78,180),(173,166),(234,190)],fill=(255,170,66),width=5,joint="curve")
        d.line([(294,60),(287,110),(306,162),(270,213)],fill=(85,206,224),width=4,joint="curve")
    return image


def top_variant(torso, style, accessory):
    colors = [((12,19,30),(132,157,175)),((19,23,17),(167,167,125)),
              ((13,14,24),(152,161,180)),((27,16,21),(191,116,105))]
    image = tinted(torso, *colors[style])
    d = ImageDraw.Draw(image)
    if style == 2:
        for x in (185,530):
            d.polygon([(x-45,39),(x,114),(x+45,39),(x+16,126),(x,148),(x-16,126)],
                      fill=(67,78,97),outline=(134,153,173),width=3)
            d.polygon([(x-8,116),(x+9,116),(x+5,221),(x,245),(x-5,221)],fill=(107,36,51))
    if style == 1:
        for x in (178,520):
            d.line((x,113,x,330),fill=(165,159,104),width=4)
    if style == 3:
        for x in (142,499):
            for y in (134,171,208,245):
                d.rounded_rectangle((x-30,y,x+32,y+19),radius=3,outline=(176,120,106),width=2)
    if accessory == 1:
        d.line([(101,55),(159,133),(235,285),(287,379)],fill=(33,29,23),width=14,joint="curve")
        d.line([(101,55),(159,133),(235,285),(287,379)],fill=(156,126,74),width=3,joint="curve")
        d.rounded_rectangle((144,135,169,163),radius=4,outline=(207,183,111),width=4)
    elif accessory == 2:
        d.polygon([(100,171),(122,185),(115,207),(86,207),(78,185)],outline=(249,167,76),width=4)
        d.line((90,193,100,183,110,193,100,202),fill=(255,200,99),width=3)
    return image


def leg_variant(boots, legs, shoes):
    leg_colors = [((13,23,39),(130,153,172)),((27,25,34),(179,143,103)),
                  ((26,13,27),(154,100,128)),((24,29,32),(156,170,170)),((26,27,16),(160,156,97))]
    shoe_colors = [((19,20,32),(141,151,177)),((22,29,30),(178,204,189)),
                   ((31,18,16),(181,121,88)),((31,13,27),(164,112,164))]
    image=tinted(boots,*leg_colors[legs])
    outsole=tinted(boots,*shoe_colors[shoes])
    # This atlas includes footwear and leg islands. Preserve the surface's UV placement.
    mask=Image.new("L",boots.size)
    md=ImageDraw.Draw(mask)
    md.polygon([(0,365),(135,340),(178,340),(258,365),(275,504),(0,512)],fill=255)
    image.paste(outsole,(0,0),mask)
    d=ImageDraw.Draw(image)
    if legs==1:
        d.polygon([(26,267),(120,264),(126,341),(35,347)],fill=(153,110,85))
        d.polygon([(154,264),(245,267),(235,349),(146,341)],fill=(153,110,85))
    elif legs==3:
        for x in (48,220):
            d.line((x,218,x+7,349),fill=(127,170,182),width=4)
    elif legs==4:
        for x in (55,196):
            d.rounded_rectangle((x,261,x+37,303),radius=4,outline=(178,168,104),width=4)
    if shoes in (1,3):
        for y in (394,409,424):
            for x in (60,188):
                d.line((x,y,x+27,y-4),fill=(187,217,206) if shoes==1 else (211,149,211),width=4)
    return image


def build(source, destination):
    with zipfile.ZipFile(source) as original, zipfile.ZipFile(destination,"w",zipfile.ZIP_DEFLATED) as pack:
        face=load(original,"face",(512,512))
        hood=load(original,"hood",(512,512))
        torso=load(original,"torso",(1024,512))
        boots=load(original,"boots",(512,512))
        skin=original.read(f"{PREFIX}/model_1337.skin").decode()
        pack.writestr("gfx/jk2mv/wardrobe_portrait.png", original.read(f"{PREFIX}/icon_1337.png"))
        for f,e,r in itertools.product(range(3),repeat=3):
            write_image(pack,f"face{f}{e}{r}",face_variant(face,f,e,r))
        for h in range(5):
            write_image(pack,f"head{h}",head_variant(hood,h))
        for t,a in itertools.product(range(4),range(3)):
            write_image(pack,f"top{t}{a}",top_variant(torso,t,a))
        for l,s in itertools.product(range(5),range(4)):
            write_image(pack,f"legs{l}{s}",leg_variant(boots,l,s))
        for part in ("hands","hips","flap"):
            write_image(pack,part,load(original,part,(512,512)))
        for indices in itertools.product(*(range(count) for count in COUNTS)):
            f,h,e,r,t,l,s,a=indices
            prefix=f"{PREFIX}/skin1337/"
            replacements={"face":f"face{f}{e}{r}","hood":f"head{h}","torso":f"top{t}{a}","boots":f"legs{l}{s}"}
            # Replace only the custom material references. Cap and mouth materials use the installed game.
            lines=[]
            for line in skin.splitlines():
                surface,material=line.split(",",1)
                if material.startswith(prefix):
                    part=material[len(prefix):]
                    material=f"{ART}/{replacements.get(part,part)}"
                lines.append(f"{surface},{material}")
            ident=''.join(map(str,indices))
            pack.writestr(f"{PREFIX}/model_w{ident}.skin","\n".join(lines)+"\n")
    with zipfile.ZipFile(destination) as pack:
        assert pack.testzip() is None
        assert f"{PREFIX}/model_w00000000.skin" in pack.namelist()
    print(f"{destination}: {destination.stat().st_size:,} bytes")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reborn_precision",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    build(args.reborn_precision,args.output)
