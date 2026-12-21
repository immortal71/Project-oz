#!/bin/bash
# round 9 groom settings
cd ./data
python3 gen_groom9.py n=10000 feather=0.022 lenfe=0.032 lenape=0.012 ao0=0.97 ao1=0.97 ao3=1.0 cardvar=0.03 h3=0.0042 \
  clumpsize=24 clumpdir=0.65 ct0=0.72 l3=0.07 l2frac=0.16 ct1=1.28 celong=0.72 csm=0.5 cgain=0.3 Lside=0.012 Ltop=0.034 lback=0.15 mbL=0.0 mbH=0.5 mbw=0.45 swirl=1.6 swr=0.036 \
  visd=0.02 visH=0.7 visL=0.3 sparseF=0.35 rootlift=1.0 tipm=0.3 toplift=0.35 up0=-0.35 upw=1.25 upp=1.4 lowdark=0.0 lowlift=0.3 nlen=0.5 nlight=0.35 nthin=0.25 fenape=0.018 \
  crownlow=0.13 lj0=0.5 lj1=1.5 w2=0.0024 w3=0.0016 \
  rootlift0=1.0 root=0.1375,0.1119,0.0930 mid=0.2068,0.1685,0.1423 tip=0.2480,0.2026,0.1700 \
  mK=14 mel=0.8 mdir=0.3 mgain=0.14 medge=0.03 mround=0 mtilt=0 mshade=0.11 l4=0.035 h4=0.0048 ao4=1.0 tw4=0.5 w4=0.0018 L4=1.1 nwarm=0.25 fenape=0.010 nlen=0.3 fepow=1.3 fenape=0.025 nlight=0.15 \
  nwarm=0 tipmb=0.45 pdropb=0.6 ndrop=0.006 nopen=61 nang=0.45 nl0=-0.55 nl1=0.35 tipms=0.45 backs=0.35 nsp=0.35 toplift=0.7 up0=-0.1 \
  root=0.1262,0.1061,0.0866 mid=0.1899,0.1598,0.1325 tip=0.2278,0.1921,0.1583 \
  mgain=0.05 mshade=0.04 medge=0.01 wha=0.25 whc=0.2 fside=0.04 ssp=0.8 sthin=0.35 l4=0.015 L4=0.7 h4=0.003 w4=0.0012 sfz=0.025 sl0=-0.7 sl1=-0.1 slift=0.3 l3=0.045 h3=0.0028 toplift=0.25 ssp=0 slift=0.7 slp=0.7 lowlift=0.42 "$@" && [ -z "$NOMASK" ] && python3 make_mask9.py wnape=0.026 tail=0.008 nin0=0.012 nin=0.010 nofs=-0.006 tailamt=0.1 wside=0.016 samt=1.0 sfd=0.014 sfp=0.8 $MM
