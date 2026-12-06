"""Trace an optical watch crystal through two curved dielectric interfaces."""
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from math import cos, pi, radians, sin, sqrt
from pathlib import Path

import numpy as np
from PIL import Image

SIZE = 466
CENTER = (SIZE - 1) / 2
APERTURE = 19.0
CRYSTAL_INDEX = 1.77
FRONT_RADIUS, BACK_RADIUS = 40., 48.
FRONT_TOP, BACK_TOP = 8.10, 6.35
BEZEL_RADIUS = 19.55
NEAR = 1e-4
INK = (18, 25, 32)


def unit(values):
    return values / np.maximum(np.linalg.norm(values, axis=-1, keepdims=True), 1e-9)


def dot(a, b):
    return np.sum(a * b, axis=-1)


def z_cap(radius, curvature, center_height):
    return center_height - curvature + np.sqrt(curvature**2 - np.asarray(radius)**2)


def sphere(origin, direction, radius, surface_top):
    center = np.array((0., 0., surface_top - radius))
    relative = origin - center
    b = dot(relative, direction)
    det = b**2 - dot(relative, relative) + radius**2
    root = np.sqrt(np.maximum(det, 0))
    near, far = -b - root, -b + root
    distance = np.where(near > NEAR, near, far)
    position = origin + distance[..., None] * direction
    normal = unit(position - center)
    hit = (det >= 0) & (distance > NEAR) & (normal[..., 2] > 0)
    return position, normal, distance, hit


def refract(direction, normal, n1, n2):
    ci = np.clip(-dot(direction, normal), 0, 1)
    eta = n1 / n2
    radical = 1 - eta**2 * (1 - ci**2)
    ct = np.sqrt(np.maximum(radical, 0))
    bent = direction * eta + (eta * ci - ct)[..., None] * normal
    rs = (n1 * ci - n2 * ct) / np.maximum(n1 * ci + n2 * ct, 1e-9)
    rp = (n2 * ci - n1 * ct) / np.maximum(n2 * ci + n1 * ct, 1e-9)
    fresnel = np.where(radical >= 0, (rs**2 + rp**2) / 2, 1.)
    return unit(bent), fresnel, radical >= 0


def reflect(direction, normal):
    return unit(direction - 2 * dot(direction, normal)[..., None] * normal)


def rxy(points):
    return np.hypot(points[..., 0], points[..., 1])


def camera(tilt, azimuth, width, jitter):
    az, t = radians(azimuth), radians(tilt)
    view = np.array((sin(az)*sin(t),cos(az)*sin(t),cos(t)))
    right = unit(np.cross(np.array((0., 1., 0.)), view))
    up = np.cross(view, right)
    y, x = np.mgrid[:SIZE,:SIZE]
    eye = view * 55 + np.array((0.,0.,2.2))
    origins = (eye + ((x-CENTER+jitter[0])*width/SIZE)[...,None]*right
               + ((CENTER-y+jitter[1])*width/SIZE)[...,None]*up)
    return origins, -view


@dataclass
class CrystalView:
    origin: np.ndarray
    ray: np.ndarray
    front: np.ndarray
    front_depth: np.ndarray
    front_light: np.ndarray
    front_fresnel: np.ndarray
    back: np.ndarray
    transmitted: np.ndarray
    internal_light: np.ndarray
    internal_fresnel: np.ndarray
    mask: np.ndarray

    def sample_coordinates(self,z=0):
        time = (z-self.back[...,2])/np.minimum(self.transmitted[...,2], -1e-8)
        spot = self.back + time[...,None]*self.transmitted
        scale = (CENTER-.15)/APERTURE
        return CENTER+spot[...,0]*scale,CENTER-spot[...,1]*scale


