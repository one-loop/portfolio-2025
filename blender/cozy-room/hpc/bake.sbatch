#!/bin/bash
# Bakes the room on one A100. Started by hpc/bake.sh, which sets SIZE="<albedo px> <light px> <samples>".
#SBATCH -J room-bake
#SBATCH -p nvidia
#SBATCH --gres=gpu:a100:1
#SBATCH -c 16
#SBATCH --mem=60G
#SBATCH -t 00:40:00
#SBATCH -o job.log
B=${BLENDER:-/share/apps/NYUAD/blender/blender-4.1.1-linux-x64/blender}
# The driver compiles Blender's GPU code for the A100 the first time, which takes minutes. Keep the result for the next bakes.
cache=/scratch/$USER/room-bake/cache; export CUDA_CACHE_PATH=$cache/cuda CUDA_CACHE_MAXSIZE=4294967296 OPTIX_CACHE_PATH=/tmp/$USER-$SLURM_JOB_ID OUT=$PWD/out; mkdir -p $cache/cuda $cache/optix $OPTIX_CACHE_PATH; cp $cache/optix/* $OPTIX_CACHE_PATH 2>/dev/null
bake() { $B -b "$1" --python bake.py -- $SIZE $OUT 2>&1 | grep --line-buffered -E '@@|Error|Traceback|error' | sed -u "s/^/$STAGE $PASSES /"; }
t=$SECONDS; echo "== $(hostname), $(nvidia-smi --query-gpu=name,memory.total --format=csv,noheader), $SLURM_CPUS_PER_TASK cores, $SIZE"
STAGE=prep bake room.blend; echo "== prepared after $((SECONDS - t)) s"
for p in albedo,base,alone day,fill,neon,screen+tv fairy,sconce,desklamp,floorlamp salt,mushroom,lava,hearth; do STAGE=pass PASSES=$p bake $OUT/prep.blend & done; wait; echo "== baked after $((SECONDS - t)) s"
cp -u $OPTIX_CACHE_PATH/* $cache/optix 2>/dev/null; STAGE=finish bake $OUT/prep.blend; echo "== exported after $((SECONDS - t)) s"
# the low sun of the afternoon and the early morning, onto the room that was just exported
set -- $SIZE; cp art.png $OUT/art.png
for h in late dawn; do SITE=$OUT $B -b room.blend --python bake_sun.py -- $h $2 $3 $OUT/_$h 2>&1 | grep --line-buffered -E '@@|Error|Traceback|error' | sed -u "s/^/sun $h /" & done; wait; mv $OUT/_late/light_late.png $OUT/_dawn/light_dawn.png $OUT/; rm $OUT/art.png
echo "== finished after $((SECONDS - t)) s"
