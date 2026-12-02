cd /home/instinct/walkcor
for job in "c11 11" "c21 21" "c7 7"; do
 set -- $job
 /usr/bin/python3 wan_guard_mag2.py $1 $2 > wan-$1.log 2>&1
done
