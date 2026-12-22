#!/usr/bin/env bash
# Create a private CA and a server certificate for the lab.
# Usage: scripts/make_ca.sh ha-lab.example [output-directory]
# The output directory is in .gitignore. Never commit private keys.
set -euo pipefail
umask 077

name=${1:?usage: make_ca.sh <dns-name> [output-directory]}
out=${2:-pki}
mkdir -p "$out"
if [[ -e $out/ca.key ]]; then
  echo "$out/ca.key already exists; refusing to overwrite the CA" >&2
  exit 1
fi

openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -days 1825 \
  -subj "/CN=HA Lab Private CA" \
  -addext "basicConstraints=critical,CA:TRUE,pathlen:0" \
  -addext "keyUsage=critical,keyCertSign,cRLSign" \
  -keyout "$out/ca.key" -out "$out/ca.crt" 2>/dev/null

openssl req -new -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes \
  -subj "/CN=$name" -keyout "$out/site.key" -out "$out/site.csr" 2>/dev/null

openssl x509 -req -in "$out/site.csr" -CA "$out/ca.crt" -CAkey "$out/ca.key" \
  -CAcreateserial -days 397 -out "$out/site.crt" 2>/dev/null -extfile <(
    printf 'subjectAltName=DNS:%s\nbasicConstraints=critical,CA:FALSE\n' "$name"
    printf 'keyUsage=critical,digitalSignature\nextendedKeyUsage=serverAuth\n'
    printf 'subjectKeyIdentifier=hash\nauthorityKeyIdentifier=keyid\n'
  )

cat "$out/site.crt" "$out/site.key" > "$out/site.pem"
openssl verify -CAfile "$out/ca.crt" "$out/site.crt"
