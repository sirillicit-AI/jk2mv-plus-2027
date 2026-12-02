"""Build small original MD3 wardrobe meshes in player-relative head coordinates."""
import io
import math
import struct

from PIL import Image

DIRECTORY = "models/players/reborn/wardrobe"
PALETTE = {
    "navy": (30, 45, 53), "trim": (83, 116, 130), "cyan": (28, 157, 184),
    "wine": (85, 36, 55), "amber": (175, 102, 29), "glass": (36, 103, 128),
}


class Mesh:
    def __init__(self):
        self.parts = {}

    def triangle(self, material, a, b, c):
        self.parts.setdefault(material, []).extend((a, b, c))

    def quad(self, material, a, b, c, d):
        self.triangle(material, a, b, c)
        self.triangle(material, a, c, d)

    def band(self, material, low, high, start=0, stop=360, count=18):
        def point(row, angle):
            x, y, z, rx, ry = row
            angle = math.radians(angle)
            return x + rx * math.cos(angle), y + ry * math.sin(angle), z
        for i in range(count):
            a = start + (stop-start)*i/count
            b = start + (stop-start)*(i+1)/count
            self.quad(material, point(low, a), point(low, b), point(high, b), point(high, a))

    def box(self, material, mins, maxs):
        x, y, z = mins
        X, Y, Z = maxs
        a,b,c,d=(x,y,z),(X,y,z),(X,Y,z),(x,Y,z)
        A,B,C,D=(x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z)
        for face in [(a,d,c,b),(A,B,C,D),(a,b,B,A),(b,c,C,B),(c,d,D,C),(d,a,A,D)]:
            self.quad(material,*face)

    def capsule(self, material, center, radius):
        x,y,z=center
        rings=[]
        for j in range(7):
            a=math.pi*j/6
            rings.append([(x+radius[0]*math.sin(a)*math.cos(2*math.pi*i/12),
                           y+radius[1]*math.sin(a)*math.sin(2*math.pi*i/12),
                           z+radius[2]*math.cos(a)) for i in range(13)])
        for upper,lower in zip(rings,rings[1:]):
            for i in range(12):
                self.quad(material,lower[i],lower[i+1],upper[i+1],upper[i])

    def encode(self, name):
        surfaces=[]
        points=[point for part in self.parts.values() for point in part]
        for material, part in self.parts.items():
            count=len(part)
            layout=108
            triangles=b"".join(struct.pack("<3i",i,i+2,i+1) for i in range(0,count,3))
            shader=struct.pack("<64si",f"{DIRECTORY}/gear_{material}".encode(),0)
            uv=struct.pack("<2f",.5,.5)*count
            vertices=bytearray()
            for i in range(0,count,3):
                a,b,c=part[i:i+3]
                u=[b[j]-a[j] for j in range(3)]
                v=[c[j]-a[j] for j in range(3)]
                normal=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]
                length=math.sqrt(sum(x*x for x in normal)) or 1
                lat=int(math.atan2(normal[1],normal[0])*255/(2*math.pi))&255
                lng=int(math.acos(max(-1,min(1,normal[2]/length)))*255/(2*math.pi))&255
                for x,y,z in (a,b,c):
                    vertices.extend(struct.pack("<3hH",round(x*64),round(y*64),round(z*64),(lat<<8)|lng))
            offsets=[layout,layout+len(triangles),layout+len(triangles)+len(shader),
                     layout+len(triangles)+len(shader)+len(uv)]
            end=offsets[-1]+len(vertices)
            header=struct.pack("<4s64s10i",b"IDP3",material.encode(),0,1,1,count,count//3,*offsets,end)
            surfaces.append(header+triangles+shader+uv+vertices)
        frame=struct.pack("<10f16s",*(min(p[i] for p in points) for i in range(3)),
                          *(max(p[i] for p in points) for i in range(3)),0,0,0,25,b"wardrobe")
        body=b"".join(surfaces)
        header=struct.pack("<4si64s9i",b"IDP3",15,name.encode(),0,1,0,len(surfaces),0,
                           108,164,164,164+len(body))
        return header+frame+body


def accessory(name):
    m=Mesh()
    if name in ("cap","beanie","techhood"):
        material={"cap":"navy","beanie":"wine","techhood":"navy"}[name]
        base=(0,0,-1.3,5.15,4.75)
        lip=(0,0,-.5,5.2,4.8)
        m.band("trim",base,lip)
        mid=(-.1,0,1.8,4.45,4.05)
        m.band(material,lip,mid)
        m.band(material,mid,(-.3,0,3.15,0,0))
        if name=="cap":
            m.band("navy",(0,0,-1.25,5.05,4.74),(1.3,0,-1.55,5.9,4.1),-47,47)
            m.band("trim",(1.3,0,-1.55,5.9,4.1),(1.3,0,-1.8,5.9,4.1),-47,47)
        if name=="techhood":
            m.band("cyan",(0,0,-1.1,5.25,4.85),(0,0,-.8,5.25,4.85),-160,160)
    elif name=="headphones":
        for side in (-1,1):
            m.capsule("navy",(-.3,side*4.95,-5.6),(2.65,1.1,3.15))
            m.capsule("cyan",(-.3,side*5.8,-5.6),(1.16,.35,1.4))
            m.box("trim",(-.8,side*4.9-.28,-3.8),(.2,side*4.9+.28,-.45))
        for i in range(12):
            a,b=math.pi*i/12,math.pi*(i+1)/12
            ya,za=4.95*math.cos(a),-.45+1.85*math.sin(a)
            yb,zb=4.95*math.cos(b),-.45+1.85*math.sin(b)
            m.quad("trim",(-.5,ya,za),(.6,ya,za),(.6,yb,zb),(-.5,yb,zb))
    elif name=="glasses":
        for side in (-1,1):
            cy=side*2.25
            for mins,maxs in [
                ((4.45,cy-1.85,-4.88),(4.83,cy+1.85,-4.49)),
                ((4.45,cy-1.85,-6.78),(4.83,cy+1.85,-6.37)),
                ((4.45,cy-1.85,-6.52),(4.83,cy-1.48,-4.65)),
                ((4.45,cy+1.48,-6.52),(4.83,cy+1.85,-4.65)),
            ]:
                m.box("trim",mins,maxs)
            m.box("navy",(0.5,side*4.08-.14,-5.3),(4.53,side*4.08+.14,-4.96))
        m.box("trim",(4.48,-.5,-5.43),(4.79,.5,-5.13))
    elif name=="visor":
        m.box("glass",(4.45,-4.08,-6.5),(4.88,4.08,-4.24))
        m.box("cyan",(4.79,-4.08,-4.46),(5.02,4.08,-4.27))
    elif name=="studs":
        for side in (-1,1):
            m.capsule("trim",(.15,side*4.7,-8.5),(.43,.38,.43))
    else:
        for side in (-1,1):
            for i in range(14):
                a,b=2*math.pi*i/14,2*math.pi*(i+1)/14
                y=side*4.72
                p=(.15+.68*math.cos(a),y,-9.2+.92*math.sin(a))
                q=(.15+.68*math.cos(b),y,-9.2+.92*math.sin(b))
                m.quad("amber",p,q,(q[0]*.77,q[1]+.1,-9.2+(q[2]+9.2)*.76),
                       (p[0]*.77,p[1]+.1,-9.2+(p[2]+9.2)*.76))
    if name in ("cap", "beanie", "techhood"):
        for material, points in m.parts.items():
            m.parts[material] = [(x, y, z - 1.15) for x, y, z in points]
    if name in ("glasses", "visor"):
        for material, points in m.parts.items():
            m.parts[material] = [(x, y, z + 1.4) for x, y, z in points]
    return m


def add_accessories(pack):
    for material,color in PALETTE.items():
        im=Image.new("RGB",(16,16),color)
        output=io.BytesIO()
        im.save(output,"JPEG",quality=96)
        pack.writestr(f"{DIRECTORY}/gear_{material}.jpg",output.getvalue())
    for name in ("cap","headphones","techhood","beanie","glasses","visor","studs","hoops"):
        pack.writestr(f"{DIRECTORY}/{name}.md3",accessory(name).encode(name))
