#!/usr/bin/env python3
"""Build a Kodi HTTPS repository tree for a host supplied by its owner."""
import argparse, hashlib, shutil, zipfile
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET
import html
EXT_ID="plugin.video.dizifrar"
REPO_ID="repository.dizifrar"
VERSION="1.0.0"

def build(base, output):
    base=base.rstrip("/")+"/"
    u=urlsplit(base)
    if u.scheme!="https" or not u.netloc or u.query or u.fragment or u.username:
        raise ValueError("Use a public HTTPS base URL without query or fragment.")
    root=Path(__file__).resolve().parent
    output=Path(output).resolve()
    output.mkdir(parents=True,exist_ok=True)
    pack=root/(EXT_ID+"-"+VERSION+".zip")
    extdir=output/EXT_ID
    extdir.mkdir(exist_ok=True)
    shutil.copyfile(pack,extdir/pack.name)
    with zipfile.ZipFile(pack) as z:
        addon=ET.fromstring(z.read(EXT_ID+"/addon.xml"))
        icon=z.read(EXT_ID+"/icon.png")
    (extdir/"icon.png").write_bytes(icon)
    repo=ET.Element("addon",id=REPO_ID,name="Dizi FR & AR Repository",version=VERSION,**{"provider-name":"Dizi FR AR"})
    extension=ET.SubElement(repo,"extension",point="xbmc.addon.repository")
    directory=ET.SubElement(extension,"dir",minversion="21.0.0")
    ET.SubElement(directory,"info").text=base+"addons.xml"
    ET.SubElement(directory,"checksum").text=base+"addons.xml.md5"
    ET.SubElement(directory,"datadir").text=base
    meta=ET.SubElement(repo,"extension",point="xbmc.addon.metadata")
    ET.SubElement(meta,"summary",lang="fr_FR").text="Dépôt Dizi FR & AR"
    ET.SubElement(meta,"description",lang="fr_FR").text="Extension vidéo de sources officielles."
    ET.SubElement(meta,"platform").text="all"
    assets=ET.SubElement(meta,"assets")
    ET.SubElement(assets,"icon").text="icon.png"
    all_addons=ET.Element("addons")
    all_addons.extend([addon,repo])
    data=ET.tostring(all_addons,encoding="utf-8",xml_declaration=True)
    (output/"addons.xml").write_bytes(data)
    (output/"addons.xml.md5").write_text(hashlib.md5(data).hexdigest(),encoding="ascii")
    repodir=output/REPO_ID
    repodir.mkdir(exist_ok=True)
    repo_zip=repodir/(REPO_ID+"-"+VERSION+".zip")
    with zipfile.ZipFile(repo_zip,"w",zipfile.ZIP_DEFLATED) as z:
        z.writestr(REPO_ID+"/addon.xml",ET.tostring(repo,encoding="utf-8",xml_declaration=True))
        z.writestr(REPO_ID+"/icon.png",icon)
    (repodir/"icon.png").write_bytes(icon)
    shutil.copyfile(repo_zip,output/repo_zip.name)
    (output/"index.html").write_text('<!doctype html><html lang="fr"><meta charset="utf-8"><title>Dizi FR &amp; AR</title><h1>Dizi FR &amp; AR</h1><p>Dépôt Kodi Android TV</p><a href="'+html.escape(repo_zip.name)+'">'+html.escape(repo_zip.name)+'</a></html>',encoding="utf-8")
    print("Repository generated:",output)
    print("Kodi file source:",base)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("base_url",help="Public HTTPS base URL where output files will be hosted")
    p.add_argument("--out",default="dist")
    a=p.parse_args()
    build(a.base_url,a.out)
