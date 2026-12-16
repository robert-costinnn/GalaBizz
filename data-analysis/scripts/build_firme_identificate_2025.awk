# build_firme_identificate_2025.awk
# Leagă bilanțurile MF 2025 de datele de identificare ale plătitorilor (nume, județ, localitate, stare).
#
# Căile de mai jos sunt relative la data-analysis/.
#
# Intrări (în ordinea asta pe linia de comandă):
#   1-4. date/raw/2025/web_bl_bs_sl_an2025.txt, web_instit_de_credit_an2025.txt,
#        web_ir_an2025.txt, web_uu_an2025.txt     (separator ",", primul rând = header)
#   5+.  date_identificare_platitori_2026_a_*.txt, date_identificare_platitori_2026_b_*.txt
#        (separator "^"; câmpuri folosite: 1 = COD_FISCAL, 2 = DENUMIRE, 6 = LOCALITATE,
#         22 = STARE, 23 = JUDET). Fiecare fișier de identificare trebuie să aibă un rând de header,
#         pentru că regula FNR==1 sare peste primul rând din FIECARE fișier.
#
# Ieșiri (în directorul curent, fără header):
#   f_raw.csv  firme (uu, bl_bs_sl, ir): sursa, cui, denumire, judet, localitate, stare, caen, I1..I20
#   b_raw.csv  bănci: cui, denumire, judet, localitate, stare, caen, I1..I23
#   core.csv   sursa, cui, denumire, judet, localitate, stare, caen, cifra_afaceri, rezultat_net, salariati
#              (firme: CA = I13, rezultat = I18 - I19, salariați = I20; bănci: CA = I23, rezultat = I22)
#   La final scrie pe stdout: rânduri, CUI duplicate, firme fără nume, dubluri în identificare.
#
# Rulare (din folderul cu fișierele):
#   awk -f build_firme_identificate_2025.awk web_bl_bs_sl_an2025.txt web_instit_de_credit_an2025.txt \
#       web_ir_an2025.txt web_uu_an2025.txt date_identificare_platitori_2026_a_*.txt date_identificare_platitori_2026_b_*.txt
#
# Livrabilele derivate (date/staging/mf__firme_identificate__2025__v1_parte1..4.csv,
# mf__banci_identificate__2025__v1.csv) au fost obținute din f_raw.csv / b_raw.csv, cu header adăugat
# și împărțite în 4 părți. Verificat pe 02.12.2026: 918.334 rânduri, valorile I1..I20 identice cu sursele brute.
#
# Limitări cunoscute (de rezolvat în parserul Python / în E2):
#   - în core.csv, un I18/I19 lipsă devine 0 (awk tratează câmpul gol ca 0), deci null-ul se pierde;
#   - CAEN e completat la 4 cifre cu sprintf("%04d"), dar nu se marchează versiunea (Rev.2 vs Rev.3);
#   - denumirile și localitățile vin din fișierul de identificare cu diacritice cu sedilă (Ş, Ţ);
#   - la CUI duplicate în identificare, se păstrează rândul cu STARE = INREGISTRAT.
#
# Logica de mai jos este cea originală (primită de la echipă, din folderul local Date-MF-2025), nemodificată.

function q(s){gsub(/^ +| +$/,"",s); if(s~/[",]/){gsub(/"/,"\"\"",s);s="\"" s "\""} return s}
BEGIN{OFS=","}
FNR==1{fi++; src=FILENAME; sub(/.*\//,"",src); sub(/_an2025.txt/,"",src); sub(/^web_/,"",src); next}
{sub(/\r$/,"")}
fi<=4{ split($0,a,","); k=a[1]; if(k in s)dup[k]++; n++; ord[n]=k; s[n]=src; row[n]=$0; has[k]=1; next }
{ m=split($0,b,"^"); if(m<23)next; k=b[1]; if(k in has){ if(!(k in nm)||b[22]=="INREGISTRAT"){ if(k in nm)dd++; nm[k]=q(b[2]);loc[k]=q(b[6]);jud[k]=q(b[23]);st[k]=q(b[22])} } }
END{ for(i=1;i<=n;i++){ k=ord[i]; cnt[k]++; split(row[i],a,","); caen=sprintf("%04d",a[2]);
 if(s[i]=="instit_de_credit"){t="";for(j=3;j<=25;j++)t=t OFS a[j]; print k,nm[k],jud[k],loc[k],st[k],caen t > "b_raw.csv"; print s[i],k,nm[k],jud[k],loc[k],st[k],caen,a[25],a[24],"" > "core.csv"}
 else{t="";for(j=3;j<=22;j++)t=t OFS a[j]; print s[i],k,nm[k],jud[k],loc[k],st[k],caen t > "f_raw.csv"; r=a[20]-a[21]; print s[i],k,nm[k],jud[k],loc[k],st[k],caen,a[15],r,a[22] > "core.csv"}
 if(!(k in nm))miss++; }
 for(k in cnt)if(cnt[k]>1)d++; print "rows",n,"dupCUI",d+0,"fara nume",miss+0,"id dubluri",dd+0 }
