#!/usr/bin/env sh
# Generate a private environment file without overwriting existing credentials.
set -eu
[ "$#" -eq 1 ] || { echo "Usage: $0 TEMPLATE_DIRECTORY" >&2; exit 2; }
cd "$1"
[ -f .env.example ] || { echo "No .env.example is needed for this template"; exit 0; }
[ ! -e .env ] || { echo "Existing .env left unchanged"; exit 0; }
umask 077
tmp=$(mktemp .env.tmp.XXXXXX)
trap 'rm -f "$tmp"' EXIT HUP INT TERM
while IFS= read -r line || [ -n "$line" ]; do
  case "$line" in
    *_PASSWORD=) value=$(openssl rand -hex 24); printf '%s%s\n' "$line" "$value" ;;
    KAFKA_CLUSTER_ID=) value=$(openssl rand -base64 16); printf 'KAFKA_CLUSTER_ID=%s\n' "$(printf '%s' "$value" | tr '/+' '_-' | tr -d '=\n')" ;;
    *) printf '%s\n' "$line" ;;
  esac
done < .env.example > "$tmp"
# Hard-link publication is atomic and never replaces a pre-existing file.
ln "$tmp" .env
printf 'Created private .env; do not commit it.\n'
