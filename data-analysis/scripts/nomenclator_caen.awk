# nomenclator_caen.awk  (etapa E2, rol A)
# Nomenclatorul CAEN Rev.2 + Rev.3 (diviziuni și clase), cu marcajul schimbării între versiuni.
#
# Surse (oficiale; descărcate pe 16.12.2026, detalii și SHA-256 în surse.md):
#   1. CAEN Rev.2 = Ordinul INS 337/2007 (MO 293/03.05.2007), textul de pe ANAF:
#      https://static.anaf.ro/static/10/Anaf/AsistentaContribuabili_r/CAEN2008.htm
#      convertit în text UTF-8 cu Word (PowerShell):
#        $w=New-Object -ComObject Word.Application; $d=$w.Documents.Open("<cale>\CAEN2008.htm",$false,$true)
#        $d.SaveAs2([ref]"<cale>\rev2.txt",[ref]2,[ref]$false,[ref]"",[ref]$false,[ref]"",[ref]$false,[ref]$false,[ref]$false,[ref]$false,[ref]$false,[ref]65001); $w.Quit()
#   2. CAEN Rev.3 = Ordinul INS 377/2024 (MO 385/25.04.2024), structura completă publicată de ONRC:
#      https://onrc.ro/documente/caen/CAEN_Rev.3_structura_completa.pdf  ->  pdftotext -raw -enc UTF-8 (vine cu Git)
#   3. Corespondența CAEN Rev.2 -> Rev.3 a INS (https://insse.ro/cms/files/CAEN/Corespondenta-CAEN-Rev.2-CAEN-Rev.3.pdf);
#      insse.ro respinge descărcarea automată, deci textul e luat din copia publicată de BNR, cu același conținut (29 de pagini):
#      https://raportari.bnr.ro/uploads/editor/1917861079.pdf  ->  pdftotext -raw -enc UTF-8
#
# Rulare (din data-analysis/, în Git Bash; fișierele în ordinea de mai sus):
#   LC_ALL=C.UTF-8 gawk -f scripts/nomenclator_caen.awk rev2.txt rev3.txt corespondenta.txt > date/output/caen_nomenclator_v1.csv
#
# Reguli:
#   - doar diviziunile (2 cifre) și clasele (4 cifre); grupele nu intră. Codurile sunt text („01”, „0111”)
#   - denumirile rămân ca în sursă (inclusiv greșelile de tipar), doar ş ţ (sedilă) -> ș ț și „n.c. a” -> „n.c.a.”
#   - Rev.2: la diviziunea 77 sursa nu are codul scris (rândul cu denumirea vine imediat după SECȚIUNEA N)
#   - corespondența: „R2 R3 obs” = pereche; „R3 obs” = altă clasă Rev.3 pentru același R2; un cod Rev.2 singur pe rând
#     ține de o celulă Rev.3 unită: toate codurile Rev.2 singure din bloc trec în clasa Rev.3 a blocului
#   - schimbare_rev2_rev3 (aceeași valoare pe rândul Rev.2 și pe cel Rev.3 al codului):
#       identic   clasa: trece întreagă în aceeași clasă și nimic altceva nu intră în ea; diviziunea: nicio clasă nu
#                 intră sau iese din ea
#       partial   clasa: același cod, dar o parte pleacă în alte clase sau primește părți din alte clase;
#                 diviziunea: unele clase se mută din/în altă diviziune
#       alt_sens  clasa există în ambele versiuni, dar Rev.2 nu trece deloc în clasa Rev.3 cu același cod
#       doar_rev2 / doar_rev3   codul există într-o singură versiune
#   - scriptul se oprește dacă numărul de diviziuni/clase nu e cel oficial (Rev.2: 88/615, Rev.3: 87/651)
#     sau dacă un cod din corespondență lipsește din structuri
function trim(s){ gsub(/^ +| +$/,"",s); gsub(/ +/," ",s); return s }
function vir(s){ gsub(/Ş/,"Ș",s); gsub(/ş/,"ș",s); gsub(/Ţ/,"Ț",s); gsub(/ţ/,"ț",s); gsub(/n\.c\. a\.?/,"n.c.a.",s); sub(/n\.c\.a$/,"n.c.a.",s); return s }
function q(s){ if(s ~ /[",]/){ gsub(/"/,"\"\"",s); s="\"" s "\"" } return s }
function col1(s){ sub(/ {2,}[0-9]{4}\*?( .*)?$/,"",s); return s }
function flush(){ if(k!=""){ N[v,k]=vir(trim(N[v,k])); ord[v,++n[v]]=k } k="" }
function emit(a,b,o){ P2[a]++; P3[b]++; if(a==b && trim(o)=="=") EQ[a]=1; if(a==b) SAME[a]=1; if(substr(a,1,2)!=substr(b,1,2)){ X[substr(a,1,2)]=1; X[substr(b,1,2)]=1 } np++ }
function closeprev(){ if(r2!="" && r3!="") emit(r2,r3,obs); r3="" }
function flushblock(  i){ if(blk && br3!=""){ for(i=1;i<=nb;i++) emit(B[i],br3,bobs) } else if(blk) for(i=1;i<=nb;i++){ print "corespondență fără Rev.3: " B[i] > "/dev/stderr"; bad=1 } nb=0; blk=0; br3=""; inb=0 }
BEGIN{ OFS="," }
FNR==1{ flush(); v=(ARGIND==1)?"Rev.2":(ARGIND==2)?"Rev.3":"cor"; sec=""; k="" }
{ sub(/\r$/,""); gsub(/\f/,"") }

