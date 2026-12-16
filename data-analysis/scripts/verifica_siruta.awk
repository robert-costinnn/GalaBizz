# verifica_siruta.awk  (etapa E2, rol A)
# Compară localitățile din setul curățat cu nomenclatorul SIRUTA al INS și scrie DOAR localitățile care diferă,
# cu corectura propusă și cu marcajul dacă e sigură.
#
# Sursa: INS, SIRUTA semestrul 1 2026, data.gov.ro (setul „siruta_s1-2026”), fișierul siruta_s1_2026.csv
# (separator ;, UTF-8 cu BOM). Detalii și SHA-256 în surse.md.
#
# Rulare (din data-analysis/, în Git Bash):
#   LC_ALL=C.UTF-8 gawk -f scripts/verifica_siruta.awk <dir>/siruta_s1_2026.csv date/staging/mf__firme_curate__2025__v1_parte?.csv \
#       > date/output/siruta__nepotriviri_localitati__2025__v2.csv
# Opțional -v NRCOL=<nume> dă numele coloanei cu numărul de rânduri (implicit nr_firme_2025; pe mai mulți ani: nr_randuri_2020_2025).
# Opțional -v 'JUDETE=Galați=17,Iași=22,...' limitează la județele date (județul din date = codul JUD din SIRUTA);
# fără el se iau toate județele, legate după denumire de rândurile de nivel 1 din SIRUTA (JUDEȚUL X / MUNICIPIUL BUCUREȘTI).
#
# Reguli:
#   - din SIRUTA se iau nivelurile 2 (municipiu/oraș/comună, fără prefixele MUNICIPIUL/ORAȘ) și 3 (localitățile), în același județ
#   - forma corectă = denumirea SIRUTA scrisă ca în setul curățat: ş ţ -> ș ț, inițiale mari, cuvintele de legătură (de, din, cu, lui, cel, sub, la, pe, și, în...) mici, cifrele romane mari
#   - aceeași denumire cu alte majuscule = potrivire (setul curățat are deja „cel”, „de sub” etc. scrise corect)
#   - tip_nepotrivire:
#       scriere      = aceeași denumire dacă se ignoră diacriticele, cratimele și spațiile (ex. „Filiasi” / Filiași)
#       grafie_veche = se potrivește doar dacă â, î și i se consideră la fel (ex. „Cimpeni” / Câmpeni)
#       lipsa        = nicio potrivire în județ
#   - corectura_sigura = da doar pentru scriere / grafie_veche cu o SINGURĂ denumire SIRUTA candidată și numai dacă
#     corectura doar adaugă diacritice/cratime sau trece i/î în â (funcția sigur); altfel „nu”;
#     dacă sunt mai multe denumiri diferite, sau nicio potrivire, rămâne „nu” și localitatea nu se corectează
#   - cod_siruta: toate codurile SIRUTA cu forma propusă (comuna și satul cu același nume au coduri diferite), separate prin |
function vir(s){ gsub(/Ş/,"Ș",s); gsub(/ş/,"ș",s); gsub(/Ţ/,"Ț",s); gsub(/ţ/,"ț",s); return s }
function up(s){ return toupper(vir(s)) }
function fold(s){ s=up(s); gsub(/[ĂÂ]/,"A",s); gsub(/Î/,"I",s); gsub(/Ș/,"S",s); gsub(/Ț/,"T",s); gsub(/[^A-Z0-9]/,"",s); return s }
function fold2(s){ s=up(s); gsub(/[ÂÎ]/,"I",s); return fold(s) }
function title(s, i,c,o,u,n,w,k){ s=tolower(s); u=1; o=""; for(i=1;i<=length(s);i++){ c=substr(s,i,1); o=o (u?toupper(c):c); u=(c==" "||c=="-"||c==".") }
  n=split(o,w," "); o=""; for(k=1;k<=n;k++){ if(k>1 && tolower(w[k]) ~ /^(de|din|cu|lui|cel|sub|la|pe|peste|pre|și|în|a|al|ale)$/) w[k]=tolower(w[k]); if(toupper(w[k]) ~ /^[IVX]+$/) w[k]=toupper(w[k]); o=o (k>1?" ":"") w[k] }
  gsub(/-De-/,"-de-",o); return o }
