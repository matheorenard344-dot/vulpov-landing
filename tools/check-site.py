#!/usr/bin/env python3
"""Contrôle SEO et technique du site Vulpov (lecture seule).

Usage :
    python3 tools/check-site.py [URL_DE_BASE]

URL_DE_BASE vaut https://www.vulpov.fr par défaut. On peut viser une préversion
Vercel ou un serveur local. Le script ne modifie rien. Il sort avec le code 1 si
un contrôle échoue.

Contrôles :
  - chaque URL du sitemap répond 200, avec un title et une description uniques,
    un canonical qui pointe vers l'URL du sitemap, et des JSON-LD valides ;
  - tous les liens internes et toutes les ressources (CSS, JS, images, polices)
    répondent 200 sans redirection ;
  - les anciennes URL redirigent de façon permanente vers la bonne adresse ;
  - une URL inconnue répond 404 avec une page en noindex ;
  - les en-têtes de sécurité attendus sont présents.
"""
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser

BASE = (sys.argv[1] if len(sys.argv) > 1 else 'https://www.vulpov.fr').rstrip('/')
CANONICAL_HOST = 'https://www.vulpov.fr'
LEGACY_REDIRECTS = {
    '/index.html': '/',
    '/mentions-legales.html': '/mentions-legales',
    '/mentions-legales/': '/mentions-legales',
}
SECURITY_HEADERS = ['x-content-type-options', 'referrer-policy', 'x-frame-options', 'permissions-policy']
UA = 'Mozilla/5.0 (compatible; VulpovSiteCheck/1.0)'

failures, notes = [], []


def fail(msg):
    failures.append(msg)
    print('  ÉCHEC  ' + msg)


def ok(msg):
    print('  ok     ' + msg)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


opener = urllib.request.build_opener(NoRedirect)


def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    try:
        r = opener.open(req, timeout=20)
        return r.status, {k.lower(): v for k, v in r.headers.items()}, r.read()
    except urllib.error.HTTPError as e:
        return e.code, {k.lower(): v for k, v in e.headers.items()}, e.read()


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title, self.in_title = '', False
        self.meta, self.links, self.assets, self.canonical = {}, [], [], None
        self.jsonld, self._in_ld, self._buf = [], False, ''

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'title':
            self.in_title = True
        elif tag == 'meta' and a.get('name'):
            self.meta[a['name'].lower()] = a.get('content', '')
        elif tag == 'link':
            if a.get('rel') == 'canonical':
                self.canonical = a.get('href')
            elif a.get('href') and a.get('rel') in ('stylesheet', 'icon', 'apple-touch-icon', 'preload'):
                self.assets.append(a['href'])
        elif tag == 'a' and a.get('href'):
            self.links.append(a['href'])
        elif tag in ('img', 'script') and a.get('src'):
            self.assets.append(a['src'])
        elif tag == 'source' and a.get('srcset'):
            self.assets.append(a['srcset'].split()[0])
        if tag == 'script' and a.get('type') == 'application/ld+json':
            self._in_ld, self._buf = True, ''

    def handle_endtag(self, tag):
        if tag == 'title':
            self.in_title = False
        if tag == 'script' and self._in_ld:
            self.jsonld.append(self._buf)
            self._in_ld = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data
        if self._in_ld:
            self._buf += data


def internal(url, page_url):
    absu = urllib.parse.urljoin(page_url, url)
    p = urllib.parse.urlparse(absu)
    if p.scheme not in ('http', 'https'):
        return None
    if absu.startswith(BASE) or absu.startswith(CANONICAL_HOST):
        path = p.path or '/'
        return path + (('?' + p.query) if p.query else '')
    return None


def main():
    print(f'Contrôle de {BASE}\n')

    print('Sitemap')
    st, _, body = get(BASE + '/sitemap.xml')
    if st != 200:
        fail(f'sitemap.xml répond {st}')
        return
    locs = re.findall(r'<loc>(.*?)</loc>', body.decode())
    ok(f'{len(locs)} URL dans le sitemap')

    print('\nPages')
    titles, descs, to_check = {}, {}, set()
    for loc in locs:
        path = urllib.parse.urlparse(loc).path or '/'
        st, hd, body = get(BASE + path)
        if st != 200:
            fail(f'{path} répond {st}')
            continue
        p = PageParser()
        p.feed(body.decode('utf-8', 'replace'))
        t, d = p.title.strip(), p.meta.get('description', '')
        if not t or len(t) > 60:
            fail(f'{path} : title absent ou > 60 caractères ({len(t)})')
        if not d or len(d) > 160:
            fail(f'{path} : description absente ou > 160 caractères ({len(d)})')
        if p.canonical != loc:
            fail(f'{path} : canonical {p.canonical!r} ≠ URL du sitemap {loc!r}')
        if 'noindex' in p.meta.get('robots', ''):
            fail(f'{path} : page du sitemap en noindex')
        for j in p.jsonld:
            try:
                json.loads(j)
            except ValueError as e:
                fail(f'{path} : JSON-LD invalide ({e})')
        titles.setdefault(t, []).append(path)
        descs.setdefault(d, []).append(path)
        for u in p.links + p.assets:
            i = internal(u, BASE + path)
            if i:
                to_check.add(i.split('#')[0] or '/')
        ok(f'{path} : 200, title {len(t)} car., {len(p.jsonld)} JSON-LD valides')
        missing = [h for h in SECURITY_HEADERS if h not in hd]
        if missing:
            fail(f'{path} : en-têtes manquants {missing}')
    for v, paths in list(titles.items()) + list(descs.items()):
        if len(paths) > 1:
            fail(f'doublon de title/description : {paths}')

    print('\nLiens internes et ressources')
    for path in sorted(to_check):
        st, hd, _ = get(BASE + path)
        if st != 200:
            fail(f'{path} répond {st}' + (f' vers {hd.get("location")}' if 300 <= st < 400 else ''))
    ok(f'{len(to_check)} adresses internes testées')

    print('\nAnciennes URL')
    for old, new in LEGACY_REDIRECTS.items():
        st, hd, _ = get(BASE + old)
        loc = urllib.parse.urlparse(urllib.parse.urljoin(BASE + old, hd.get('location', ''))).path
        if st not in (301, 308) or loc != new:
            fail(f'{old} → {st} {loc!r} (attendu 301/308 vers {new})')
        else:
            ok(f'{old} → {st} {new}')

    print('\nPage 404')
    st, _, body = get(BASE + '/cette-page-n-existe-pas')
    if st != 404:
        fail(f'URL inconnue répond {st}')
    elif b'noindex' not in body:
        fail('la page 404 n\'est pas en noindex')
    else:
        ok('URL inconnue : 404 avec page personnalisée en noindex')

    print('\n' + ('TOUT EST BON' if not failures else f'{len(failures)} PROBLÈME(S)'))
    sys.exit(1 if failures else 0)


if __name__ == '__main__':
    main()
