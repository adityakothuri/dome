cd /home/claude/work
r(){ [ -s fin/$5.png ] || python3 views.py $1 $2 $3 $4 fin/$5.png $6 $7 > fin/$5.log 2>&1; echo "$5 $(date +%T) $(ls -la fin/$5.png | awk '{print $5}')"; }
r inside 3600 3000 40 inside
r exploded 4200 2900 40 exploded
r dock 2600 2080 40 dock
for k in 0 1 2; do r mod$k 1800 1800 36 mod$k; done
for n in dome_A_v42_B_v11_assembly dome_v53_assembly dome_p1_assembly rev14_product_assembly tedx_on_dish_folded; do r hist 1300 1300 24 h_$n $n; done
r hist 1300 1300 24 h_dome_v50_assembly_20deg dome_v50_assembly_20deg x
r section 1800 2600 32 section 50
r hero 6000 6600 40 hero
