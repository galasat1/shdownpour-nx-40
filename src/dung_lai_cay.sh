#!/bin/bash
# dung_lai_cay.sh: dung lai cay ~/shd_lsfg tu ma_da_va (24/12/2026). Chay 1 lan sau khi da don dep.
set -e
W=/home/user/shd_lsfg; K=/mnt/c/port/tools/lsfg/ports/ma_da_va
mkdir -p $W; cd $W
lay() { # ten url commit
  [ -d $1/.git ] && { echo "co san $1"; return; }
  mkdir -p $1; cd $1; git init -q; git remote add origin $2
  git fetch -q --depth 1 origin $3; git checkout -q FETCH_HEAD; cd $W; echo "xong clone $1 $(date +%T)"
}
lay mesa-switch https://github.com/danfromtico/mesa-switch.git d4a00ea0ab3f59afb967cc5d779e4263d237bd77 &
lay prototype-switch https://github.com/fungalspores/prototype-switch.git b133dc62aa24cff7608dc259904fd23090b3a675 &
lay masseffect-nx https://github.com/nebadasSwifty/masseffect-nx.git 96b6e0914c833791d807d2c3be1bace561af20cc &
lay shd-switch https://github.com/fungalspores/silent-hill-downpour-switch.git 04b409eb5e69d2e4181ad37874ef301d5cb79fcd &
wait
for r in mesa-switch masseffect-nx shd-switch; do
  cd $W/$r; [ -f .da_va ] && continue
  git submodule update --init --recursive --depth 1 2>&1 | tail -3 || true
  p=$K/shd_lsfg_$r.patch; n=$K/shd_lsfg_$r.file_moi.tgz
  if git apply --check $p 2>/tmp/loi_$r; then git apply $p; echo "VA OK $r"; else echo "VA LOI $r"; head -5 /tmp/loi_$r; fi
  [ -f $n ] && tar xzf $n && echo "FILE MOI OK $r"
  touch .da_va
done
echo DUNG_CAY_XONG; du -sh $W/*
