# curatare_firme_2025.awk  (etapa E2, rol A)
# Curăță setul derivat al lui T (mf__firme_identificate__<AN>__v1_parte*.csv). Nu modifică fișierele lui T.
# Anul se dă cu AN=<an> (implicit 2025). Formatul seturilor identificate e același în 2020–2025.
# Rulare (din date/staging, în Git Bash; fișierele se dau de DOUĂ ori: pas 1 = învață scrierea localităților, pas 2 = scrie):
#   LC_ALL=C.UTF-8 gawk -f ../../scripts/curatare_firme_2025.awk AN=2024 P=1 mf__firme_identificate__2024__v1_parte?.csv \
#       P=2 mf__firme_identificate__2024__v1_parte?.csv
# Ieșiri (în directorul curent): mf__firme_curate__<AN>__v1_parte<n>.csv, curatare_log.csv (2025) sau curatare_log__<AN>.csv
#
# Reguli:
#   - Ş Ţ (sedilă) -> Ș Ț (virgulă); spațiile multiple devin unul
#   - județ: scriere normală (GALAŢI -> Galați); "1.Eroare" -> gol
#   - localitate: se scot prefixele Municipiul/Oraș/Comuna; variantele care diferă doar prin
#     diacritice/majuscule/cratimă, în același județ, primesc scrierea cea mai frecventă
#   - î din interiorul cuvântului -> â (Vînători -> Vânători); "01.dec" -> "1 Decembrie"
#   - CUI: verificat cu cifra de control; CAEN: 4 cifre, ca text
#   - profit_net = profit - pierdere; gol doar dacă ambele lipsesc; valorile lipsă rămân goale, nu 0
#   - stare: neschimbată
function unq(s){ if(s ~ /^"/){ s=substr(s,2,length(s)-2); gsub(/""/,"\"",s) } return s }
function q(s){ if(s ~ /[",]/){ gsub(/"/,"\"\"",s); s="\"" s "\"" } return s }
function sed(s){ gsub(/Ş/,"Ș",s); gsub(/ş/,"ș",s); gsub(/Ţ/,"Ț",s); gsub(/ţ/,"ț",s); gsub(/[ \t]+/," ",s); sub(/^ /,"",s); sub(/ $/,"",s); return s }
function fold(s){ s=tolower(s); gsub(/[ăâ]/,"a",s); gsub(/î/,"i",s); gsub(/ș/,"s",s); gsub(/ț/,"t",s); gsub(/[^a-z0-9]/,"",s); return s }
function title(s, i,c,o,up){ s=tolower(s); up=1; o=""; for(i=1;i<=length(s);i++){ c=substr(s,i,1); o=o (up?toupper(c):c); up=(c==" "||c=="-"||c==".") } gsub(/ De /," de ",o); gsub(/ Din /," din ",o); gsub(/ Cu /," cu ",o); gsub(/ Lui /," lui ",o); gsub(/-De-/,"-de-",o); return o }
function jud(s){ s=sed(s); if(s=="1.Eroare") return ""; if(s ~ /BUCURE/) return "București"; return title(s) }
function lit(c){ return c ~ /[[:alpha:]]/ }
function ia(s, i,n,c,o){ n=length(s); o=""; for(i=1;i<=n;i++){ c=substr(s,i,1); if(i>1 && i<n && lit(substr(s,i-1,1)) && lit(substr(s,i+1,1)) && tolower(substr(s,i-1,1))!="e"){ if(c=="î")c="â"; else if(c=="Î")c="Â" } o=o c } return o }
function pre(s){ sub(/^(MUNICIPIUL|Municipiul|municipiul|ORAȘUL|Orașul|ORAȘ|Oraș|ORAS|Oras|COMUNA|Comuna) +/,"",s); sub(/^(MUN|Mun|mun|COM|Com)[.] */,"",s); return s }
function loc0(s){ s=sed(s); if(s=="01.dec") s="1 Decembrie"; return pre(s) }
function loc1(s){ return ia(loc0(s)) }
function caps(s){ return s==toupper(s) }
function ck(c, n,k,i,t){ n=length(c); if(c !~ /^[0-9]+$/ || n<2 || n>10) return 0; k=substr(c,n,1); c=sprintf("%9s",substr(c,1,n-1)); gsub(/ /,"0",c); t=0; for(i=1;i<=9;i++) t+=substr(c,i,1)*substr("753217532",i,1); t=(t*10)%11; if(t==10)t=0; return t==k }
BEGIN{ FPAT="([^,]*)|(\"([^\"]|\"\")*\")"; OFS="," }
FNR==1{ if(P==2){ part++; if(!done){ done=1
   for(x in V){ split(x,a,SUBSEP); k=a[1] SUBSEP a[2]; if(k in A) k=a[1] SUBSEP A[k]; v=a[3]; sc=V[x]+(caps(v)?0:1e7); if(!(k in B)||sc>B[k]||(sc==B[k]&&v<W[k])){B[k]=sc;W[k]=v} }
   for(k in W) if(caps(W[k])) W[k]=title(W[k]) }
  if(AN=="") AN=2025; out="mf__firme_curate__" AN "__v1_parte" part ".csv"
  h="cui,denumire,cod_caen,caen_diviziune,judet,localitate,an_fiscal,cifra_afaceri,profit_net,nr_salariati,stare,sursa_bilant"
  for(i=8;i<=26;i++) if(i!=20) h=h "," $i
  sub(/,profit_net,pierdere_neta$/,",profit_net_bilant,pierdere_neta_bilant",h)
  print h > out }
 next }
P==1{ j=jud(unq($4)); l=loc1(unq($5)); if(l!=""){ k=fold(l); r=fold(loc0(unq($5))); if(r!=k) A[j,r]=k; V[j,k,l]++ } next }
{ n++; jr=unq($4); lr=unq($5); dr=unq($3); j=jud(jr); l=loc1(lr); d=sed(dr); k=fold(l); if((j,k) in A) k=A[j,k]
  if(l!="") l=(j=="București" && k ~ /^bucuresti/) ? "București" : W[j,k]
  if(d!=dr)cd++; if(j!=jr)cj++; if(l!=lr)cl++; if(jr=="1.Eroare")ce++; if(j=="")fj++; if(!ck($2))bc++; if($7 !~ /^[0-9][0-9][0-9][0-9]$/ || $7=="0000")bk++
  if($25!=""||$26!="") r=$25-$26; else {r="";rn++}
  o=$2 OFS q(d) OFS $7 OFS substr($7,1,2) OFS j OFS q(l) OFS AN OFS $20 OFS r OFS $27 OFS $6 OFS $1
  for(i=8;i<=26;i++) if(i!=20) o=o OFS $i
  print o > out }
END{ lg=(AN==2025) ? "curatare_log.csv" : "curatare_log__" AN ".csv"; print "verificare,numar" > lg
 print "randuri," n "\ndenumiri_schimbate," cd+0 "\njudete_schimbate," cj+0 "\nlocalitati_schimbate," cl+0 "\njudet_eroare_golit," ce+0 "\nfara_judet," fj+0 "\ncui_invalid," bc+0 "\ncaen_invalid," bk+0 "\nprofit_net_lipsa," rn+0 > lg }
