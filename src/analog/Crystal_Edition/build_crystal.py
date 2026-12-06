"""Rebuild the cinematic dials with optically traced sapphire and corrected scenes."""
import argparse
import base64
import io
import json
from pathlib import Path
import runpy
from shutil import copyfile
import sys
import tempfile
from types import SimpleNamespace
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from playwright.sync_api import sync_playwright

import crystal_model as glass

ROOT = Path(__file__).resolve().parent
PREVIOUS = ROOT.parent / "Cinematic_Rework"
sys.path.insert(0,str(PREVIOUS))
CINEMA = runpy.run_path(str(PREVIOUS / "build_rework.py"))
BASE = CINEMA["BASE"]
OUT = ROOT / "exports"
S = glass.SIZE
SVG = "http://www.w3.org/2000/svg"
XLINK = "http://www.w3.org/1999/xlink"
ET.register_namespace("",SVG)
ET.register_namespace("xlink",XLINK)
LENS_PLANES = {
    "Cinematic-scene": (0.0,"Refracted-scene"),
    "Distant-air-and-particles": (.14,"Refracted-distant-air"),
    "Recessed-metal-wall": (.42,"Refracted-metal-well"),
    "Close-particles": (1.05,"Refracted-close-particles"),
}


def unpack_layer(node):
    ref = node.get(f"{{{XLINK}}}href") or node.get("href")
    if not ref or not ref.startswith("data:image/png;base64,"):
        raise ValueError(f"Invalid image in layer {node.get('id')}")
    image = Image.new("RGBA",(S,S))
    with Image.open(io.BytesIO(base64.b64decode(ref.split(",",1)[1]))) as raw:
        image.alpha_composite(raw.convert("RGBA"),(int(node.get("x","0")),int(node.get("y","0"))))
    return image


def image_node(name, image):
    markup = CINEMA["layer"](name,image)
    if not markup:
        return None
    root = ET.fromstring(CINEMA["svg"]("layer",markup))
    return root.find(f"{{{SVG}}}image")


def add_image(root,name,image):
    node=image_node(name,image)
    if node is not None:
        root.append(node)


def crop_reference(view):
    flat=glass.trace(index=1.)
    clear_u,clear_v=flat.sample_coordinates()
    u0,v0=view.sample_coordinates()
    usable=(view.mask>.99)&(flat.mask>.99)
    normal=np.hypot(u0-clear_u,v0-clear_v)
    center=normal[232:234,232:234]
    assert float(center.max())<.06 and float(np.percentile(normal[usable],90))>1
    prediction=(u0[232,381]-glass.CENTER)
    linear=(381-glass.CENTER)/prediction
    return float(linear), float(np.percentile(normal[usable],90)),float(np.max(normal[usable]))


def optical_checks(view,dial):
    incident=np.array((0.,0.,-1.))
    normal=np.array((0.,0.,1.))
    out,normal_r,_=glass.refract(incident,normal,1.,glass.CRYSTAL_INDEX)
    expect=((1-glass.CRYSTAL_INDEX)/(1+glass.CRYSTAL_INDEX))**2
    np.testing.assert_allclose(out,incident)
    np.testing.assert_allclose(normal_r,expect)
    _,faint,_=glass.refract(glass.unit(np.array((.98,0,-.19))),normal,1.,glass.CRYSTAL_INDEX)
    assert faint>normal_r
    thickness=float(glass.z_cap(glass.APERTURE,glass.FRONT_RADIUS,glass.FRONT_TOP)
                    - glass.z_cap(glass.APERTURE,glass.BACK_RADIUS,glass.BACK_TOP))
    assert .7<thickness<1.2
    scale,p90,maximum=crop_reference(view)
    check={"diameter_mm":2*glass.APERTURE,"index_of_refraction":glass.CRYSTAL_INDEX,
           "center_thickness_mm":glass.FRONT_TOP-glass.BACK_TOP,"edge_thickness_mm":round(thickness,3),
           "normal_uncoated_fresnel":round(float(normal_r),4),"sampled_grazing_fresnel":round(float(faint),4),
           "p90_front_refraction_displacement_px":round(p90,2),"maximum_front_refraction_displacement_px":round(maximum,2),
           "affine_alignment_scale_for_editable_vectors":round(scale,5)}
    grid=Image.new("RGBA",(S,S),"#101D28")
    draw=ImageDraw.Draw(grid)
    for pos in range(23,S-5,22):
        draw.line((pos,0,pos,S),fill="#5F8FA2",width=2)
        draw.line((0,pos,S,pos),fill="#5F8FA2",width=2)
    ring=101
    draw.ellipse((ring,ring,S-ring,S-ring),outline="#DFB27C",width=3)
    flat=glass.transmission(glass.trace(index=1.),grid)
    dome=glass.transmission(view,grid)
    dome.alpha_composite(glass.reflections(view,dial))
    angle=glass.oblique(dial,grid,28)
    presentation(("Reference rays / n = 1.00","Curved sapphire / n = 1.77","Tilted 28 degrees"),
                 (flat,dome,angle),"Refraction check","Same test grid through both interfaces",
                 OUT/"Crystal_Refraction_Check.png")
    return scale,check