def trace(tilt=0, azimuth=131, index=CRYSTAL_INDEX, width=38.9, jitter=(0.,0.)):
    origin, ray = camera(tilt, azimuth, width, jitter)
    front, normal, depth, on_front = sphere(origin, ray, FRONT_RADIUS, FRONT_TOP)
    entering, reflectance, crosses_front = refract(ray, normal, 1., index)
    back, back_n, _, on_back = sphere(front + entering*NEAR, entering, BACK_RADIUS, BACK_TOP)
    escaping, reflectance_back, crosses_back = refract(entering, back_n, index, 1.)
    bounce = reflect(entering, back_n)
    exit_point, exit_n, _, on_exit = sphere(back + bounce*NEAR, bounce, FRONT_RADIUS, FRONT_TOP)
    escaped_bounce, _, escaped = refract(bounce, -exit_n, index, 1.)
    internal = reflectance_back * (1-reflectance)**2
    internal *= escaped & on_exit & (rxy(exit_point) < APERTURE)
    geometry = on_front & crosses_front & on_back & crosses_back & (rxy(back) < APERTURE+.2)
    coverage = np.clip((APERTURE-rxy(front))*18 + .52,0,1)*geometry
    return CrystalView(origin,ray,front,depth,reflect(ray,normal),reflectance,back,escaping,
                       escaped_bounce,internal,coverage)


def sample(image,xy):
    u,v = (np.clip(a,0,SIZE-1.000001) for a in xy)
    x,y = u.astype(int),v.astype(int)
    sx,sy = (u-x)[...,None],(v-y)[...,None]
    values = np.asarray(image.convert("RGBA"),dtype=float)/255
    values[...,0:3] *= values[...,3,None]
    top = values[y,x]*(1-sx) + values[y,x+1]*sx
    bottom = values[y+1,x]*(1-sx) + values[y+1,x+1]*sx
    rgba = top*(1-sy)+bottom*sy
    rgba[...,0:3] /= np.maximum(rgba[...,3,None],1.e-8)
    return rgba


def layer(pixels):
    return Image.fromarray(np.rint(np.clip(pixels,0,1)*255).astype("uint8"),"RGBA")


def transmission(view,image,height=0):
    pixels = sample(image,view.sample_coordinates(height))
    pixels[...,3] *= view.mask
    return layer(pixels)


def color(hex_code):
    return np.array(tuple(bytes.fromhex(hex_code.lstrip("#"))),dtype=float)/255


def strip(direction, bearing, incline, breadth, thickness):
    az,t = radians(bearing),radians(incline)
    axis = np.array((sin(az)*sin(t),cos(az)*sin(t),cos(t)))
    across = np.array((sin(az)*cos(t),cos(az)*cos(t),-sin(t)))
    along = np.cross(axis,across)
    u,v = dot(direction,along),dot(direction,across)
    return np.exp(-(u/breadth)**4 - (v/thickness)**4) * np.clip(dot(direction,axis),0,1)


def reflections(view,dial):
    p, q = view.front_light, view.internal_light
    key = dial.key
    # Two real ray paths see the same long studio strip at different coordinates.
    front_box = strip(p,key+179,36,.26,.026)
    front_key = strip(p,key,48,.33,.031)
    inside_box = strip(q,key+179,36,.26,.027)
    inside_key = strip(q,key,48,.33,.031)
    strong = view.front_fresnel * (2.45*front_box + 1.25*front_key)
    ghost = view.internal_fresnel * (.80*inside_box + .52*inside_key)
    rim = np.clip((rxy(view.front)-17.65)/1.35,0,1)**2
    ambient = view.front_fresnel * (.036 + .37*rim)
    cool = color(dial.cool)*.70+.26
    warm = color(dial.accent)*.81+.17
    ratio = (front_key + inside_key*.43)/(front_key + front_box + inside_key*.43 + inside_box*.30 + .01)
    pixel = np.empty((SIZE,SIZE,4))
    pixel[...,0:3] = (1-ratio[...,None])*cool+ratio[...,None]*warm
    pixel[...,3] = np.clip(strong+ghost+ambient,0,.35)*view.mask
    return layer(pixel)


def cylinder(view,radius,z_min,z_max):
    o,d = view.origin,view.ray
    a = dot(d[:2],d[:2])
    b = dot(o[...,:2],d[:2])
    c = dot(o[...,:2],o[...,:2])-radius**2
    det = b**2-a*c
    time = (-b-np.sqrt(np.maximum(det,0)))/max(a,1.e-8)
    p = o + time[...,None]*d
    hit = (a>1.e-8) & (det>=0) & (time>NEAR) & (p[...,2]>z_min) & (p[...,2]<z_max)
    return p,time,hit


