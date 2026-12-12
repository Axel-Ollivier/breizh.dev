# Transition du déploiement du portail

## Contrat CI

Une PR construisant le portail le vérifie sans publier ; un push sur `main`
du dépôt officiel construit toujours la candidate du SHA exact, même si les
sources du portail n’ont pas changé. Cela évite de bloquer Deploy après
un commit de documentation ou de mini-app. Le package est `ghcr.io/axel-ollivier/breizhdev-portal`, distinct de
`breizhdev:latest`. Le tag indicatif est `sha-<SHA Git complet>`. Utiliser
uniquement le **digest** `sha256:…` de `portal-image.txt` ou du résumé Actions
pour une promotion ; le digest est immuable, pas le tag du registre. La CI du
portail n'a ni secret VPS ni étape SSH.

La CI historique sélectionne uniquement les mini-apps : ses changements de
code et de configuration Compose gardent leur déclenchement habituel. Les
modifications des workflows/sélecteurs seuls ne déclenchent plus la publication
des mini-apps et leur relance. En cas d’historique Git incomplet, la sélection est
conservatrice mais n’inclut toujours pas le service Compose `app`.

### Candidates de staging

Le workflow `Publish portal staging candidate` construit le portail à chaque
push sur `develop`, `staging/**` ou `feature/**` dans le dépôt d'origine,
sans lancer la CI de déploiement des mini-apps. La branche doit déjà contenir
`portal-staging.yml` et le workflow réutilisable `portal-image.yml`.
`ci/portal-image`, les autres branches, les tags et les PRs ne peuvent pas
publier par ce chemin. Une PR vers `main` garde les vérifications existantes,
sans publication par cet événement.

Une publication crée la même référence de candidate
`ghcr.io/axel-ollivier/breizhdev-portal:sha-<SHA Git complet>`. Le commit exact
apparaît aussi dans le label OCI `org.opencontainers.image.revision`. Même si
seuls des fichiers non liés au portail ont changé, il y a une candidate pour ce
SHA. Attendre la fin du workflow avant de demander au dépôt privé d’infra de
résoudre la référence de staging. Une branche dont la tête vient de changer
peut être en attente d’image. Le tag reste un index de recherche ; le dépôt
d’infra doit enregistrer et utiliser le digest résolu, jamais un tag flottant.

Le caller ne passe aucun secret et le job de publication n’utilise que son
`GITHUB_TOKEN` (`contents: read`, `packages: write`). Cela n’est pas une
protection contre une personne autorisée à réécrire les workflows du dépôt :
restreindre leurs droits d’écriture et garder tous les secrets de **promotion
du portail** dans l’environnement protégé du dépôt privé d’infra. La publication
d’une candidate ne promeut rien, ni en staging ni en production.

## Coordination avec le dépôt d’infra

- Le service à promouvoir est toujours `app`, dans le projet Compose **existant**
  et sous `/apps/breizhdev`. Ne pas créer de deuxième routeur Traefik pour le
  même domaine. L’override d’image du portail doit rester dans un fichier
  séparé, jamais remplacé par la CI publique des mini-apps.
- Les deux chemins de déploiement doivent prendre le même verrou VPS
  `/apps/breizhdev/.deploy.lock` avec `flock`, avant de remplacer ou d’utiliser
  le fichier Compose partagé. Le workflow mini-apps téléverse d’abord sa base
  sous un nom temporaire unique, puis valide la configuration, récupère les
  images ciblées, remplace la base et applique uniquement les services nommés
  en tenant le verrou. Son script rejette `app` et une liste vide. Le VPS doit
  fournir `flock` et le compte de déploiement doit pouvoir créer le verrou.
- Vérifier lors de la bascule que les anciens jobs du portail sont terminés et
  qu’aucun autre job n’exécute `docker compose up` sans nom de service sur
  cette stack. Un `up app` ou `up` manuel doit utiliser l’override actif,
  faute de quoi la base seule pointerait toujours vers `breizhdev:latest`.
- Le `GITHUB_TOKEN` de ce dépôt publie la candidate, sans PAT commun. Si le
  package est privé, préparer et vérifier le droit de lecture côté infra/VPS
  avant de l’utiliser ; ne pas mettre ce secret dans le dépôt public.

## Première activation (pas exécutée par cette préparation)

1. Revoir la PR et confirmer que sa diff ne touche ni source applicative mini-app
   ni `docker-compose.prod.yml` ; le sélecteur ne doit proposer que la candidate
   du portail. Vérifier la build et son digest dans Actions.
2. Confirmer côté infra l’identité exacte du projet Compose existant, les
   permissions du verrou et du registre, la référence d’image active et la voie
   de retour arrière. Vérifier que les routines historiques n’ont plus la
   capacité de restaurer le portail à partir du tag flottant.
3. Quand la mise en production est autorisée : promouvoir via l’action **manuelle**
   du dépôt privé d’infra, en utilisant le digest et l’override. Tant que son
   garde-fou de bootstrap n’est pas posé, aucune bascule ne doit être possible.
   Conserver l’image/référence précédente pour le rollback et vérifier les
   routes du portail, l’acheminement Bingo et le service Ergo sans les modifier.

Aucun push, changement de secret, copie VPS ni déploiement n’est nécessaire pour
relire ou tester cette préparation. Les workflows de contrôle de Bingo et
Krampouezh et la définition Compose de production restent inchangés.