def presentation(labels,images,title,subtitle,path):
    bg=Image.new("RGB",(1544,700),"#111921")
    draw=ImageDraw.Draw(bg)
    font=BASE["font"]
    draw.text((50,27),title,font=font("georgia.ttf",51),fill="#F3ECE0")
    draw.text((51,101),subtitle,font=font("segoeui.ttf",16),fill="#ACC1CB")
    draw.line((48,145,1496,145),fill="#32424D")
    for x,label,preview in zip((48,539,1030),labels,images):
        draw.text((x,174),label,font=font("segoeui.ttf",14),fill="#DAC0AD")
        field=Image.new("RGBA",(S,S),"#080D13")
        rgba=preview.convert("RGBA")
        shadow=Image.new("RGBA",(S,S))
        ImageDraw.Draw(shadow).ellipse((48,292,427,448),fill=(0,0,0,105))
        field.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(19)))
        field.alpha_composite(rgba)
        bg.paste(field.convert("RGB"),(x,201))
    bg.save(path,optimize=True)


def full_scene(new_scene,node,edited,zone):
    if not edited:
        return unpack_layer(node)
    with Image.open(new_scene) as source:
        return CINEMA["optics"].graded_scene(source,zone)


def face_layers(dial,view,scale,page,mockup,tmp):
    slug=f"{dial.id}-{dial.slug}"
    original=PREVIOUS/"exports"/"faces"/slug
    output=OUT/"faces"/slug
    output.mkdir(parents=True,exist_ok=True)
    tree=ET.parse(original/"Active.svg")
    old_root=tree.getroot()
    layered=ET.Element(old_root.tag,old_root.attrib)
    bare=ET.Element(old_root.tag,old_root.attrib)
    corrected=ROOT/"corrected_scenes"/f"{slug}.png"
    corrected_scene=corrected.is_file()
    transform=f"translate({glass.CENTER} {glass.CENTER}) scale({scale:.6f}) translate({-glass.CENTER} {-glass.CENTER})"
    pre=ET.Element(f"{{{SVG}}}g",{"id":"Editable-hands-and-dial","transform":transform})
    for child in old_root:
        name=child.get("id","")
        if name=="Convex-crystal-reflections":
            continue
        if name in LENS_PLANES:
            height,renamed=LENS_PLANES[name]
            pixels=(full_scene(corrected,child,corrected_scene,CINEMA["zone_points"](dial))
                    if name=="Cinematic-scene" else unpack_layer(child))
            add_image(bare,name,pixels)
            add_image(layered,renamed,glass.transmission(view,pixels,height))
        elif name=="Black-surround" or child.tag==f"{{{SVG}}}title":
            layered.append(child)
            bare.append(child)
        else:
            bare.append(child)
            if pre not in layered:
                layered.append(pre)
            pre.append(child)
    add_image(layered,"Sapphire-front-and-inner-reflections",glass.reflections(view,dial))
    ET.ElementTree(layered).write(output/"Active.svg",encoding="utf-8",xml_declaration=True)
    ET.ElementTree(bare).write(tmp/"bare.svg",encoding="utf-8",xml_declaration=True)
    flat=BASE["render"](page,tmp/"bare.svg",tmp/"bare.png")
    front=BASE["render"](page,output/"Active.svg",output/"Active.png")
    view28=glass.oblique(dial,flat)
    view28.save(output/"Crystal_28deg.png",optimize=True)
    mockup(front.resize((450,450),Image.Resampling.LANCZOS)).save(output/"On_Watch.jpg",quality=95)
    for name in ("Always_On.png","Always_On.svg"):
        copyfile(original/name,output/name)
    with Image.open(original/"Active.png") as old_img:
        older=old_img.convert("RGB")
    if dial.id=="06":
        presentation(("Previous treatment","Double-curved crystal","Crystal and housing / 28 degrees"),
                     (older,front,view28),"Cold Signal","Scene correction, ray-traced refraction and edge thickness",
                     OUT/"Cold_Signal_Crystal_Study.png")
    if dial.id in {"03","06","17"}:
        paired_scene=(older,front)
    else:
        paired_scene=None
    root=ET.tostring(layered,encoding="unicode")
    print(f"{dial.id} {dial.name}: traced crystal, 466 px, 28 degree render"
          +(", corrected scene" if corrected_scene else ""),flush=True)
    return (dial.id,dial.name,"Corrected plate" if corrected_scene else "Crystal study",
            BASE["frame_contents"](root),front,{
               "name":dial.name,"reference":False,"scene_corrected":corrected_scene,
               "original_time":dial.time,"layers":len(layered),"alternate_view_degrees":28,
            },paired_scene)