# ---------- 1. Rev.2 (text Word, coloane fixe) ----------
ARGIND==1 && FNR<640 { next }
ARGIND==1 && /^ *SEC[ŢȚ]IUNEA [A-U] - / { flush(); match($0,/IUNEA [A-U]/); sec=substr($0,RSTART+6,1); dupaSec=1; next }
ARGIND==1 && /n\.c\.a\.: neclasificate|Div +Grup|CAEN Rev|Rev\. 1|^ *_+ *$|Clasificarea activit|^ *din *$/ { flush(); next }
ARGIND==1 && /^ *$/ { if(k!="" && L[v,k]=="diviziune") flush(); next }
ARGIND==1 && dupaSec && sec=="N" && /^ {20,}Activit.*nchiriere .i leasing *$/ { flush(); k="77"; L[v,k]="diviziune"; S[v,k]=sec; N[v,k]=$0; dupaSec=0; next }
ARGIND==1 { dupaSec=0 }
ARGIND==1 && /^ {0,3}[0-9][0-9] {2,}[^ ]/ { flush(); match($0,/[0-9][0-9]/); k=substr($0,RSTART,2); L[v,k]="diviziune"; S[v,k]=sec; N[v,k]=substr($0,RSTART+2); next }
ARGIND==1 && /^ +[0-9][0-9][0-9] {2,}[^ ]/ { flush(); next }
ARGIND==1 && /^ {8,20}[0-9][0-9][0-9][0-9] +[^ 0-9]/ { flush(); match($0,/[0-9][0-9][0-9][0-9]/); k=substr($0,RSTART,4); L[v,k]="clasa"; S[v,k]=sec; N[v,k]=col1(substr($0,RSTART+4)); next }
ARGIND==1 && /^ {50,}[0-9]{4}\*?[ 0-9*]*$/ { next }
ARGIND==1 && /^ {16,}[^ 0-9]/ { if(k!=""){ N[v,k]=N[v,k] " " col1($0) } next }
ARGIND==1 { next }

