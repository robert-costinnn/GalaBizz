-- =============================================================================
-- GalaBizz – 002: view-uri de citire (PostgreSQL 16)
--
-- Reguli aplicate:
--   * fiecare view păstrează anul fiscal -> statisticile pe ani diferiți nu se amestecă;
--   * numărarea firmelor folosește COUNT(DISTINCT id_firma) -> fără dubluri la join-uri;
--   * împărțirea la zero este tratată cu NULLIF(..., 0) -> rezultatul este NULL, nu eroare;
--   * valorile NULL rămân NULL (nu sunt înlocuite cu 0);
--   * marja netă este expusă explicit în AMBELE unități, pentru a elimina ambiguitatea
--     semnalată în docs/mapare-date.md (R10): _fractie (0.045) și _procent (4.50 = 4,5%).
--
-- Formulele de clasament și de scor sunt PRELIMINARE și se confirmă cu Business Logic Developer.
-- =============================================================================

SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;

BEGIN;

-- -----------------------------------------------------------------------------
-- 1. vw_situatie_financiara – o linie per firmă și an fiscal
-- -----------------------------------------------------------------------------
CREATE VIEW vw_situatie_financiara AS
SELECT
    f.id_firma,
    f.cui,
    f.denumire                                   AS firma,
    f.cod_caen,
    cc.descriere                                 AS caen_descriere,
    sc.cod_sectiune                              AS caen_sectiune,
    sc.denumire                                  AS caen_sectiune_denumire,
    l.id_localitate,
    l.denumire                                   AS localitate,
    j.cod_judet,
    j.denumire                                   AS judet,
    j.regiune,
    st.denumire                                  AS stare,
    ff.an_fiscal,
    ff.cifra_afaceri,
    ff.profit_net,
    ff.nr_salariati,
    -- marja netă: NULL dacă lipsește cifra de afaceri, este 0 sau lipsește profitul
    CASE
        WHEN ff.cifra_afaceri IS NULL OR ff.profit_net IS NULL OR ff.cifra_afaceri = 0 THEN NULL
        ELSE round(ff.profit_net::numeric / ff.cifra_afaceri::numeric, 4)
    END                                          AS marja_net_fractie,
    CASE
        WHEN ff.cifra_afaceri IS NULL OR ff.profit_net IS NULL OR ff.cifra_afaceri = 0 THEN NULL
        ELSE round(100::numeric * ff.profit_net::numeric / ff.cifra_afaceri::numeric, 2)
    END                                          AS marja_net_procent,
    (ff.cifra_afaceri = 0)                       AS are_cifra_afaceri_zero,
    (ff.profit_net < 0)                          AS este_in_pierdere,
    (ff.profit_net IS NULL)                      AS profit_lipsa,
    (ff.cifra_afaceri IS NULL)                   AS cifra_afaceri_lipsa,
    (ff.nr_salariati = 0)                        AS fara_salariati
FROM firma_financiar ff
JOIN firme f            ON f.id_firma = ff.id_firma
LEFT JOIN localitati l  ON l.id_localitate = f.id_localitate
LEFT JOIN judete j      ON j.id_judet = l.id_judet
LEFT JOIN coduri_caen cc ON cc.cod_caen = f.cod_caen
LEFT JOIN sectiuni_caen sc ON sc.id_sectiune = cc.id_sectiune
LEFT JOIN stari_firma st ON st.id_stare = f.id_stare;

COMMENT ON VIEW vw_situatie_financiara IS
    'Situația financiară per firmă și an fiscal. marja_net_fractie = profit/cifră (0.045); marja_net_procent = 4.50 (=4,5%).';
COMMENT ON COLUMN vw_situatie_financiara.marja_net_procent IS
    'Marja netă în PROCENTE (4.50 înseamnă 4,5%). NULL dacă cifra de afaceri este NULL sau 0.';
COMMENT ON COLUMN vw_situatie_financiara.marja_net_fractie IS
    'Marja netă ca FRACȚIE (0.0450 înseamnă 4,5%). NULL dacă cifra de afaceri este NULL sau 0.';

