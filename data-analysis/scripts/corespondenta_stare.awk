# corespondenta_stare.awk  (etapa E2, rol A)
# Tabelul stare_sursa (câmpul STARE din identificarea MF 2026) -> stare (vocabularul din README-data.md §9):
# activa / suspendata / radiata / insolventa / faliment / necunoscut.
#
# Rulare (din data-analysis/, în Git Bash):
#   LC_ALL=C.UTF-8 gawk -f scripts/corespondenta_stare.awk \
#       <dir>/date_identificare_platitori_2026_a_actualizat_iulie.txt \
#       <dir>/date_identificare_platitori_2026_b__actualizat_iulie.txt \
#       date/staging/mf__firme_identificate__20??__v1_parte?.csv > date/output/stare_mapare_v1.csv
# Fișierele de identificare: surse.md, secțiunea 2 (nu sunt în repo). Seturile identificate: arhiva din README-data.md §11.
#
# Reguli:
#   - fișierele .txt sunt identificarea (separator ^, coloana STARE); .csv sunt seturile pe ani (coloana stare)
#   - în identificare se sar rândurile cu mai puține câmpuri decât antetul (un rând din fișierul b e rupt de un
#     salt de linie în adresă); numărul lor și numărătorile pe ani se scriu pe stderr
#   - stare goală = CUI-ul lipsește din identificare -> necunoscut
#   - o valoare care nu e în tabelul de mai jos oprește scriptul: trebuie decisă înainte
function q(s){ if(s ~ /[",;]/){ gsub(/"/,"\"\"",s); s="\"" s "\"" } return s }
function m(src, st, obs){ S[src]=st; O[src]=obs; ord[++n]=src }
BEGIN{
  OFS=","
  m("INREGISTRAT", "activa", "PR #13 backend")
  m("TRANSFER(SOSIRE)", "activa", "PR #13 backend; sediul mutat din alt județ")
  m("RELUARE ACTIVITATE", "activa", "PR #13 backend; activitatea reluată după suspendare")
  m("SUSPENDARE ACTIVITATE", "suspendata", "PR #13 backend")
  m("RADIERE", "radiata", "PR #13 backend")
  m("DIZOLVARE FARA LICHIDARE(FUZIUNE)", "radiata", "absorbită prin fuziune; toate cele 14.988 din identificare au DATA_RADIERE")
  m("DIZOLVARE FARA LICHIDARE(DIVIZARE)", "radiata", "dizolvată prin divizare; activitatea trece la firmele rezultate")
  m("LICHIDAT", "radiata", "lichidarea s-a încheiat; firma nu mai funcționează")
  m("DIZOLVARE CU LICHIDARE(INCEPUT LICHIDARE)", "necunoscut", "lichidare voluntară în curs; nu e insolvență și nici radiere încă")
  m("MODIFICARE PUBLICI", "necunoscut", "instituții publice (școli, primării, spitale), nu firme")
  m("", "necunoscut", "CUI-ul lipsește din identificarea 2026 (de regulă firme închise între timp)")
}
FNR==1{
  ident = (FILENAME ~ /\.txt$/)
  if(ident){ FS="[\\^]"; $0=$0; nf=NF; col=0; for(i=1;i<=NF;i++){ h=$i; sub(/\r$/,"",h); if(h=="STARE") col=i } }
  else { FPAT="([^,]*)|(\"([^\"]|\"\")*\")"; $0=$0; col=0; for(i=1;i<=NF;i++) if($i=="stare") col=i; y=FILENAME; sub(/.*__firme_identificate__/,"",y); y=substr(y,1,4) }
  if(!col){ print "lipsește coloana stare în " FILENAME > "/dev/stderr"; bad=1; exit 1 }
  next
}
{
  if(ident){ sub(/\r$/,""); if(NF<nf){ rupte++; next } v=$col }
  else v=$col
  sub(/ +$/,"",v)
  if(!(v in S)){ print "valoare STARE nedecisă: [" v "] în " FILENAME ":" FNR > "/dev/stderr"; bad=1; exit 1 }
  if(ident) I[v]++; else { C[v,y]++; Y[y]=1 }
}
END{
  if(bad) exit 1
  if(rupte) print "rânduri rupte sărite în identificare: " rupte > "/dev/stderr"
  print "stare_sursa,stare,observatii"
  for(i=1;i<=n;i++){ s=ord[i]; print q(s), S[s], q(O[s]) }
  for(i=1;i<=n;i++){ s=ord[i]; l="[" s "] identificare=" I[s]+0; for(k=2020;k<=2030;k++) if(k in Y) l=l " " k "=" C[s,k]+0; print l > "/dev/stderr" }
}
