set -e
cd "$(dirname "$0")"
for k in A B C; do APW_W=1080 APW_H=1920 python3 short.py $k preview > sh$k.log 2>&1; python3 shortmix.py $k >> sh$k.log 2>&1; done
echo SHORTS_DONE
