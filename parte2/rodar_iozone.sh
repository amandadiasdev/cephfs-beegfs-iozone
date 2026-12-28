#!/usr/bin/env bash
# Roda o IOZone em dois discos virtuais (EXT4 e NTFS) criados no mesmo SSD e salva a saída em parte2/resultados.
# Uso: sudo bash parte2/rodar_iozone.sh        (testes)
#      sudo bash parte2/rodar_iozone.sh limpar (apaga os discos virtuais)
set -euo pipefail

DIR="$(cd "$(dirname "$0")" && pwd)"
DISCOS="$DIR/discos"
RES="$DIR/resultados"
TAM_DISCO=10G      # tamanho de cada disco virtual
TAM_ARQ=8g         # arquivo de teste maior que a RAM (6 GB), para o cache não esconder o disco
REPETICOES=3

if [ "${1:-}" = "limpar" ]; then
  rm -rf "$DISCOS"
  echo "Discos virtuais apagados."
  exit 0
fi

[ "$(id -u)" -eq 0 ] || { echo "Rode com sudo."; exit 1; }
mkdir -p "$DISCOS" "$RES"

desmontar() { umount "$DISCOS"/mnt-* 2>/dev/null || true; }
trap desmontar EXIT

limpar_cache() { sync; echo 3 > /proc/sys/vm/drop_caches; }

for fs in ext4 ntfs; do
  img="$DISCOS/$fs.img"
  mnt="$DISCOS/mnt-$fs"
  if [ ! -f "$img" ]; then
    fallocate -l "$TAM_DISCO" "$img"
    if [ "$fs" = ext4 ]; then mkfs.ext4 -q -F "$img"; else mkfs.ntfs -q -F -f "$img"; fi
  fi
  mkdir -p "$mnt"
  if [ "$fs" = ext4 ]; then mount -o loop "$img" "$mnt"; else ntfs-3g "$img" "$mnt"; fi

  for r in $(seq 1 "$REPETICOES"); do
    echo "[$fs] repetição $r de $REPETICOES: escrita e leitura sequencial (blocos de 1 MB)"
    limpar_cache
    iozone -e -+n -i 0 -i 1 -r 1m -s "$TAM_ARQ" -f "$mnt/teste" -R > "$RES/$fs-sequencial-$r.txt"
    echo "[$fs] repetição $r de $REPETICOES: escrita e leitura aleatória (blocos de 4 KB)"
    limpar_cache
    iozone -e -+n -i 0 -i 2 -r 4k -s "$TAM_ARQ" -f "$mnt/teste" -R > "$RES/$fs-aleatorio-$r.txt"
    rm -f "$mnt/teste"
  done
  umount "$mnt"
done

chown -R "${SUDO_USER:-root}": "$RES"
echo "Pronto. Resultados em $RES"
