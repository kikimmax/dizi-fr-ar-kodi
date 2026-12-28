# -*- coding: utf-8 -*-
"""Directory of verified publisher sources; delegates playback to YouTube for Kodi."""
import json
import os
import sys
import unicodedata
from urllib.parse import parse_qs, urlencode
import xbmc
import xbmcgui
import xbmcplugin
import xbmcaddon

BASE = sys.argv[0]
HANDLE = int(sys.argv[1])
Q = {k:v[0] for k,v in parse_qs(sys.argv[2].lstrip("?")).items()}
ROOT = os.path.dirname(os.path.abspath(__file__))
YOUTUBE = "plugin://plugin.video.youtube"
with open(os.path.join(ROOT,"resources","catalogue.json"), encoding="utf-8") as f:
    CATALOGUE = json.load(f)
BY_ID = {s["id"]:s for s in CATALOGUE}

def url(**params):
    return BASE+"?"+urlencode(params)

def item(label, target, folder=True, plot="", media=None):
    li = xbmcgui.ListItem(label=label)
    if plot or media:
        tag=li.getVideoInfoTag()
        tag.setPlot(plot)
        if media:
            tag.setTitle(media["title"])
            tag.setYear(media["year"])
            tag.setGenres([media["genre"]])
    if not folder:
        li.setProperty("IsPlayable", "true")
    else:
        li.setArt({"icon":os.path.join(ROOT,"icon.png")})
    xbmcplugin.addDirectoryItem(HANDLE, target, li, isFolder=folder)

def category(label, **params):
    item(label,url(**params))

def video(label, video_id, plot=""):
    item(label,YOUTUBE+"/play/?"+urlencode({"video_id":video_id}),False,plot)

def series(s):
    plot=s["status"]+"\n"+s["notes"]+"\n"+", ".join(s["cast"])
    item(s["title"]+"  •  "+str(s["year"]),url(action="series",id=s["id"]),True,plot,s)

def normalize(text):
    return "".join(c for c in unicodedata.normalize("NFKD", text.casefold()) if not unicodedata.combining(c))

def show_results(rows):
    for s in sorted(rows,key=lambda s:normalize(s["title"])):
        series(s)
    if not rows:
        xbmcgui.Dialog().notification("Dizi FR & AR","Aucun résultat dans le catalogue local.",xbmcgui.NOTIFICATION_INFO,4000)

def main():
    action=Q.get("action","home")
    if action=="home":
        category("Français • Sous-titres confirmés",action="list",lang="fr")
        category("العربية • Sous-titres confirmés",action="list",lang="ar")
        category("Autres séries en VO • Sous-titres à vérifier",action="list",lang="unknown")
        category("Chaînes arabes officielles • Doublage et sous-titres",action="arabic")
        category("Par genre",action="genres")
        category("Par année",action="years")
        category("Rechercher un titre ou un acteur",action="search")
        category("Aide • Activer les sous-titres",action="help")
    elif action=="list":
        lang=Q.get("lang","")
        show_results([s for s in CATALOGUE if (not s["langs"] if lang=="unknown" else lang in s["langs"])])
    elif action=="genres":
        for g in sorted({s["genre"] for s in CATALOGUE}): category(g,action="genre",value=g)
    elif action=="genre":
        show_results([s for s in CATALOGUE if s["genre"]==Q.get("value")])
    elif action=="years":
        for y in sorted({s["year"] for s in CATALOGUE},reverse=True): category(str(y),action="year",value=y)
    elif action=="year":
        show_results([s for s in CATALOGUE if str(s["year"])==Q.get("value")])
    elif action=="search":
        query=xbmcgui.Dialog().input("Titre ou acteur",type=xbmcgui.INPUT_ALPHANUM)
        if query.strip():
            needle=normalize(query.strip())
            show_results([s for s in CATALOGUE if needle in normalize(s["title"]+" "+" ".join(s["cast"]))])
    elif action=="series":
        s=BY_ID.get(Q.get("id",""))
        if s:
            if "episode" in s:
                video("Épisode 1 • "+s["status"],s["episode"],s["notes"])
            if "channel" in s:
                item("Voir la chaîne officielle • Épisodes et playlists",YOUTUBE+"/channel/"+s["channel"]+"/",True,s["notes"])
            if s["id"]=="arafta":
                item("Saison 1 • Playlist des épisodes",YOUTUBE+"/playlist/PLV-aWKV2o11Vjr9JUIUScHj-qweNqrkP3/",True,s["notes"])
    elif action=="arabic":
        item("atv عربي • Chaîne de télévision",YOUTUBE+"/channel/UCVsKm3cA7NUB7eNY4N0i2Bg/",True,"Séries doublées et sous-titrées ; vérifier la vidéo.")
        item("المؤسس عثمان • Chaîne ATV en arabe",YOUTUBE+"/channel/UCbBKamm-NPxA7p3XrYwr8aQ/",True,"Versions doublées et sous-titrées.")
    elif action=="help":
        xbmcgui.Dialog().ok("Dizi FR & AR","Pendant la lecture, ouvrez le menu Sous-titres du lecteur Kodi et choisissez Français ou Arabe si disponible. Activez les sous-titres dans les réglages de l’extension YouTube si nécessaire. Certains épisodes sont doublés, géobloqués ou nécessitent une connexion. Cette extension ne crée pas de sous-titres.")
    xbmcplugin.endOfDirectory(HANDLE,cacheToDisc=False)

if __name__=="__main__":
    try:
        main()
    except Exception as exc:
        xbmc.log("Dizi FR AR: "+str(exc),xbmc.LOGERROR)
        xbmcgui.Dialog().notification("Dizi FR & AR","Impossible d’ouvrir ce menu.",xbmcgui.NOTIFICATION_ERROR,5000)
        xbmcplugin.endOfDirectory(HANDLE,succeeded=False)
