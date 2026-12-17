import pathlib,re,sys
R=pathlib.Path(__file__).parent.parent; errs=[]
for f in R.glob("*.html"):
 s=f.read_text()
 for m in re.findall(r'(?:href|src)="([^"#]+)"',s):
  if m.startswith(("http","mailto","data:")): continue
  if not (R/m).exists(): errs.append(f"{f.name}: missing {m}")
 for img in re.findall(r"<img[^>]*>",s):
  if "alt=" not in img: errs.append(f"{f.name}: img no alt {img[:80]}")
 emo=[c for c in s if ord(c)>0x2500 and c not in "—–‘’“”·©×"]
 if emo: errs.append(f"{f.name}: emoji/symbol {set(emo)}")
 if "mahtab" in s.lower().replace("mahtab2003",""): errs.append(f"{f.name}: owner name in text")
# contrast
def lum(h):
 c=[int(h[i:i+2],16)/255 for i in (1,3,5)]
 c=[x/12.92 if x<=.03928 else ((x+.055)/1.055)**2.4 for x in c]
 return .2126*c[0]+.7152*c[1]+.0722*c[2]
def cr(a,b):
 l1,l2=sorted([lum(a),lum(b)],reverse=True); return (l1+.05)/(l2+.05)
pairs=[("#1d1d1f","#f5f5f7"),("#5f5f66","#f5f5f7"),("#5f5f66","#fcfcfd"),("#0060c9","#fcfcfd"),
 ("#f5f5f7","#1e1e1e"),("#a1a1a6","#1e1e1e"),("#a1a1a6","#2c2c2e"),("#4da3ff","#2c2c2e"),("#ffffff","#0060c9")]
for a,b in pairs:
 r=cr(a,b); print(f"contrast {a} on {b}: {r:.2f}:1")
 if r<4.5: errs.append(f"contrast {a}/{b} {r:.2f}")
print("ERRORS:",errs or "none"); sys.exit(1 if errs else 0)