def pack():
    output=ROOT/"After_The_Weather_Crystal_Edition.zip"
    paths=[ROOT/name for name in ("README.md","RESEARCH_AND_AUDIT.md","EDIT_PROMPTS.json",
                                  "crystal_model.py","build_crystal.py")]
    paths.extend(sorted((ROOT/"corrected_scenes").glob("*.png")))
    paths.extend(sorted(p for p in OUT.rglob("*") if p.is_file()))
    with ZipFile(output,"w",ZIP_DEFLATED) as archive:
        for path in paths:
            archive.write(path,path.relative_to(ROOT))
    with ZipFile(output) as archive:
        assert archive.testzip() is None
        assert sum(name.endswith("/Active.svg") for name in archive.namelist())==18
        assert sum(name.endswith("/Crystal_28deg.png") for name in archive.namelist())==18


def main():
    option=argparse.ArgumentParser()
    option.add_argument("--face")
    choice=option.parse_args().face
    data=[SimpleNamespace(**v) for v in json.loads((PREVIOUS/"designs.json").read_text("utf-8-sig"))]
    selected=[dial for dial in data if choice in (None,dial.id)]
    if not selected:
        raise SystemExit("No requested face exists")
    cold=next(dial for dial in data if dial.id=="06")
    OUT.mkdir(exist_ok=True)
    view=glass.trace()
    scale,check=optical_checks(view,cold)
    check["mesh_vertices"],check["mesh_faces"]=glass.mesh(OUT/"Crystal.obj")
    mockup=runpy.run_path(str(BASE["WORKSPACE"]/"src/realistic/mockup.py"))["compose"]
    with tempfile.TemporaryDirectory() as directory, sync_playwright() as driver:
        exe=next((str(p) for p in BASE["CHROME"] if p.is_file()),None)
        browser=driver.chromium.launch(executable_path=exe,headless=True)
        page=browser.new_page(viewport={"width":S,"height":S},device_scale_factor=1)
        results=[face_layers(dial,view,scale,page,mockup,Path(directory)) for dial in selected]
        browser.close()
    if choice is None:
        refs=[CINEMA["accepted"](key) for key in ("01-last-light","18-umbra")]
        items=sorted([*refs,*(result[:6] for result in results)],key=lambda item:item[0])
        CINEMA["review"].__globals__["OUT"]=OUT
        CINEMA["gallery"].__globals__["OUT"]=OUT
        CINEMA["gallery"](items)
        for board in sorted(OUT.glob("Figma_Board_*.svg")):
            markup=board.read_text(encoding="utf-8")
            board.write_text(markup.replace("Cinematic edition /","Crystal edition /"),encoding="utf-8")
        review_sheet(items,OUT/"Crystal_Edition_Collection.png")
        old,new=zip(*(res[-1] for res in results if res[-1] is not None))
        checks=tuple(res[1] for res in results if res[-1] is not None)
        correction_sheet(checks,old,new)
        (OUT/"verification.json").write_text(json.dumps({
            "optical_model":check,"faces":[row[5] for row in items]
        },indent=2)+"\n",encoding="utf-8")
        pack()
    print(json.dumps(check),flush=True)


def review_sheet(items,path):
    width,step,height=224,248,1168
    image=Image.new("RGB",(1286,height),"#131A21")
    draw=ImageDraw.Draw(image)
    font=BASE["font"]
    draw.text((36,22),"AFTER THE WEATHER / CRYSTAL",font=font("georgia.ttf",35),fill="#ECE7DB")
    draw.text((37,73),"18 ray-traced glass studies and two retained references",
              font=font("segoeui.ttf",15),fill="#9EB4BE")
    for index,(_,name,status,_,preview,_) in enumerate(items):
        x,y=36+index%5*step,111+index//5*258
        thumb=BASE["circular_scene"](preview).resize((width,width),Image.Resampling.LANCZOS)
        image.paste(thumb,(x,y),thumb)
        draw.text((x,y+width+5),name,font=font("segoeui.ttf",15),fill="#F0ECE2")
    image.save(path,optimize=True)


def correction_sheet(names,old,new):
    image=Image.new("RGB",(1008,1520),"#131A21")
    draw=ImageDraw.Draw(image)
    font=BASE["font"]
    for column,label in enumerate(("Previous","Corrected scene and crystal")):
        draw.text((26+column*488,14),label,font=font("segoeui.ttf",17),fill="#D3D9D9")
    for index,(name,a,b) in enumerate(zip(names,old,new)):
        y=48+index*488
        for x,p in ((26,a),(514,b)):
            image.paste(p,(x,y))
        draw.text((26,y+467),name,font=font("segoeui.ttf",14),fill="#E6DDD0")
    image.save(OUT/"Scene_Corrections.png",optimize=True)


if __name__=="__main__":
    main()
