#!/bin/bash
# Bakes room.blend on NYU Abu Dhabi's Jubail cluster and brings the result back.
#   hpc/bake.sh <local output folder> [<albedo px> <light px> <samples>]
# HPC_HOST: the cluster in ~/.ssh/config (default Jubail). HPC_SSH: extra ssh options, such as a shared connection.
set -euo pipefail; cd "$(dirname "$0")/.."
out=${1:?where should the bake go?}; size="${2:-4096} ${3:-2048} ${4:-48}"; host=${HPC_HOST:-Jubail}; ssh="ssh ${HPC_SSH:-}"
dir=$($ssh "$host" 'mkdir -p /scratch/$USER/room-bake; mktemp -d /scratch/$USER/room-bake/XXXXXX' | tail -1)      # every bake gets a folder of its own
rsync -az -e "$ssh" room.blend bake.py bake_sun.py hpc/bake.sbatch "$host:$dir/"; rsync -az -e "$ssh" art/atlas.png "$host:$dir/art.png"
$ssh "$host" "bash -lc 'cd $dir && SIZE=\"$size\" DEVICE=${DEVICE:-OPTIX} sbatch --parsable --export=ALL bake.sbatch > job.id
  while ! grep -q \"== finished\" job.log 2>/dev/null && squeue -h -j \$(cat job.id) 2>/dev/null | grep -q .; do sleep 3; done'"
mkdir -p "$out"; rsync -az --exclude prep.blend --exclude '_*' -e "$ssh" "$host:$dir/job.log" "$host:$dir/out/" "$out/"
grep '==\|rror' "$out/job.log"; test -s "$out/room.json" && test -s "$out/light_dawn.png"
