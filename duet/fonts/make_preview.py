import sys
from PIL import Image, ImageDraw, ImageFont
D, out = sys.argv[1], sys.argv[2]
F = lambda n, s: ImageFont.truetype(f"{D}/{n}.ttf", s)
INK=(16,19,27); INK2=(23,28,40); PAPER=(235,227,211); OAT=(232,220,196); SAGE=(156,175,136)
STONE=(168,162,154); AMBER=(224,164,88); OAK=(176,122,74); CODEBG=(11,14,20)
opts = [
 ("#1  Archivo Expanded + Geist + Geist Mono   (wide HUD)", "Archivo_wdth_wght_118_800", "Archivo_wdth_wght_125_800", "Geist_wght_400", "Geist_Mono_wght_500", False),
 ("#2  Saira Condensed + Hanken Grotesk + Martian Mono   (condensed caps)", "Saira_Condensed_wght_800", "Saira_Condensed_wght_700", "Hanken_Grotesk_wght_400", "Martian_Mono_wdth_wght_87_5_400", True),
 ("#3  Barlow Condensed + Literata + IBM Plex Mono   (night film, current voice)", "Barlow_Condensed_wght_600", "Barlow_Condensed_wght_600", "Literata_opsz_wght_12_400", "IBM_Plex_Mono_wght_400", False),
]
W, BH = 1600, 520
img = Image.new("RGB", (W, BH*len(opts)), INK); d = ImageDraw.Draw(img)
for i,(cap,h1,h2,body,mono,caps) in enumerate(opts):
    y0 = i*BH
    if i % 2: d.rectangle([0,y0,W,y0+BH], fill=INK2)
    d.text((60,y0+34), cap, font=F(mono,18), fill=AMBER)
    d.text((60,y0+76), "01 / LAPTOP · PROJECTS", font=F(mono,15), fill=SAGE)
    t = "Open-source oncology at 2 AM."
    d.text((60,y0+104), t.upper() if caps else t, font=F(h1,[50,66,64][i]), fill=PAPER)
    d.text((60,y0+204), "OpenOncology takes sequencing data in and gives ranked targeted", font=F(body,22), fill=(217,210,196))
    d.text((60,y0+236), "therapies out, checked on a 215-case curated holdout.", font=F(body,22), fill=(217,210,196))
    for k,(lab,val) in enumerate([("HIT@3","0.975"),("MRR","0.946"),("HOLDOUT","215")]):
        x = 60+k*200
        d.text((x,y0+288), lab, font=F(mono,14), fill=SAGE)
        d.text((x,y0+308), val, font=F(h2,44), fill=PAPER)
    d.rectangle([60,y0+384,880,y0+470], fill=CODEBG); d.rectangle([60,y0+384,62,y0+470], fill=OAK)
    d.text((80,y0+398), "def rank(case, top_k=3):", font=F(mono,18), fill=(207,200,184))
    d.text((80,y0+430), "    return sorted(hits, key=conf)[:top_k]  # 0123456789", font=F(mono,18), fill=(207,200,184))
    # HUD box
    bx, by = 980, y0+90
    d.rectangle([bx,by,bx+540,by+330], fill=(26,34,54), outline=(70,72,78))
    d.line([bx,by,bx+18,by], fill=AMBER, width=3); d.line([bx,by,bx,by+18], fill=AMBER, width=3)
    d.line([bx+540,by+330,bx+522,by+330], fill=AMBER, width=3); d.line([bx+540,by+330,bx+540,by+312], fill=AMBER, width=3)
    d.text((bx+24,by+22), "OBJECT 01 / 08", font=F(mono,13), fill=SAGE)
    title = "OPENONCOLOGY"
    d.text((bx+24,by+46), title, font=F(h2 if caps else h2, 40), fill=PAPER)
    d.text((bx+24,by+102), "Sequencing data in. Ranked therapies out.", font=F(body,19), fill=STONE)
    for k,(a,b) in enumerate([("Hit@3","0.975"),("MRR","0.946"),("Curated holdout","215 cases")]):
        yy = by+146+k*38
        d.text((bx+24,yy), a, font=F(body,19), fill=(217,210,196))
        tw = d.textlength(b, font=F(mono,18)); d.text((bx+516-tw,yy+2), b, font=F(mono,18), fill=PAPER)
        d.line([bx+24,yy+30,bx+516,yy+30], fill=(50,56,72))
    d.rectangle([bx+24,by+268,bx+214,by+308], fill=OAT)
    d.text((bx+40,by+278), "OPEN PROJECT", font=F(mono,15), fill=INK)
    d.text((bx+300,by+278), "Explored 3/8", font=F(mono,15), fill=STONE)
img.save(out, optimize=True); print(img.size)
