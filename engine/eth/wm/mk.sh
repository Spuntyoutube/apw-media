for f in *.jpg; do k=${f%.jpg}; [ -s $k.mp4 ] && continue; [ -s $k.ok ] || continue
ffmpeg -v error -loop 1 -i $f -t 30 -r 30 -vf "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,format=yuv420p" -c:v libx264 -preset veryfast -tune stillimage -crf 18 -y $k.mp4 && echo made $k; done
