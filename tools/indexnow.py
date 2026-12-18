#!/usr/bin/env python3
"""Signale les URL de vulpov.fr aux moteurs compatibles IndexNow (Bing, Yandex, Seznam, Naver...).

Méthode officielle : https://www.indexnow.org/documentation
- la clé est publiée à la racine du site (KEY.txt, qui ne contient que la clé) ;
- un POST JSON vers https://api.indexnow.org/indexnow avec host, key, keyLocation et urlList.

IndexNow signale qu'une URL a changé. Il ne garantit pas son indexation.
Aucune dépendance : bibliothèque standard Python uniquement. Ce fichier n'est pas déployé (.vercelignore).

Usage :
  python3 tools/indexnow.py              # vérifie la clé en ligne puis soumet les URL du sitemap
  python3 tools/indexnow.py --dry-run    # vérifie tout, affiche la requête, n'envoie rien
  python3 tools/indexnow.py URL [URL...] # soumet seulement ces URL (même hôte)
"""
import json
import re
import sys
import urllib.error
import urllib.request

HOST = "www.vulpov.fr"
KEY = "979cce28dc3b4f7c973a67a67167f1e5"
KEY_LOCATION = f"https://{HOST}/{KEY}.txt"
SITEMAP = f"https://{HOST}/sitemap.xml"
ENDPOINT = "https://api.indexnow.org/indexnow"
UA = "vulpov-indexnow/1.0"

# Codes documentés par IndexNow
MEANINGS = {
    200: "OK : URL reçues",
    202: "Accepté : URL reçues, validation de la clé en attente",
    400: "Requête invalide (format)",
    403: "Clé non valide (fichier de clé introuvable ou contenu différent)",
    422: "URL n'appartenant pas à l'hôte, ou clé non conforme au protocole",
    429: "Trop de requêtes (spam potentiel)",
}


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.status, r.read().decode("utf-8", "replace")


def main(argv):
    dry = "--dry-run" in argv
    urls = [a for a in argv if not a.startswith("--")]

    # 1. La clé doit être en ligne, exactement, à l'adresse annoncée
    try:
        status, body = get(KEY_LOCATION)
    except urllib.error.HTTPError as e:
        status, body = e.code, ""
    if status != 200 or body.strip() != KEY:
        print(f"ÉCHEC  fichier de clé {KEY_LOCATION} : HTTP {status}, contenu {'correct' if body.strip() == KEY else 'incorrect'}")
        print("       Déployez d'abord le fichier de clé en production. Rien n'a été envoyé.")
        return 1
    print(f"ok     fichier de clé en ligne : {KEY_LOCATION}")

    # 2. URL à soumettre : par défaut, celles du sitemap
    if not urls:
        urls = re.findall(r"<loc>\s*(.*?)\s*</loc>", get(SITEMAP)[1])
    bad = [u for u in urls if not u.startswith(f"https://{HOST}/")]
    if bad or not urls:
        print(f"ÉCHEC  URL hors de https://{HOST}/ ou liste vide : {bad}")
        return 1

    payload = {"host": HOST, "key": KEY, "keyLocation": KEY_LOCATION, "urlList": urls}
    print(f"       {len(urls)} URL :")
    for u in urls:
        print(f"         - {u}")
    if dry:
        print("       --dry-run : requête prête, rien n'a été envoyé.")
        print(json.dumps(payload, indent=2))
        return 0

    # 3. Envoi
    req = urllib.request.Request(
        ENDPOINT, data=json.dumps(payload).encode(), method="POST",
        headers={"Content-Type": "application/json; charset=utf-8", "User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            code, text = r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        code, text = e.code, e.read().decode("utf-8", "replace")
    ok = code in (200, 202)
    print(f"{'ok    ' if ok else 'ÉCHEC '} IndexNow HTTP {code} : {MEANINGS.get(code, 'code inattendu')}")
    if text.strip():
        print(f"       réponse : {text.strip()[:500]}")
    print("       Rappel : IndexNow signale les mises à jour aux moteurs ; il ne garantit pas l'indexation.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
