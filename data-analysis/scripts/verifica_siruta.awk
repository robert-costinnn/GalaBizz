# verifica_siruta.awk  (etapa E2, rol A)
# Compară localitățile din setul curățat 2025 cu nomenclatorul SIRUTA al INS și scrie DOAR nepotrivirile.
# Nu corectează nimic: coloana propunere_siruta e doar o sugestie, de verificat de om.
#
# Sursa: INS, SIRUTA semestrul 1 2026, data.gov.ro (setul „siruta_s1-2026”), fișierul siruta_s1_2026.csv
# (separator ;, UTF-8 cu BOM). Detalii și SHA-256 în surse.md.
#
# Rulare (din data-analysis/, în Git Bash):
#   LC_ALL=C.UTF-8 gawk -v 'JUDETE=Galați=17,Iași=22,Constanța=13,Brăila=9,Bacău=4,Dolj=16,Cluj=12,Timiș=35' \
#       -f scripts/verifica_siruta.awk <dir>/siruta_s1_2026.csv date/staging/mf__firme_curate__2025__v1_parte?.csv \
#       > date/output/siruta__nepotriviri_localitati__2025__v1.csv
# JUDETE = județul din date = codul JUD din SIRUTA (Galați + județele orașelor benchmark din README-data.md §5).
#
# Reguli:
#   - din SIRUTA se iau nivelurile 2 (municipiu/oraș/comună, fără prefixele MUNICIPIUL/ORAȘ) și 3 (localitățile), în același județ
#   - potrivire = aceeași denumire, fără diferențe de majuscule și de ş/ș, ţ/ț; acestea nu se scriu în ieșire
#   - scriere      = aceeași denumire dacă se ignoră diacriticele, cratimele și spațiile (ex. „Filiasi” / FILIAȘI)
#   - grafie_veche = se potrivește doar dacă â, î și i se consideră la fel (ex. „Cimpeni” / CÂMPENI, „Râșca” / RIŞCA)
#   - lipsa        = nicio potrivire în județ; propunerea rămâne goală
#   - mai multe localități SIRUTA cu aceeași formă: toate codurile, separate prin |
BEGIN{ n=split(JUDETE,a,","); for(i=1;i<=n;i++){ split(a[i],b,"="); JC[b[1]]=b[2] } OFS="," }
function vir(s){ gsub(/Ş/,"Ș",s); gsub(/ş/,"ș",s); gsub(/Ţ/,"Ț",s); gsub(/ţ/,"ț",s); return s }
function up(s){ return toupper(vir(s)) }
function fold(s){ s=up(s); gsub(/[ĂÂ]/,"A",s); gsub(/Î/,"I",s); gsub(/Ș/,"S",s); gsub(/Ț/,"T",s); gsub(/[^A-Z0-9]/,"",s); return s }
function fold2(s){ s=up(s); gsub(/[ÂÎ]/,"I",s); return fold(s) }
function q(s){ if(s ~ /[",]/){ gsub(/"/,"\"\"",s); s="\"" s "\"" } return s }
FNR==1 && FILENAME ~ /siruta/ { FS=";"; $0=$0; sir=1; next }
FILENAME ~ /siruta/ { sub(/\r$/,""); if($7<2) next; nm=$2; sub(/^(MUNICIPIUL|ORAŞ|ORAȘ) /,"",nm); nm=up(nm)
  EX[$4 SUBSEP nm]=1
  k1=$4 SUBSEP fold(nm);  if(k1 in F1){ if(index("|" F1[k1] "|","|" nm "|")==0) F1[k1]=F1[k1] "|" nm; C1[k1]=C1[k1] "|" $1 } else { F1[k1]=nm; C1[k1]=$1 }
  k2=$4 SUBSEP fold2(nm); if(k2 in F2){ if(index("|" F2[k2] "|","|" nm "|")==0) F2[k2]=F2[k2] "|" nm; C2[k2]=C2[k2] "|" $1 } else { F2[k2]=nm; C2[k2]=$1 }
  next }
FNR==1 { if(!sir){ print "lipsește fișierul SIRUTA (primul argument)" > "/dev/stderr"; exit 1 } FPAT="([^,]*)|(\"([^\"]|\"\")*\")"; $0=$0; next }
{ j=$5; if(!(j in JC)) next; l=$6; if(l ~ /^"/){ l=substr(l,2,length(l)-2); gsub(/""/,"\"",l) } c[j SUBSEP l]++ }
END{
  if(!sir) exit 1
  print "judet,localitate,nr_firme_2025,tip_nepotrivire,propunere_siruta,cod_siruta"
  for(k in c){ split(k,p,SUBSEP); jc=JC[p[1]]; l=p[2]; tot[p[1]]++
    if(l=="" || ((jc SUBSEP up(l)) in EX)) continue
    if((jc SUBSEP fold(l)) in F1){ t="scriere"; pr=F1[jc SUBSEP fold(l)]; co=C1[jc SUBSEP fold(l)] }
    else if((jc SUBSEP fold2(l)) in F2){ t="grafie_veche"; pr=F2[jc SUBSEP fold2(l)]; co=C2[jc SUBSEP fold2(l)] }
    else { t="lipsa"; pr=""; co="" }
    nep[p[1]]++; out[++no]=p[1] SUBSEP l SUBSEP c[k] SUBSEP t SUBSEP pr SUBSEP co }
  # ordonat: județ, apoi după numărul de firme descrescător
  for(i=1;i<=no;i++){ split(out[i],r,SUBSEP); key[i]=sprintf("%s\t%09d\t%s", r[1], 999999999-r[3], r[2]) ; idx[key[i]]=i }
  m=asort(key, sk)
  for(i=1;i<=m;i++){ split(out[idx[sk[i]]],r,SUBSEP); print q(r[1]), q(r[2]), r[3], r[4], q(r[5]), r[6] }
  for(j in tot) print j ": " tot[j] " denumiri distincte, " nep[j]+0 " nepotrivite" > "/dev/stderr"
}