# sigur(l,pr): litera din date e aceeași cu cea din SIRUTA sau e varianta ei fără diacritic (a->ă/â, i->î/â, s->ș, t->ț),
# ori î->â; o corectură care ar scoate sau schimba un diacritic existent nu e sigură. Separatorii (spațiu, cratimă, punct) nu contează.
function sigur(l,pr, a,b,i,x,y){ a=up(l); b=up(pr); gsub(/[ .-]/,"",a); gsub(/[ .-]/,"",b); if(length(a)!=length(b)) return 0
  for(i=1;i<=length(a);i++){ x=substr(a,i,1); y=substr(b,i,1); if(x==y) continue
    if(x=="A" && (y=="Ă"||y=="Â")) continue; if(x=="I" && (y=="Î"||y=="Â")) continue; if(x=="Î" && y=="Â") continue
    if(x=="S" && y=="Ș") continue; if(x=="T" && y=="Ț") continue; return 0 } return 1 }
function q(s){ if(s ~ /[",]/){ gsub(/"/,"\"\"",s); s="\"" s "\"" } return s }
function addf(F,C,k,nm,cod){ if(k in F){ if(index("|" F[k] "|","|" nm "|")==0) F[k]=F[k] "|" nm; C[k]=C[k] "|" cod } else { F[k]=nm; C[k]=cod } }
BEGIN{ if(JUDETE!=""){ n=split(JUDETE,a,","); for(i=1;i<=n;i++){ split(a[i],b,"="); JC[b[1]]=b[2] } fix=1 } OFS="," }
FNR==1 && FILENAME ~ /siruta/ { FS=";"; $0=$0; sir=1; next }
FILENAME ~ /siruta/ { sub(/\r$/,""); nm=up($2)
  if($7==1){ j=nm; sub(/^(JUDEȚUL|MUNICIPIUL) /,"",j); JF[fold(j)]=$4; next }
  sub(/^(MUNICIPIUL|ORAȘ) /,"",nm)
  addf(FX,CX,$4 SUBSEP nm,nm,$1); addf(F1,C1,$4 SUBSEP fold(nm),nm,$1); addf(F2,C2,$4 SUBSEP fold2(nm),nm,$1)
  next }
FNR==1 { if(!sir){ print "lipsește fișierul SIRUTA (primul argument)" > "/dev/stderr"; exit 1 } FPAT="([^,]*)|(\"([^\"]|\"\")*\")"; $0=$0; next }
{ j=$5; if(j=="") next
  if(!(j in JC)){ if(fix) next; if(fold(j) in JF) JC[j]=JF[fold(j)]; else { if(!(j in NJ)) print "județ fără cod SIRUTA: [" j "]" > "/dev/stderr"; NJ[j]=1; next } }
  l=$6; if(l ~ /^"/){ l=substr(l,2,length(l)-2); gsub(/""/,"\"",l) } c[j SUBSEP l]++ }
END{
  if(!sir) exit 1
  if(NRCOL=="") NRCOL="nr_firme_2025"
  print "judet,localitate," NRCOL ",tip_nepotrivire,propunere_siruta,cod_siruta,corectura_sigura,localitate_corectata"
  for(k in c){ split(k,p,SUBSEP); jc=JC[p[1]]; l=p[2]; tot[p[1]]++
    if(l=="") continue
    if((jc SUBSEP up(l)) in FX) continue
    else if((jc SUBSEP fold(l)) in F1){ t="scriere"; pr=F1[jc SUBSEP fold(l)]; co=C1[jc SUBSEP fold(l)] }
    else if((jc SUBSEP fold2(l)) in F2){ t="grafie_veche"; pr=F2[jc SUBSEP fold2(l)]; co=C2[jc SUBSEP fold2(l)] }
    else { t="lipsa"; pr=""; co="" }
    sig=(t!="lipsa" && index(pr,"|")==0 && sigur(l,pr)) ? "da" : "nu"; lc=(sig=="da") ? title(pr) : ""
    nep[p[1]]++; out[++no]=p[1] SUBSEP l SUBSEP c[k] SUBSEP t SUBSEP pr SUBSEP co SUBSEP sig SUBSEP lc }
  for(i=1;i<=no;i++){ split(out[i],r,SUBSEP); key[i]=sprintf("%s\t%09d\t%s", r[1], 999999999-r[3], r[2]); idx[key[i]]=i }
  m=asort(key, sk)
  for(i=1;i<=m;i++){ split(out[idx[sk[i]]],r,SUBSEP); print q(r[1]), q(r[2]), r[3], r[4], q(r[5]), r[6], r[7], q(r[8]) }
  for(j in tot) print j ": " tot[j] " denumiri distincte, " nep[j]+0 " diferite de SIRUTA" > "/dev/stderr"
}