-- -----------------------------------------------------------------------------
-- 2. vw_indicatori_financiari – derivate per firmă și an fiscal
-- -----------------------------------------------------------------------------
CREATE VIEW vw_indicatori_financiari AS
SELECT
    f.id_firma,
    f.cui,
    f.denumire AS firma,
    ff.an_fiscal,
    ff.cifra_afaceri,
    ff.profit_net,
    ff.nr_salariati,
    CASE
        WHEN ff.cifra_afaceri IS NULL OR ff.profit_net IS NULL OR ff.cifra_afaceri = 0 THEN NULL
        ELSE round(100::numeric * ff.profit_net / ff.cifra_afaceri, 2)
    END AS marja_net_procent,
    CASE
        WHEN ff.cifra_afaceri IS NULL OR ff.nr_salariati IS NULL OR ff.nr_salariati = 0 THEN NULL
        ELSE round(ff.cifra_afaceri::numeric / ff.nr_salariati, 2)
    END AS cifra_afaceri_per_salariat,
    CASE
        WHEN ff.profit_net IS NULL OR ff.nr_salariati IS NULL OR ff.nr_salariati = 0 THEN NULL
        ELSE round(ff.profit_net::numeric / ff.nr_salariati, 2)
    END AS profit_per_salariat,
    CASE
        WHEN ff.profit_net IS NULL OR ff.cifra_afaceri IS NULL OR ff.cifra_afaceri = 0 THEN NULL
        WHEN ff.profit_net < 0 THEN TRUE
        ELSE FALSE
    END AS este_in_pierdere,
    -- variația față de anul fiscal anterior al aceleiași firme (doar dacă ambele valori există)
    CASE
        WHEN ff.cifra_afaceri IS NULL THEN NULL
        ELSE ff.cifra_afaceri
             - lag(ff.cifra_afaceri) OVER (PARTITION BY ff.id_firma ORDER BY ff.an_fiscal)
    END AS variatie_cifra_afaceri_fata_de_anul_precedent,
    CASE
        WHEN ff.cifra_afaceri IS NULL OR ff.profit_net IS NULL THEN NULL
        ELSE lag(ff.cifra_afaceri) OVER (PARTITION BY ff.id_firma ORDER BY ff.an_fiscal)
    END AS cifra_afaceri_an_precedent,
    CASE
        WHEN ff.profit_net IS NULL THEN NULL
        ELSE ff.profit_net
             - lag(ff.profit_net) OVER (PARTITION BY ff.id_firma ORDER BY ff.an_fiscal)
    END AS variatie_profit_net_fata_de_anul_precedent
FROM firma_financiar ff
JOIN firme f ON f.id_firma = ff.id_firma;

COMMENT ON VIEW vw_indicatori_financiari IS
    'Indicatori derivați per firmă și an fiscal. Valorile imposibile (împărțire la 0, date lipsă) sunt NULL, nu 0.';
COMMENT ON COLUMN vw_indicatori_financiari.marja_net_procent IS
    'Marja netă în PROCENTE (4.50 = 4,5%).';

-- -----------------------------------------------------------------------------
-- 3. vw_clasament_firme – clasamente per an fiscal
--    O singură linie per (firmă, an) -> firmele nu sunt numărate de două ori.
-- -----------------------------------------------------------------------------
CREATE VIEW vw_clasament_firme AS
SELECT
    t.an_fiscal,
    t.id_firma,
    t.cui,
    t.firma,
    t.localitate,
    t.judet,
    t.cod_caen,
    t.cifra_afaceri,
    t.profit_net,
    t.nr_salariati,
    t.marja_net_procent,
    CASE
        WHEN t.cifra_afaceri IS NULL THEN NULL
        ELSE rank() OVER (PARTITION BY t.an_fiscal
                          ORDER BY t.cifra_afaceri DESC NULLS LAST)
    END AS loc_cifra_afaceri,
    CASE
        WHEN t.profit_net IS NULL THEN NULL
        ELSE rank() OVER (PARTITION BY t.an_fiscal
                          ORDER BY t.profit_net DESC NULLS LAST)
    END AS loc_profit_net,
    CASE
        WHEN t.marja_net_procent IS NULL THEN NULL
        ELSE rank() OVER (PARTITION BY t.an_fiscal
                          ORDER BY t.marja_net_procent DESC NULLS LAST)
    END AS loc_marja_net
FROM (
    SELECT
        ff.an_fiscal,
        f.id_firma,
        f.cui,
        f.denumire AS firma,
        l.denumire AS localitate,
        j.cod_judet AS judet,
        f.cod_caen,
        ff.cifra_afaceri,
        ff.profit_net,
        ff.nr_salariati,
        CASE
            WHEN ff.cifra_afaceri IS NULL OR ff.profit_net IS NULL OR ff.cifra_afaceri = 0 THEN NULL
            ELSE round(100::numeric * ff.profit_net / ff.cifra_afaceri, 2)
        END AS marja_net_procent
    FROM firma_financiar ff
    JOIN firme f           ON f.id_firma = ff.id_firma
    LEFT JOIN localitati l ON l.id_localitate = f.id_localitate
    LEFT JOIN judete j     ON j.id_judet = l.id_judet
) t;

