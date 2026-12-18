# Audit complet - Landing page Vulpov

Date : 18 décembre 2026
Périmètre : `index.html`, `style.css`, `script.js`, `mentions-legales.html`, `robots.txt`, `sitemap.xml`, images.
Méthode : lecture du code + rendu testé en desktop (1024 px) et mobile (375 px) sur un serveur local.

Légende des priorités : **P0** = à corriger avant toute campagne / risque réel · **P1** = fort impact · **P2** = amélioration · **P3** = finition.

---

## Synthèse

La page est visuellement soignée (dark mode, dégradés violet/rose, mockups produit) et le SEO on-page de base est en place. Les problèmes majeurs ne sont pas esthétiques :

1. **Le formulaire peut perdre des leads sans que personne ne le sache** (il affiche « Demande envoyée » même en cas d'échec).
2. **Le `robots.txt` bloque le CSS et le JS** pour Google.
3. **Le positionnement se contredit** (« commande » vs « on ne gère pas les commandes »).
4. **Aucune preuve sociale** et des **chiffres ROI non sourcés**.
5. **Mentions légales incomplètes** et trois versions des textes légaux qui ne disent pas la même chose.
6. **Risque Spotify** (conditions d'utilisation) à faire valider : c'est le cœur de l'offre.

---

## 1. Fonctionnel et fiabilité

| Prio | Constat | Où | Recommandation |
|---|---|---|---|
| **P0** | En cas d'erreur réseau, le `.catch` affiche quand même le message de succès. Le `.then` ne vérifie pas non plus `response.ok` : une réponse 4xx/5xx est aussi traitée comme un succès. Le prospect pense avoir envoyé sa demande, vous ne recevez rien. | `script.js:166-181` | Vérifier `response.ok` et `data.success`, afficher `#form-error` en cas d'échec, avec le mail `contact@vulpov.fr` en alternative. |
| **P0** | FormSubmit.co (service tiers gratuit) : l'adresse de réception est en clair dans le JS (spam), il faut une activation initiale, et ce sous-traitant n'est cité nulle part dans la section RGPD. | `script.js:160` | Passer par un endpoint maîtrisé (fonction Vercel, HubSpot Forms, Brevo, etc.) ou au minimum un identifiant FormSubmit masqué ; déclarer le sous-traitant. |
| P1 | Aucun outil de mesure (analytics, événement de conversion). Impossible de savoir combien de visiteurs ouvrent la modale ou envoient le formulaire. | `index.html` | Ajouter un outil sans cookie (Plausible, Umami ou Vercel Analytics) et un événement « lead envoyé ». |
| P1 | Si le JS ne charge pas, **toute la page reste invisible** : les éléments `.reveal` sont en `opacity: 0` par défaut. Vu en test : page noire tant que le script ne tourne pas. | `style.css:596` | Ne masquer qu'une fois le JS chargé (classe `js` sur `<html>`), ou ne pas animer le H1/hero. |
| P2 | Le bouton burger s'affiche aussi sur desktop (petit point blanc en haut à droite) : il n'a pas de `display: none` hors media query. | `style.css:630` | Ajouter `.mobile-menu-toggle { display: none; }` en base. |
| P2 | Le menu mobile est construit en styles inline dans le JS, l'icône ne se change pas en croix et le fond laisse transparaître le contenu. | `script.js:37-51` | Basculer une classe `.open` gérée en CSS. |
| P3 | Les réponses FAQ sont limitées à `max-height: 400px` : sur petit écran, une longue réponse peut être coupée. | `style.css:351` | Utiliser `<details>/<summary>` ou calculer la hauteur réelle. |
| P3 | Il manque l'espace dans « **15 jours d'essai 100% gratuit**sans engagement » (le `li` en flex mange l'espace). | `index.html:343` | Envelopper le texte dans un `<span>`. |

## 2. SEO technique

| Prio | Constat | Où | Recommandation |
|---|---|---|---|
| **P0** | `Disallow: /*?*` bloque `style.css?v=21` et `script.js?v=9`. Googlebot ne peut pas charger le CSS/JS, donc il voit une page non stylée (et les éléments `.reveal` invisibles). | `robots.txt:10` | Supprimer cette règle, ou ajouter `Allow: /*.css$` et `Allow: /*.js$`. |
| P1 | Domaine incohérent : canonical et sitemap en `https://www.vulpov.fr/`, mais `og:url`, `twitter:url` et le schema en `https://vulpov.fr`. | `index.html:10,14,60` | Choisir une version (www ou non), rediriger l'autre en 301 et aligner toutes les balises. |
| P1 | `og:image` = `logo.png` (carré 1024×1024, 585 Ko) déclaré en 1200×630. L'aperçu LinkedIn/WhatsApp sera mal recadré. | `index.html:17-19` | Créer une vraie image de partage 1200×630 (accroche + mockup), moins de 300 Ko. |
| P2 | Le contenu du schema FAQ diffère du texte visible (ex. essai gratuit, « drastiquement »). Google demande que les deux correspondent. À savoir aussi : depuis 2023, Google n'affiche plus les FAQ enrichies pour ce type de site. Le schema reste utile pour les IA, mais le gain est faible. | `index.html:74-145` | Générer le texte du JSON-LD à partir du texte visible. |
| P2 | Pas de schema `Organization` (logo, email, `sameAs` vers LinkedIn/Instagram). | `<head>` | L'ajouter dès que les réseaux existent. |
| P3 | `meta keywords` est ignorée par Google ; les balises Twitter utilisent `property` au lieu de `name`. | `index.html:9,24-28` | Supprimer les keywords ; passer en `name="twitter:*"`. |
| P3 | Le sitemap a un `lastmod` au 2 novembre alors que la page légale a changé en décembre. | `sitemap.xml` | Mettre à jour à chaque déploiement. |

## 3. Contenu, message et conversion

| Prio | Constat | Où | Recommandation |
|---|---|---|---|
| **P0** | **Positionnement contradictoire sur la commande.** La FAQ dit « Vulpov ne gère pas les commandes », mais la section features parle de « frictions lors de la commande » et d'« accélérer la prise de commande ». L'alt du logo dit « commandes QR », la modale légale « animation et de commande en salle », et le mockup téléphone affiche un bouton « 🛎️ Serveur ». | `index.html:163, 268, 280, 543, 224` | Trancher et aligner tous les textes sur « ambiance & divertissement ». |
| **P0** | Chiffres ROI (+15 % ticket moyen, −20 % d'attente, +45 min) **sans source ni méthode**. Juridiquement, c'est de la publicité potentiellement trompeuse ; commercialement, des gérants de bar n'y croiront pas. Le +15 % est attribué à des « relances sans friction », alors que Vulpov ne prend pas de commandes. | `index.html:306-330` | Remplacer par des données réelles d'un bar pilote (« Au Bunker, 120 titres proposés par soir ») ou retirer la section. |
| P1 | **Aucune preuve sociale** : ni témoignage, ni logo ou nom de bar client, ni photo réelle en situation, ni nombre d'établissements. C'est le principal frein pour un achat B2B. | toute la page | Ajouter 2-3 témoignages (nom, bar, ville, photo) juste après le hero et avant les tarifs. |
| P1 | Pas de section « Comment ça marche » : la mécanique (connecter Spotify → imprimer les QR → les clients votent) n'est expliquée que dans un paragraphe dense. | après le hero | 3 étapes illustrées. |
| P1 | Le hero empile deux paragraphes avant le CTA, dont un paragraphe « GEO » en italique gris qui répète le suivant. | `index.html:185-188` | Garder une seule phrase de proposition de valeur. Le texte « définition » peut descendre en section « Qu'est-ce que Vulpov ? ». |
| P1 | Le mockup téléphone montre **le menu**, pas le **jukebox**, alors que le jukebox Spotify anti-spam est le différenciateur principal. | `index.html:214-257` | Montrer l'écran jukebox (file d'attente, votes). |
| P2 | CTA dispersés : « Réserver une démo », « Demander ma démo gratuite (15 min) », « Démarrer mes 15 jours d'essai gratuit », « Démarrer mes 15 jours offerts ». Tous ouvrent le même formulaire de démo, alors que l'essai n'est pas en self-service. | multiple | Un seul libellé et une seule promesse, ex. « Essayer 15 jours gratuitement ». La modale peut rester « on vous rappelle sous 24 h ». |
| P2 | Le H1 liste trois fonctionnalités ; le bénéfice « L'ambiance qui rapporte » arrive en second. | `index.html:183` | Tester un H1 orienté résultat (ex. « Vos clients choisissent la musique. Vous gardez le contrôle. »). |
| P2 | La carte tarif ne précise pas « par établissement », ni ce qui se passe à la fin de l'essai. | `index.html:332-353` | Ajouter ces deux points. |
| P3 | La promesse « Support Horeca 7j/7 » est-elle tenable ? Elle est engageante. | footer, tarif | À confirmer. |

## 4. Juridique et risques métier

> Ce qui suit n'est pas un avis juridique ; à faire valider par un professionnel.

| Prio | Constat | Recommandation |
|---|---|---|
| **P0** | **Spotify** : les conditions d'utilisation grand public de Spotify (y compris Premium) limitent l'usage à un usage personnel et non commercial. Diffuser un compte Premium dans un bar et en faire l'argument central du produit est un risque majeur (coupure d'accès API, mise en demeure). L'usage du nom « Spotify » dans le title et le H3 relève aussi de leurs règles de marque. | Vérifier les Spotify Developer Terms et les conditions d'utilisation ; envisager une alternative licenciée pour les lieux publics ou une formulation plus prudente. |
| **P0** | **Retirer le mot « Spotify » de tous les textes marketing** (« Jukebox interactif Spotify », « Jukebox Connecté Spotify », etc.) : title/meta, Open Graph, schema JSON-LD, hero, bande de réassurance, features, FAQ, footer. **Fait le 18/12/2026 dans `index.html`** : remplacé par « jukebox connecté » / « compte de streaming musical » ; la question FAQ « Vulpov est-il compatible avec Spotify ? » devient « Le gérant garde-t-il le contrôle de la musique ? » (texte visible et schema). | **Restent volontairement** : les mentions juridiques qui décrivent le fonctionnement technique et l'avertissement de marque (footer légal, onglets CGU et Cookies de la modale, `mentions-legales.html`). Les retirer seulement si le produit n'utilise plus Spotify, après avis juridique. |
| **P0** | Mentions légales : raison sociale, siège, RCS/SIRET et directeur de publication sont marqués « À COMPLÉTER » (modif. non commitée) ; la modale de `index.html` affiche « Direction Vulpov ». C'est obligatoire (LCEN), et rassurant pour un acheteur B2B. | Compléter avant mise en ligne. |
| P1 | **Trois versions des textes légaux** (footer, modale, `mentions-legales.html`) qui divergent. Ex. : résiliation « sur simple notification par email » dans la modale contre « fin du mois déjà payé » dans la page. | Une seule source : liens vers la page (ou vers `app.vulpov.fr/legal/...`) et suppression de la modale. |
| P2 | Section RGPD : il manque l'hébergeur (transfert hors UE, Vercel États-Unis), FormSubmit et Google Fonts (l'IP du visiteur part chez Google, cf. jurisprudence allemande 2022). | Lister les sous-traitants ; auto-héberger les polices. |

## 5. Performance

| Prio | Constat | Recommandation |
|---|---|---|
| P1 | Images lourdes et mal dimensionnées : `logo.png` 585 Ko, `favicon.png` et `apple-touch-icon.png` en 1024×1024 (353 Ko chacun) servis pour des icônes de 16/32/180 px. | Générer favicon 32 px, apple-touch-icon 180 px, WebP/AVIF pour les mockups. |
| P1 | `mockup-dashboard.png` sans `width`/`height` (décalage de mise en page) ni format moderne. | Ajouter les dimensions et passer en `<picture>` WebP. |
| P2 | Google Fonts bloque le rendu, et le `preconnect` est placé après la feuille CSS. | Auto-héberger Inter et Outfit (woff2, `font-display: swap`), précharger la police du H1. |
| P2 | Deux halos `position: fixed` de 600 px avec `blur(100px)` animés en continu, plus `backdrop-filter` sur plusieurs blocs. Coûteux en GPU et en batterie sur mobile d'entrée de gamme. | Désactiver l'animation sur mobile et avec `prefers-reduced-motion`. |
| P3 | 53 attributs `style=""` inline (ROI, mockup, badges). | Déplacer en classes CSS : maintenance plus simple, HTML plus léger. |
| P3 | Écouteurs `scroll` et `mousemove` non passifs. | `{ passive: true }`. |

## 6. Accessibilité

| Prio | Constat | Recommandation |
|---|---|---|
| P1 | Modales non accessibles : la croix est un `<span>` (pas focusable), pas de `role="dialog"` ni `aria-modal`, **Échap ne ferme pas** (testé), pas de piège de focus ni de retour du focus. | Utiliser `<dialog>` natif ou ajouter ces attributs et comportements. |
| P1 | La variable `--text-muted` est utilisée mais **jamais définie** : le badge « Bientôt », les sous-textes du mockup et la modale légale tombent sur des couleurs par défaut. | Définir `--text-muted` dans `:root`. |
| P2 | Burger sans `aria-expanded`/`aria-controls` ; FAQ sans `aria-expanded`. | Ajouter et mettre à jour en JS. |
| P2 | Aucun support de `prefers-reduced-motion` (reveal, halos, hover). | Ajouter la media query. |
| P2 | Contraste faible : paragraphe GEO en `rgba(161,161,170,0.7)` à 0,9 rem sur fond quasi noir ; H1 en dégradé blanc vers gris. | Viser 4,5:1 minimum. |
| P3 | Le mockup HTML (emojis, prix) est lu par les lecteurs d'écran. `aria-label` sur un `<p>` n'a aucun effet. | `aria-hidden="true"` sur le mockup, `alt` descriptif sur l'image. |

## 7. Hygiène du projet

- 27 scripts Python ponctuels (`fix_*.py`, `resize_pricing_v3.py`…) et deux rapports `.md` à la racine. Si le déploiement se fait avec `vercel` depuis le dossier (et non depuis Git), **ils sont publiés en ligne**. Les supprimer ou les déplacer dans un dossier `scripts/` ignoré (`.vercelignore`).
- Versionnage manuel `?v=21` / `?v=9` : fonctionne, mais crée le problème `robots.txt` ci-dessus.
- `mentions-legales.html` contient des modifications non commitées.

---

## Plan d'action proposé

**Sprint 1 - Bloquants (½ journée)**
1. Corriger la gestion d'erreur du formulaire et vérifier la réception réelle d'un lead.
2. Corriger `robots.txt` (CSS/JS).
3. Aligner le domaine (www ou non) partout.
4. Retirer ou sourcer les chiffres ROI.
5. Aligner le message « pas de commande » (features, alt, modale, mockup).
6. Compléter les mentions légales ; supprimer la modale légale au profit de la page.
7. Ajouter un outil d'analytics et un événement de conversion.

**Statut sprint 1 (18/12/2026, non commité)**
- [x] 1. Formulaire : succès affiché seulement si FormSubmit confirme (`success: "true"`), sinon message d'erreur avec l'email de contact. Testé en local avec des réponses simulées : erreur réseau, refus, HTTP 500 et succès. *Reste à faire : un envoi réel une fois en ligne.*
- [x] 2. `robots.txt` : règle `/*?*` supprimée, CSS et JS de nouveau accessibles.
- [x] 3. Domaine : tout est aligné sur `https://www.vulpov.fr`. *Reste à faire : `vulpov.fr` redirige en 307 (temporaire) ; passer en 308/301 dans Vercel > Domains.*
- [~] 4. Chiffres ROI : **conservés à la demande** (+15 %, −20 %, +45 min), complétés par 3 faits produit (0 matériel, 2h, 0 appli). Soit 6 cartes sous « L'impact Vulpov en chiffres ». *Le risque reste ouvert tant que les chiffres ne sont pas sourcés ; idéalement, ajouter la source (bar pilote, période) dès qu'elle existe.*
- [x] 5. Message « pas de commande » aligné (intro features, carte Menu, alt du logo ; la modale légale est supprimée). Le bouton « Serveur » du mockup est conservé : un appel serveur n'est pas une prise de commande.
- [~] 6. Modale légale supprimée : les liens du footer mènent à `mentions-legales.html`. *Reste à faire : compléter raison sociale, siège, RCS/SIRET et directeur de publication.*
- [x] 7. Vercel Web Analytics (sans cookie) ajouté, avec les événements `demo_modal_open`, `lead_submitted` et `lead_error`. *Reste à faire : activer Analytics dans le tableau de bord Vercel. Les événements personnalisés demandent l'offre Pro ; les pages vues sont gratuites.*

**Sprint 2 - Conversion (1-2 jours)**
8. Section témoignages / preuve sociale.
9. Section « Comment ça marche » en 3 étapes.
10. Hero allégé, CTA unique, mockup jukebox.
11. Image Open Graph dédiée.

**Statut sprint 2 (18/12/2026, non commité)**
- [ ] 8. Témoignages : **reporté**, pas encore de retours clients réels. Ne jamais publier d'avis inventés.
- [x] 9. Section « Comment ça marche » en 3 étapes après le hero, avec liens dans le menu et le footer. Elle reprend aussi la définition « GEO » du produit.
- [x] 10. Hero allégé : un seul paragraphe et une ligne de réassurance. Bouton unique « Essayer 15 jours gratuitement » partout, doublon du footer retiré. Mockup téléphone : **inchangé** (reproduction de l'écran Carte réel). Un écran jukebox inventé a été essayé puis retiré : les visuels doivent venir de app.vulpov.fr. *Reste à faire : fournir une vraie capture de l'écran Jukebox au format téléphone, pour remplacer l'écran Carte.*
- [x] 11. Image de partage `og-image.jpg` (1200×630, 97 Ko) branchée dans Open Graph et Twitter.

**Sprint 3 - Qualité (1 jour)**
12. Optimisation des images et favicons, polices auto-hébergées.
13. Modales accessibles, `--text-muted`, `prefers-reduced-motion`, ARIA.
14. Nettoyage des styles inline et des scripts Python.

**Statut sprint 3 (18/12/2026, non commité)**
- [x] 12. Polices Inter et Outfit hébergées sur le site (`fonts/`, 78 Ko, préchargées) : plus aucun appel à Google, sur les deux pages. Favicon ramené à 32 px et apple-touch-icon à 180 px, en vrais PNG (c'étaient des JPEG renommés) : 706 Ko → 36 Ko. Capture du tableau de bord laissée en PNG, faute de convertisseur WebP.
- [x] 13. Formulaire en `role="dialog"`, croix en vrai bouton, fermeture par Échap, focus piégé dans la fenêtre puis rendu au bouton d'origine. Menu mobile géré par une classe, avec `aria-expanded`, croix animée et fermeture par Échap ou au clic sur un lien. FAQ avec `aria-expanded` et hauteur réelle (plus de réponse coupée). `--text-muted` défini, burger masqué sur desktop, contour visible au clavier, `prefers-reduced-motion`, page visible sans JS, halos figés sur mobile, écouteur de scroll passif.
- [x] 14. Styles inline des sections déplacés en CSS (61 → 28 ; restent le téléphone et les messages du formulaire). Meta keywords supprimée, balises Twitter en `name`, `lastmod` du sitemap à jour, espace manquant corrigé dans la liste des tarifs.
- [ ] Scripts Python à la racine : en attente de décision (supprimer, ranger ou garder).

**Phase 4 - en cours (18/12/2026, non commité)**
- [x] RGPD (`mentions-legales.html#rgpd`) : base légale, prestataires destinataires (Vercel pour l'hébergement et l'audience, FormSubmit pour le formulaire), encadrement des transferts hors UE, mesure d'audience sans cookie, polices hébergées en local, droit de réclamation auprès de la CNIL. *À faire valider : le mécanisme de transfert réellement utilisé par chaque prestataire (DPF ou clauses types).*
- [x] FAQ lue par Google : les 8 questions et réponses du schema différaient toutes du texte visible. Le JSON-LD est maintenant régénéré mot pour mot à partir de la FAQ visible.
- [x] Mesure de performance du site en ligne (mobile 375 px, navigateur intégré, sans bridage réseau) : 9 requêtes, 238 Ko au total, **aucun service tiers** (hors Vercel), réponse serveur en 130 ms, page chargée en 310 ms, **décalage de mise en page (CLS) = 0**. Le plus lourd est `mockup-dashboard.png` (135 Ko, soit 57 % du poids). PageSpeed Insights était indisponible (quota du jour atteint) : scores Lighthouse à relancer.

**En parallèle** : validation juridique de l'usage de Spotify.
