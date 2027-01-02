"""python3 captions.py out.ass out.srt cap-film.py : captions timed to the spoken words (times from CTC alignment of the recording)"""
import sys
import runpy
C=runpy.run_path(sys.argv[3])['C']
ev=[]
for i,c in enumerate(C):
    e=c[2] if len(c)>2 else C[i+1][0]; ev.append((c[0],e,c[1]))
f=lambda t,s:(lambda c:f"{c//360000:0{2 if s==',' else 1}d}:{c//6000%60:02d}:{c//100%60:02d}{s}{(c%100):02d}"+("0" if s==',' else ""))(round(t*100))
open(sys.argv[1],'w').write("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\nStyle: C,Anton,168,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,0,0,0,0,100,100,2,0,1,12,4,2,40,40,430,1\n\n[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n"+''.join(f"Dialogue: 0,{f(a,'.')},{f(b,'.')},C,,0,0,{190 if "5 SECOND" in t else 0},,{{\\fscx84\\fscy84\\t(0,90,\\fscx104\\fscy104)\\t(90,150,\\fscx100\\fscy100)}}{t}\n" for a,b,t in ev))
open(sys.argv[2],'w').write(''.join(f"{i+1}\n{f(a,',')} --> {f(b,',')}\n{t}\n\n" for i,(a,b,t) in enumerate(ev)))