# ---------- 2. Rev.3 (pdftotext -raw: rândul începe cu codul) ----------
ARGIND==2 { t=trim($0) }
ARGIND==2 && t=="" { next }
ARGIND==2 && t ~ /Clasificarea activit.*CAEN Rev|^Diviziune|^Grup.$|^Clas.$|n\.c\.a\. *: *neclasificate|^CAEN Rev\.3$/ { next }
ARGIND==2 && t ~ /SEC[ŢȚ]IUNEA [A-Z] *[-–]/ { flush(); match(t,/IUNEA [A-Z]/); sec=substr(t,RSTART+6,1); grp=1; next }
ARGIND==2 && t ~ /^[0-9][0-9]( [^0-9].*)?$/ && length(t)>2 { flush(); k=substr(t,1,2); L[v,k]="diviziune"; S[v,k]=sec; N[v,k]=substr(t,3); grp=0; next }
ARGIND==2 && t ~ /^[0-9]+$/ && length(t)<=2 { next }
ARGIND==2 && t ~ /^[0-9][0-9][0-9]( |$)/ { flush(); grp=1; next }
ARGIND==2 && t ~ /^[0-9][0-9][0-9][0-9]( |$)/ { flush(); k=substr(t,1,4); L[v,k]="clasa"; S[v,k]=sec; N[v,k]=substr(t,5); grp=0; next }
ARGIND==2 && t ~ /^[0-9]/ { print "Rev.3, cod necunoscut la rândul " FNR ": " t > "/dev/stderr"; bad=1; next }
ARGIND==2 { if(k!="") N[v,k]=N[v,k] " " t; next }

# ---------- 3. Corespondența Rev.2 -> Rev.3 ----------
ARGIND==3 && /^[0-9][0-9][0-9][0-9] [0-9][0-9][0-9][0-9]( |$)/ { closeprev(); flushblock(); r2=$1; r3=$2; obs=$0; sub(/^[0-9]+ [0-9]+ */,"",obs); next }
ARGIND==3 && /^[0-9][0-9][0-9][0-9] *$/ { closeprev(); r2=""; B[++nb]=$1; blk=1; next }
ARGIND==3 && /^[0-9][0-9][0-9][0-9] / { if(blk){ if(br3!="") flushblock(); br3=$1; bobs=$0; sub(/^[0-9]+ */,"",bobs); inb=1; next }
                                         closeprev(); r3=$1; obs=$0; sub(/^[0-9]+ */,"",obs); next }
ARGIND==3 { if(inb) bobs=bobs " " $0; else if(r3!="") obs=obs " " $0 }

END{
  closeprev(); flushblock()
  for(x in L){ split(x,p,SUBSEP); cnt[p[1] " " L[x]]++ }
  if(cnt["Rev.2 diviziune"]!=88 || cnt["Rev.2 clasa"]!=615 || cnt["Rev.3 diviziune"]!=87 || cnt["Rev.3 clasa"]!=651){
    print "număr neașteptat: Rev.2 " cnt["Rev.2 diviziune"] "/" cnt["Rev.2 clasa"] ", Rev.3 " cnt["Rev.3 diviziune"] "/" cnt["Rev.3 clasa"] > "/dev/stderr"; bad=1 }
  for(c in P2) if(!(("Rev.2",c) in L)){ print "cod Rev.2 din corespondență lipsă din structură: " c > "/dev/stderr"; bad=1 }
  for(c in P3) if(!(("Rev.3",c) in L)){ print "cod Rev.3 din corespondență lipsă din structură: " c > "/dev/stderr"; bad=1 }
  if(bad) exit 1
  print "versiune,nivel,cod,denumire,sectiune,sursa,schimbare_rev2_rev3"
  src["Rev.2"]="Ordin INS 337/2007 (MO 293/2007)"; src["Rev.3"]="Ordin INS 377/2024 (MO 385/2024)"
  for(vi=1;vi<=2;vi++){ vv="Rev." (vi+1); for(i=1;i<=n[vv];i++){ c=ord[vv,i]; o=(vv=="Rev.2")?"Rev.3":"Rev.2"
      if(!((o,c) in L)) ch=(vv=="Rev.2")?"doar_rev2":"doar_rev3"
      else if(L[vv,c]=="diviziune") ch=(c in X)?"partial":"identic"
      else if(!(c in SAME)) ch="alt_sens"
      else ch=((c in EQ) && P2[c]==1 && P3[c]==1)?"identic":"partial"
      print vv, L[vv,c], c, q(N[vv,c]), S[vv,c], q(src[vv]), ch } }
  print "rânduri corespondență: " np > "/dev/stderr"
}
