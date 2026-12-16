# normalizeaza_firme_v2.awk  (etapa E2, rol A)
# Face setul curățat v2 dintr-un an al setului v1: aplică corecturile SIGURE de localitate și adaugă versiunea CAEN.
#
# Rulare (din data-analysis/, în Git Bash), câte un an:
#   LC_ALL=C.UTF-8 gawk -v AN=2025 -f scripts/normalizeaza_firme_v2.awk \
#       date/output/siruta__nepotriviri_localitati__2020_2025__v2.csv date/output/caen_nomenclator_v1.csv \
#       date/staging/mf__firme_curate__2025__v1_parte?.csv
# Scrie date/staging/mf__firme_curate__<AN>__v2_parte<n>.csv (aceleași părți ca v1); sumarul merge la stderr.
#
# Ce schimbă față de v1 (restul coloanelor rămân neatinse):
#   - localitate: înlocuită cu localitate_corectata DOAR unde lista SIRUTA are corectura_sigura = da
#     (aceeași denumire, doar diacritice / cratime / î->â adăugate, o singură denumire SIRUTA candidată în județ);
#     cele neclare (corectura_sigura = nu, lipsa) rămân cum erau
#   - localitate_originala (coloană nouă, la final): denumirea din v1, mereu completată când localitatea există
#   - caen_versiune (coloană nouă, la final), după caen_nomenclator_v1.csv (nivel clasă):
#       2020–2023: Rev.2
#       2024:      Rev.3 dacă codul există doar în Rev.3, altfel Rev.2 (Rev.3 se aplică din 01.01.2025)
#       2025:      Rev.2 sau Rev.3 dacă codul există doar într-una; ambiguu dacă există în amândouă
#       cod gol -> gol; cod care nu există în niciuna -> necunoscut
#   - corecturi manuale (decizie de echipă, 16.12.2026), pe lângă cele sigure: Hunedoara „Ha_eg” -> Hațeg (literă stricată în sursă),
#     Constanța „Basarabi” -> Murfatlar (orașul a fost redenumit). Restul denumirilor neclare rămân ca în sursă.
function unq(s){ if(s ~ /^"/){ s=substr(s,2,length(s)-2); gsub(/""/,"\"",s) } return s }
function q(s){ if(s ~ /[",\r\n]/){ gsub(/"/,"\"\"",s); s="\"" s "\"" } return s }
BEGIN{ FPAT="([^,]*)|(\"([^\"]|\"\")*\")"; OFS=","; if(AN=="") { print "lipsește -v AN=<an>" > "/dev/stderr"; exit 1 } }
BEGIN{ COR["Hunedoara" SUBSEP "Ha_eg"]="Hațeg"; COR["Constanța" SUBSEP "Basarabi"]="Murfatlar" }
FNR==1 { f++; if(f<=2){ for(i=1;i<=NF;i++) H[f,$i]=i; next }
  for(i=1;i<=NF;i++) col[$i]=i
  if(!("localitate" in col) || !("cod_caen" in col)){ print "lipsesc coloanele localitate/cod_caen în " FILENAME > "/dev/stderr"; exit 1 }
  out=FILENAME; sub(/.*\//,"",out); if(out !~ "__" AN "__v1_parte"){ print "fișierul nu e din anul " AN ": " FILENAME > "/dev/stderr"; exit 1 }
  sub(/__v1_/,"__v2_",out); out="date/staging/" out; files[++nf]=out
  print $0 ",localitate_originala,caen_versiune" > out; next }
f==1 { if(unq($H[1,"corectura_sigura"])=="da") COR[unq($H[1,"judet"]) SUBSEP unq($H[1,"localitate"])]=unq($H[1,"localitate_corectata"]); next }
f==2 { if(unq($H[2,"nivel"])=="clasa") V[unq($H[2,"cod"]), unq($H[2,"versiune"])]=1; next }
{ j=unq($col["judet"]); l=unq($col["localitate"]); orig=$col["localitate"]
  if((j SUBSEP l) in COR){ $col["localitate"]=q(COR[j SUBSEP l]); nc++ }
  c=unq($col["cod_caen"]); r2=((c,"Rev.2") in V); r3=((c,"Rev.3") in V)
  if(c=="") v=""
  else if(!r2 && !r3) v="necunoscut"
  else if(AN<2024) v=r2 ? "Rev.2" : "necunoscut"
  else if(AN==2024) v=(r3 && !r2) ? "Rev.3" : "Rev.2"
  else v=(r2 && r3) ? "ambiguu" : (r2 ? "Rev.2" : "Rev.3")
  cv[v]++; n++
  if(AN==2024 && v=="Rev.3") print "2024 Rev.3: cui " $col["cui"] ", cod " c > "/dev/stderr"
  print $0, orig, v > out }
END{ if(n){ printf "%s: %d rânduri, %d localități corectate; caen_versiune:", AN, n, nc > "/dev/stderr"
  for(k in cv) printf " [%s]=%d", k, cv[k] > "/dev/stderr"; print "" > "/dev/stderr" } }
