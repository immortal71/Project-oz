set -e
W=/home/agent/work/w_fig11/web
b64=$(mktemp); cp /mnt/project-files/room-work/assets/figure11/figure11.glb /tmp/f11.glb; base64 -w0 /tmp/f11.glb > $b64
cp $b64 $W/public/models/person.glb.txt; cp $b64 $W/public/models/figure3.glb.txt; rm $b64
cd $W && npx vite build -c vite.viewer.config.js >/tmp/f11build.log 2>&1 && tail -2 /tmp/f11build.log
cmp $W/public/models/person.glb.txt $W/dist-viewer/models/person.glb.txt && echo dist-ok
