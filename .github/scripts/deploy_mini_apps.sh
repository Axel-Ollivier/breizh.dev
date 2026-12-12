#!/usr/bin/env bash
# Runs remotely while the caller owns the shared flock. GHCR credential on stdin.
set -euo pipefail

app_dir=$1
staged=$2
registry_user=$3
shift 3

[[ "$app_dir" == /apps/breizhdev ]]
[[ "$staged" =~ ^\.docker-compose\.prod\.[0-9]+\.[0-9]+\.yml$ ]]
[[ $# -gt 0 ]]
for service in "$@"; do
  case "$service" in
    prout|krampouezh|awen|riboul|idle-consulting|bingo-frontend|bingo-backend) ;;
    *) printf 'Service non autorisé dans le déploiement historique : %s\n' "$service" >&2; exit 2 ;;
  esac
done

cd -- "$app_dir"
[[ -f "$staged" && ! -L "$staged" ]]
docker compose -f "$staged" config -q
cleanup() {
  docker logout ghcr.io >/dev/null 2>&1 || true
  rm -f -- "$staged"
}
trap cleanup EXIT
docker login ghcr.io --username "$registry_user" --password-stdin
docker compose -f "$staged" pull "$@"
mv -f -- "$staged" docker-compose.prod.yml
docker compose -f docker-compose.prod.yml up -d --no-deps "$@"
