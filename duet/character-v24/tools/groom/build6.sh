#!/bin/bash
# round 6 groom settings
cd .
python3 gen_groom6.py n=10000 feather=0.022 lenfe=0.032 lenape=0.012 ao0=0.97 ao1=0.97 ao3=1.0 cardvar=0.03 h3=0.0042 \
  clumpsize=24 clumpdir=0.65 ct0=0.72 l3=0.07 l2frac=0.16 ct1=1.28 celong=0.72 csm=0.5 cgain=0.6 Lside=0.012 Ltop=0.034 lback=0.15 mbL=0.0 mbH=0.5 mbw=0.45 swirl=1.6 swr=0.036 \
  visd=0.02 visH=0.7 visL=0.3 sparseF=0.35 rootlift=1.0 tipm=0.3 toplift=0.2 up0=-0.35 upw=1.25 upp=1.4 lowdark=0.0 lowlift=0.16 nlen=0.5 nlight=0.35 nthin=0.1 fenape=0.018 \
  crownlow=0.13 lj0=0.5 lj1=1.5 w2=0.0024 w3=0.0016 \
  rootlift0=1.0 root=0.1341,0.1138,0.0940 mid=0.2018,0.1715,0.1438 tip=0.2673,0.2284,0.1899 "$@"