COMMENT ON VIEW vw_clasament_firme IS
    'Clasamente per an fiscal (cifră de afaceri, profit net, marjă netă). Criteriile sunt preliminare.';

-- -----------------------------------------------------------------------------
-- 4. vw_statistici_localitati – agregare per localitate și an fiscal
-- -----------------------------------------------------------------------------
CREATE VIEW vw_statistici_localitati AS
SELECT
    l.id_localitate,
    l.denumire                         AS localitate,
    j.cod_judet,
    j.denumire                         AS judet,
    ff.an_fiscal,
    count(DISTINCT f.id_firma)         AS nr_firme,
    count(DISTINCT f.id_firma) FILTER (WHERE ff.profit_net > 0)  AS nr_firme_profitabile,
    count(DISTINCT f.id_firma) FILTER (WHERE ff.profit_net < 0)  AS nr_firme_in_pierdere,
    count(DISTINCT f.id_firma) FILTER (WHERE ff.nr_salariati = 0) AS nr_firme_fara_salariati,
    count(DISTINCT f.cod_caen)         AS nr_coduri_caen,
    sum(ff.cifra_afaceri)              AS total_cifra_afaceri,
    sum(ff.profit_net)                 AS total_profit_net,
    sum(ff.nr_salariati)               AS total_salariati,
    CASE WHEN count(ff.cifra_afaceri) = 0 THEN NULL
         ELSE round(avg(ff.cifra_afaceri), 2) END            AS cifra_afaceri_medie,
    CASE WHEN count(ff.profit_net) = 0 THEN NULL
         ELSE round(avg(ff.profit_net), 2) END               AS profit_net_mediu,
    CASE WHEN sum(ff.cifra_afaceri) IS NULL OR sum(ff.cifra_afaceri) = 0 THEN NULL
         ELSE round(100::numeric * sum(ff.profit_net) / sum(ff.cifra_afaceri), 2) END
                                                             AS marja_net_procent_totala
FROM firma_financiar ff
JOIN firme f            ON f.id_firma = ff.id_firma
JOIN localitati l       ON l.id_localitate = f.id_localitate
JOIN judete j           ON j.id_judet = l.id_judet
GROUP BY l.id_localitate, l.denumire, j.cod_judet, j.denumire, ff.an_fiscal;

COMMENT ON VIEW vw_statistici_localitati IS
    'Statistici per localitate și an fiscal. Include doar firmele care au date financiare pentru anul respectiv.';

-- -----------------------------------------------------------------------------
-- 5. vw_statistici_caen – agregare per cod CAEN și an fiscal
-- -----------------------------------------------------------------------------
CREATE VIEW vw_statistici_caen AS
SELECT
    f.cod_caen,
    cc.descriere                        AS caen_descriere,
    sc.cod_sectiune                     AS caen_sectiune,
    sc.denumire                         AS caen_sectiune_denumire,
    ff.an_fiscal,
    count(DISTINCT f.id_firma)          AS nr_firme,
    count(DISTINCT f.id_firma) FILTER (WHERE ff.profit_net > 0)   AS nr_firme_profitabile,
    count(DISTINCT f.id_firma) FILTER (WHERE ff.profit_net < 0)   AS nr_firme_in_pierdere,
    count(DISTINCT f.id_localitate)     AS nr_localitati,
    sum(ff.cifra_afaceri)               AS total_cifra_afaceri,
    sum(ff.profit_net)                  AS total_profit_net,
    sum(ff.nr_salariati)                AS total_salariati,
    CASE WHEN count(ff.cifra_afaceri) = 0 THEN NULL
         ELSE round(avg(ff.cifra_afaceri), 2) END             AS cifra_afaceri_medie,
    CASE WHEN count(ff.profit_net) = 0 THEN NULL
         ELSE round(avg(ff.profit_net), 2) END                AS profit_net_mediu,
    CASE WHEN sum(ff.cifra_afaceri) IS NULL OR sum(ff.cifra_afaceri) = 0 THEN NULL
         ELSE round(100::numeric * sum(ff.profit_net) / sum(ff.cifra_afaceri), 2) END
                                                              AS marja_net_procent_totala
FROM firma_financiar ff
JOIN firme f             ON f.id_firma = ff.id_firma
LEFT JOIN coduri_caen cc ON cc.cod_caen = f.cod_caen
LEFT JOIN sectiuni_caen sc ON sc.id_sectiune = cc.id_sectiune
GROUP BY f.cod_caen, cc.descriere, sc.cod_sectiune, sc.denumire, ff.an_fiscal;

COMMENT ON VIEW vw_statistici_caen IS
    'Statistici per cod CAEN și an fiscal. Include doar firmele cu date financiare pentru anul respectiv.';

COMMIT;
