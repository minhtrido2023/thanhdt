#!/bin/bash
# Dựng bản SAO pipeline cũ (export_shadow_v21 + r3 + p1/p2/p4/p6) trỏ vào fixture đóng băng.
# 0 ghi vào thư mục nghiên cứu khoá hash: chỉ cp ra $O rồi sed trên bản sao.
# Dùng: build_old_harness.sh <FIXTURE_ROOT> <OUT_DIR_TMP>
set -euo pipefail
FX=$1; O=$2; WC=/home/trido/thanhdt/WorkingClaude; R=$WC/mike/agents/Taylor/research
rm -rf "$O"; mkdir -p $O/pillar2_v2_itf_20261202/out $O/pillar2_v21_shadow_20261203/out $O/pillar2_rating_eval_20261203/out
cp $R/pillar2_v2_itf_20261202/p{1,2,4,6}_*.py $O/pillar2_v2_itf_20261202/
cp $R/pillar2_v21_shadow_20261203/export_shadow_v21.py $O/pillar2_v21_shadow_20261203/
cp $R/pillar2_rating_eval_20261203/r3_export_descriptive_shadow.py $O/pillar2_rating_eval_20261203/
cp $R/pillar2_rating_eval_20261203/out/prereg_rating_lock.json $O/pillar2_rating_eval_20261203/out/
for f in ca_snapshot_v2 foreign_flow_v2 prop_flow_v2 insider_v2 panel_p2_v2; do ln -s $FX/raw/$f.parquet $O/pillar2_v2_itf_20261202/out/; done
ln -s $R/pillar2_v2_itf_20261202/out/scored_panel_v2.parquet $O/pillar2_v2_itf_20261202/out/
sed -i "s#^WC = \"/home/trido/thanhdt/WorkingClaude\"#WC = \"$FX\"#" $O/pillar2_v2_itf_20261202/p{2,4,6}_*.py $O/pillar2_v21_shadow_20261203/export_shadow_v21.py
sed -i "s#Path(\"/home/trido/thanhdt/WorkingClaude/data/VNINDEX.csv\")#Path(\"$FX/data/VNINDEX.csv\")#" $O/pillar2_v2_itf_20261202/p1_itf_features.py
cat > $O/run_old.sh <<EOS
#!/bin/bash
set -e
cd $O
export PYTHONPATH=$WC:$WC/mike/bin
/home/trido/thanhdt/wc_venv/bin/python pillar2_v21_shadow_20261203/export_shadow_v21.py --asof \$1 --out-dir $O/pillar2_v21_shadow_20261203/out
/home/trido/thanhdt/wc_venv/bin/python pillar2_rating_eval_20261203/r3_export_descriptive_shadow.py
EOS
chmod +x $O/run_old.sh
echo "harness: $O/run_old.sh <asof>"
