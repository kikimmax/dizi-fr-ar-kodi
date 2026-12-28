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
with open(os.path.join(ROOT,"resources","arabic_sources.json"), encoding="utf-8") as f:
    ARABIC = json.load(f)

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
        category("أفلام عربية • Films arabes complets",action="films")
        category("قنوات السينما • Chaînes de cinéma et télévision",action="cinema")
        category("Plateformes officielles • Applications externes",action="platforms")
        category("Dailymotion • Extension Kodi officielle",action="dailymotion")
        category("Français • Sous-titres confirmés",action="list",lang="fr")
        category("العربية • Sous-titres confirmés",action="list",lang="ar")
        category("Autres séries en VO • Sous-titres à vérifier",action="list",lang="unknown")
        category("Chaînes arabes officielles • Doublage et sous-titres",action="arabic")
        category("Par genre",action="genres")
        category("Par année",action="years")
        category("Rechercher un film, une série ou un acteur",action="search")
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
            series_matches=[s for s in CATALOGUE if needle in normalize(s["title"]+" "+" ".join(s["cast"]))]
            film_matches=[f for f in ARABIC["films"] if needle in normalize(f["label"]+" "+f["cast"])]
            for s in series_matches: series(s)
            for f in film_matches: video(f["label"],f["video"],f["source"])
            if not series_matches and not film_matches: show_results([])
    elif action=="series":
        s=BY_ID.get(Q.get("id",""))
        if s:
            if "episode" in s:
                video("Épisode 1 • "+s["status"],s["episode"],s["notes"])
            if "channel" in s:
                item("Voir la chaîne officielle • Épisodes et playlists",YOUTUBE+"/channel/"+s["channel"]+"/",True,s["notes"])
            if s["id"]=="arafta":
                item("Saison 1 • Playlist des épisodes",YOUTUBE+"/playlist/PLV-aWKV2o11Vjr9JUIUScHj-qweNqrkP3/",True,s["notes"])
    elif action=="films":
        for f in ARABIC["films"]:
            video(f["label"],f["video"],f["source"]+" — "+f["cast"])
        item("العربية للسينما • Tous les films de la chaîne officielle",YOUTUBE+"/channel/UCKckQm50S8caMgcUTgtxjqQ/",True,"Chercher la rubrique الأفلام الكاملة. Certaines publications sont des extraits.")
    elif action=="cinema":
        for c in ARABIC["channels"]:
            item(c["label"],YOUTUBE+"/channel/"+c["id"]+"/",True,c["detail"])
    elif action=="platforms":
        for i,p in enumerate(ARABIC["platforms"]):
            item(p["label"],url(action="platform",index=i),True,p["detail"]+" — application ou navigateur officiel, pas de lecture intégrée.")
    elif action=="dailymotion":
        if xbmc.getCondVisibility("System.HasAddon(plugin.video.dailymotion_com)"):
            item("Ouvrir Dailymotion • Contenus des ayants droit", "plugin://plugin.video.dailymotion_com/", True, "Naviguez vers les chaînes officielles et les publications autorisées.")
        else:
            xbmcgui.Dialog().ok("Dailymotion","Installez DailyMotion.com depuis Kodi : Extensions > Installer depuis un dépôt > Kodi Add-on Repository > Extensions vidéo. Revenez ensuite à ce menu.")
    elif action=="platform":
        try:
            idx=int(Q.get("index","-1"))
            if not 0 <= idx < len(ARABIC["platforms"]): raise IndexError("invalid index")
            p=ARABIC["platforms"][idx]
            message=p["detail"]+"\n"+p["url"]+"\nCe service utilise sa propre application ou son site. Pas de lecture intégrée dans Dizi FR & AR."
            if p.get("android_package") == "com.tvappagency.z5.tv" and xbmc.getCondVisibility("System.Platform.Android"):
                if xbmcgui.Dialog().yesno(p["label"],message+"\nOuvrir Weyyak si l’application est installée ?"):
                    xbmc.executebuiltin("StartAndroidActivity(com.tvappagency.z5.tv)")
            else:
                xbmcgui.Dialog().ok(p["label"],message)
        except (IndexError, ValueError):
            xbmcgui.Dialog().notification("Dizi FR & AR","Plateforme inconnue.",xbmcgui.NOTIFICATION_INFO,4000)
    elif action=="arabic":
        item("atv عربي • Chaîne de télévision",YOUTUBE+"/channel/UCVsKm3cA7NUB7eNY4N0i2Bg/",True,"Séries doublées et sous-titrées ; vérifier la vidéo.")
        item("المؤسس عثمان • Chaîne ATV en arabe",YOUTUBE+"/channel/UCbBKamm-NPxA7p3XrYwr8aQ/",True,"Versions doublées et sous-titrées.")
        item("وياك • Chaîne Weyyak officielle",YOUTUBE+"/channel/UCiUVsRQpKfulyQI3J815P_w/",True,"Séries et programmes publiés par Weyyak ; extraits et épisodes disponibles.")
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
