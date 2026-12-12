UA="AfricaPowerWatch/1.0 (https://www.youtube.com/@AfricaPowerWatch) curl"
while IFS='|' read k p m; do
  [ -s $k.ok ] && continue
  f=${p##*/}
  if [ $m = t ]; then u="https://upload.wikimedia.org/wikipedia/commons/thumb/$p/1920px-$f"; elif [ $m = s ]; then u="https://upload.wikimedia.org/wikipedia/commons/thumb/$p/960px-$f"; else u="https://upload.wikimedia.org/wikipedia/commons/$p"; fi
  for i in 1 2 3 4 5 6 7 8 9 10 11 12; do
    c=$(curl -s -A "$UA" -o $k.jpg -w '%{http_code}' "$u")
    if [ "$c" = 200 ]; then echo ok > $k.ok; echo "$k ok $(identify -format '%wx%h' $k.jpg)"; break; fi
    echo "$k $c"; sleep 300
  done
  sleep 60
done < list.txt
echo DL_DONE
