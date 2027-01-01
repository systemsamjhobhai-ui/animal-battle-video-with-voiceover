"""python3 captions.py out.ass out.srt : captions timed to the spoken words (times from CTC alignment of the recording)"""
import sys
C=[(0.08,"AGAR EARTH"),(0.76,"ACHANAK"),(1.24,"RUK GAYI..."),(2.10,"TOH AAP SEEDHE"),(3.00,"HAZAARON KILOMETER"),(4.14,"DOOR JA KAR"),(4.82,"GIR SAKTE HO!!",5.66),
(6.10,"KYUNKI EARTH"),(6.80,"LAGBHAG"),(7.50,"1,670"),(8.94,"KILOMETER PER HOUR"),(9.68,"KI SPEED SE"),(10.20,"GHOOM RAHI HAI!",10.80),
(11.22,"AUR AGAR EARTH"),(11.94,"ACHANAK"),(12.38,"RUK GAYI..."),(13.06,"TOH AAPKA BODY"),(13.90,"APNI PURANI"),(14.60,"SPEED SE"),(15.18,"AAGE BADHTA"),(15.70,"RAHEGA!",16.14),
(16.54,"LEKIN ASLI"),(17.30,"TABAHI TOH"),(17.98,"ABHI SHURU HOGI!",18.96),
(19.38,"BUILDINGS"),(19.78,"TOOTENGI!"),(20.56,"GAADIYAN"),(21.02,"UDENGI!"),(21.66,"AUR HAWA"),(22.26,"EK SUPER-POWERFUL"),(23.58,"STORM"),(23.98,"BAN JAYEGI!",24.62),
(25.08,"LEKIN SAMUNDAR"),(26.00,"KA KYA HOGA?",26.62),
(27.06,"PAANI BHI"),(27.60,"APNI RAFTAAR SE"),(28.40,"AAGE BADHEGA!"),(29.26,"AUR MASSIVE"),(30.02,"TSUNAMIS"),(30.64,"COASTAL CITIES"),(31.38,"KO TABAH"),(31.98,"KAR SAKTI HAIN!",32.68),
(33.08,"SIRF 5 SECOND..."),(34.54,"AUR HAMARI"),(35.10,"DUNIYA"),(35.56,"PEHCHAAN MEIN"),(36.18,"NAHI AAYEGI!",36.95)]
ev=[]
for i,c in enumerate(C):
    e=c[2] if len(c)>2 else C[i+1][0]; ev.append((c[0],e,c[1]))
f=lambda t,s:(lambda c:f"{c//360000:0{2 if s==',' else 1}d}:{c//6000%60:02d}:{c//100%60:02d}{s}{(c%100):02d}"+("0" if s==',' else ""))(round(t*100))
open(sys.argv[1],'w').write("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\nStyle: C,Anton,168,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,0,0,0,0,100,100,2,0,1,12,4,2,40,40,430,1\n\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"+''.join(f"Dialogue: 0,{f(a,'.')},{f(b,'.')},C,,0,0,{190 if "5 SECOND" in t else 0},,{{\\fscx84\\fscy84\\t(0,90,\\fscx104\\fscy104)\\t(90,150,\\fscx100\\fscy100)}}{t}\n" for a,b,t in ev))
open(sys.argv[2],'w').write(''.join(f"{i+1}\n{f(a,',')} --> {f(b,',')}\n{t}\n\n" for i,(a,b,t) in enumerate(ev)))
