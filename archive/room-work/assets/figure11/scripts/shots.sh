# usage: shots.sh OUTDIR [WAITms]
O=$1; mkdir -p $O; U=http://localhost:5299/index.html; cd /tmp/shot; export WAIT=${2:-45000}
node shot.mjs $O/back34.png "$U?cam=0.7,-0.9,1.95,-0.86,0.8,1.25,38" >/dev/null 2>&1 &
node shot.mjs $O/back.png "$U?cam=-0.1,-0.9,1.45,-0.86,0.8,1.0,42" >/dev/null 2>&1 &
node shot.mjs $O/side.png "$U?cam=1.7,0.7,0.95,-0.86,0.7,0.6,32" >/dev/null 2>&1 &
wait