def housing(view,dial):
    """Render the visible metal and the cylindrical cut edge in the oblique study."""
    o,d = view.origin,view.ray
    upper = float(z_cap(APERTURE,FRONT_RADIUS,FRONT_TOP))
    lower = float(z_cap(APERTURE,BACK_RADIUS,BACK_TOP))
    p,t,metal_hit = cylinder(view,BEZEL_RADIUS,-1.7,lower+.03)
    q,t_glass,side_hit = cylinder(view,APERTURE,lower,upper)
    metal_front = metal_hit & ((view.mask==0)|(t<view.front_depth))
    side_front = side_hit & ((view.mask==0)|(t_glass<view.front_depth)) & ~(metal_hit&(t<t_glass))
    plane_t = (lower-o[...,2])/d[2]
    rim_p = o+plane_t[...,None]*d
    radius = rxy(rim_p)
    ridge = (radius>APERTURE-.04)&(radius<BEZEL_RADIUS)&((view.mask==0)|(plane_t<view.front_depth))
    angle = np.arctan2(p[...,0],p[...,1])
    lighting = np.clip(.48+.34*np.cos(angle-2.18)+.17*np.cos(angle*2.0),.1,1)
    brushing = .008*np.sin(p[...,2]*36)+.004*np.sin(p[...,2]*63)
    metal = np.empty((SIZE,SIZE,4))
    metal[...,0:3]=(lighting+brushing)[...,None]*np.array((.39,.43,.47))
    metal[...,3]=metal_front | ridge
    metal[ridge,:3]=(.24,.285,.318)
    edge = np.empty_like(metal)
    edge[...,0:3]=color(dial.cool)*.40
    edge[...,3]=side_front*(.54+.33*np.sin((q[...,2]-lower)/(upper-lower)*pi))
    result = layer(metal)
    result.alpha_composite(layer(edge))
    return result


@lru_cache(maxsize=4)
def oblique_samples(angle):
    return tuple(trace(tilt=angle,width=45.8,jitter=(x,y)) for x,y in
                 ((-.25,-.25),(.25,-.25),(-.25,.25),(.25,.25)))


def oblique(dial,image,angle=28):
    pooled = np.zeros((SIZE,SIZE,4))
    for view in oblique_samples(angle):
        picture = transmission(view,image)
        picture.alpha_composite(reflections(view,dial))
        picture.alpha_composite(housing(view,dial))
        pixels = np.asarray(picture,dtype=float)/255
        pixels[...,0:3] *= pixels[...,3,None]
        pooled += pixels*.25
    pooled[...,0:3] /= np.maximum(pooled[...,3,None],1.e-8)
    return layer(pooled)


def mesh(path):
    """Save the same two caps and edge as a watertight OBJ, in millimetres."""
    spokes,rings = 96,16
    vertices,faces = [],[]
    edges = []
    for curvature, top, winding in ((FRONT_RADIUS,FRONT_TOP,False),(BACK_RADIUS,BACK_TOP,True)):
        hub = len(vertices)+1
        vertices.append((0.,0.,top))
        previous = []
        for ring in range(1,rings+1):
            radius = APERTURE*ring/rings
            current = []
            for i in range(spokes):
                angle = i*2*pi/spokes
                current.append(len(vertices)+1)
                vertices.append((radius*cos(angle),radius*sin(angle),z_cap(radius,curvature,top)))
            for i in range(spokes):
                j=(i+1)%spokes
                cap = [(hub,current[i],current[j])] if ring==1 else [
                    (previous[i],current[i],current[j]),(previous[i],current[j],previous[j])]
                faces.extend(face[::-1] if winding else face for face in cap)
            previous=current
        edges.append(previous)
    front,back=edges
    faces.extend((front[(i+1)%spokes],front[i],back[i],back[(i+1)%spokes]) for i in range(spokes))
    usage=Counter(tuple(sorted((face[i-1],face[i]))) for face in faces for i in range(len(face)))
    if set(usage.values())!={2}:
        raise ValueError("Crystal model has a non-manifold edge")
    path.write_text("\n".join(["# Double-curved watch crystal; coordinates are in millimetres",
        "mtllib Crystal.mtl","o Sapphire_Crystal","usemtl Sapphire",
        *(f"v {x:.6f} {y:.6f} {z:.6f}" for x,y,z in vertices),
        *("f "+" ".join(map(str,face)) for face in faces)])+"\n",encoding="ascii")
    path.with_suffix(".mtl").write_text("newmtl Sapphire\nKd 0.92 0.96 1.0\nKs 0.85 0.92 1.00\nNs 420\nNi 1.77\nd 0.24\nillum 7\n",encoding="ascii")
    return len(vertices),len(faces)
