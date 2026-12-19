set -e
W=/home/agent/work/w_fig10/web
b64=$(mktemp); base64 -w0 /mnt/project-files/room-work/assets/figure10/figure10.glb > $b64
cp $b64 $W/public/models/person.glb.txt; cp $b64 $W/public/models/figure3.glb.txt; rm $b64
cd $W && npx vite build -c vite.viewer.config.js >/tmp/f10build.log 2>&1 && tail -2 /tmp/f10build.log
cmp $W/public/models/person.glb.txt $W/dist-viewer/models/person.glb.txt && echo dist-ok
