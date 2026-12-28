import os,runpy,sys,types
from urllib.parse import urlparse
from pathlib import Path
p=Path("plugin.video.dizifrar/main.py").resolve()
rows=[]; ended=[]; notices=[]
class Tag:
    def __getattr__(self,key): return lambda *v:None
class ListItem:
    def __init__(self,label): self.label=label;self.props={}
    def getVideoInfoTag(self): return Tag()
    def setProperty(self,k,v): self.props[k]=v
    def setArt(self,a): pass
class Dialog:
    def notification(self,*a): notices.append(a)
    def ok(self,*a): notices.append(a)
    def input(self,*a,**k): return "Emin Günenç"
sys.modules["xbmc"]=types.SimpleNamespace(log=lambda *a:None,LOGERROR=4)
sys.modules["xbmcaddon"]=types.SimpleNamespace()
sys.modules["xbmcgui"]=types.SimpleNamespace(ListItem=ListItem,Dialog=Dialog,NOTIFICATION_INFO=1,NOTIFICATION_ERROR=2,INPUT_ALPHANUM=3)
sys.modules["xbmcplugin"]=types.SimpleNamespace(addDirectoryItem=lambda h,u,li,isFolder:rows.append((li.label,u,isFolder,li.props)),endOfDirectory=lambda h,**kw:ended.append(kw))
def run(q):
    rows.clear();ended.clear();notices.clear()
    sys.argv=["plugin://plugin.video.dizifrar/","1",q]
    runpy.run_path(str(p),run_name="__main__")
    assert ended and ended[-1].get("succeeded",True), (q,notices)
    return list(rows)
assert len(run(""))==11
assert len(run("?action=list&lang=fr"))==1
assert len(run("?action=list&lang=ar"))==2
assert len(run("?action=list&lang=unknown"))==4
assert len(run("?action=genres"))==2
assert len(run("?action=years"))==4
assert len(run("?action=year&value=2025"))==2
assert len(run("?action=search"))==1
arafta=run("?action=series&id=arafta")
assert any("video_id=p_nZx6JnqxA" in u and not f and props["IsPlayable"]=="true" for _,u,f,props in arafta)
assert any("/channel/UCMbIx110LxfFHQCJCbw02fw/" in u and f for _,u,f,_ in arafta)
osman=run("?action=series&id=osman")
assert any("video_id=Fk6Ht0bxAMg" in u and not f for _,u,f,_ in osman)
assert len(run("?action=arabic"))==2
assert len(run("?action=films"))==3
assert len(run("?action=cinema"))==6
assert len(run("?action=platforms"))==4
run("?action=platform&index=0")
run("?action=help")
print("Menus, recherche, filtrage, liens de lecture et structure : OK (simulation API Kodi).")
