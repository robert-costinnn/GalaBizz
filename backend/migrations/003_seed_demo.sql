-- =============================================================================
-- GalaBizz – 003: date SINTETICE pentru dezvoltare (PostgreSQL 16)
--
-- ⚠️  ATENȚIE: toate datele din acest script sunt FICTIVE. Nu reprezintă informații
--     economice reale și nu trebuie folosite în analize sau prezentări.
--     Sursa este marcată în `surse_date.este_sintetica = TRUE`.
--
-- Se rulează EXCLUSIV pe o bază de dezvoltare, după 001 și 002.
-- Generare deterministă (fără random()) -> același rezultat la fiecare rulare.
--
-- Volum generat:
--   * 9 județe, 24 localități, 20 secțiuni CAEN, 40 coduri CAEN, 5 stări firmă
--   * 1.000 firme fictive
--   * 5.000 înregistrări financiare (1.000 firme x 2021–2025)
--   * 720 indicatori locali (24 localități x primele 30 coduri CAEN)
-- =============================================================================

SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;

BEGIN;

-- -----------------------------------------------------------------------------
-- 0. Sursa sintetică + importurile
-- -----------------------------------------------------------------------------
INSERT INTO surse_date (denumire, url, descriere, este_sintetica, data_actualizare)
VALUES (
    'SINTETIC - generator demo GalaBizz',
    NULL,
    'Date generate determinist de 003_seed_demo.sql pentru dezvoltare. FICTIVE, fără valoare economică reală.',
    TRUE,
    TIMESTAMPTZ '2026-12-02 12:00:00+02'
)
ON CONFLICT (denumire) DO NOTHING;

INSERT INTO importuri (id_sursa, nume_fisier, data_import, status, nr_inregistrari,
                       nr_inregistrari_importate, nr_inregistrari_respinse, observatii)
SELECT s.id_sursa, v.nume_fisier, TIMESTAMPTZ '2026-12-02 12:00:00+02', 'finalizat',
       0, 0, 0, 'Import SIMULAT (date sintetice pentru dezvoltare).'
FROM surse_date s
CROSS JOIN (VALUES
    ('demo_sintetic_firme.csv'),
    ('demo_sintetic_financiar.csv'),
    ('demo_sintetic_indicatori.csv')
) AS v(nume_fisier)
WHERE s.denumire = 'SINTETIC - generator demo GalaBizz'
  AND NOT EXISTS (
      SELECT 1 FROM importuri i WHERE i.id_sursa = s.id_sursa AND i.nume_fisier = v.nume_fisier
  );

-- -----------------------------------------------------------------------------
-- 1. Nomenclatoare geografice
-- -----------------------------------------------------------------------------
INSERT INTO judete (cod_judet, denumire, regiune) VALUES
    ('GL', 'Galați',            'Sud-Est'),
    ('VN', 'Vrancea',           'Sud-Est'),
    ('BR', 'Brăila',            'Sud-Est'),
    ('BZ', 'Buzău',             'Sud-Est'),
    ('CT', 'Constanța',         'Sud-Est'),
    ('IS', 'Iași',              'Nord-Est'),
    ('BT', 'Botoșani',          'Nord-Est'),
    ('BC', 'Bacău',             'Nord-Est'),
    ('VS', 'Vaslui',            'Nord-Est')
ON CONFLICT (cod_judet) DO NOTHING;

INSERT INTO localitati (id_judet, denumire, populatie, latitudine, longitudine)
SELECT j.id_judet, v.denumire, v.populatie, v.lat, v.lon
FROM (VALUES
    ('GL', 'Galați',            217851, 45.435300::numeric, 28.008000::numeric),
    ('GL', 'Tecuci',             34804, 45.849700::numeric, 27.434200::numeric),
    ('GL', 'Târgu Bujor',         6299, 45.867800::numeric, 27.902200::numeric),
    ('GL', 'Berești',             2456, 46.097500::numeric, 27.881700::numeric),
    ('GL', 'Liești',              8991, 45.611400::numeric, 27.543600::numeric),
    ('GL', 'Pechea',              9827, 45.625300::numeric, 27.781900::numeric),
    ('GL', 'Matca',               11341, 45.848600::numeric, 27.535000::numeric),
    ('GL', 'Umbrărești',           6617, 45.708300::numeric, 27.625600::numeric),
    ('VN', 'Focșani',            79315, 45.696700::numeric, 27.185800::numeric),
    ('VN', 'Adjud',              19864, 46.100000::numeric, 27.183300::numeric),
    ('VN', 'Panciu',              7600, 45.900000::numeric, 27.083300::numeric),
    ('BR', 'Brăila',            180302, 45.269200::numeric, 27.957500::numeric),
    ('BR', 'Ianca',               9079, 45.133300::numeric, 27.450000::numeric),
    ('BR', 'Însurăței',           6144, 44.916700::numeric, 27.600000::numeric),
    ('BZ', 'Buzău',             103481, 45.150000::numeric, 26.833300::numeric),
    ('BZ', 'Râmnicu Sărat',      15663, 45.383300::numeric, 27.050000::numeric),
    ('BZ', 'Nehoiu',              9418, 45.416700::numeric, 26.300000::numeric),
    ('CT', 'Constanța',         283872, 44.173300::numeric, 28.638300::numeric),
    ('CT', 'Medgidia',           39780, 44.250000::numeric, 28.266700::numeric),
    ('IS', 'Iași',              290422, 47.158600::numeric, 27.601400::numeric),
    ('IS', 'Pașcani',            33309, 47.250000::numeric, 26.716700::numeric),
    ('BT', 'Botoșani',          106847, 47.750000::numeric, 26.666700::numeric),
    ('BC', 'Bacău',             144307, 46.566700::numeric, 26.916700::numeric),
    ('VS', 'Vaslui',             55107, 46.633300::numeric, 27.733300::numeric)
) AS v(cod_judet, denumire, populatie, lat, lon)
JOIN judete j ON j.cod_judet = v.cod_judet
ON CONFLICT (id_judet, denumire) DO NOTHING;

-- două localități fără populație și fără coordonate (sursă incompletă, caz real posibil)
UPDATE localitati SET populatie = NULL
WHERE denumire IN ('Umbrărești', 'Însurăței');
UPDATE localitati SET latitudine = NULL, longitudine = NULL
WHERE denumire = 'Berești';

-- -----------------------------------------------------------------------------
-- 2. CAEN: secțiuni + coduri
-- -----------------------------------------------------------------------------
INSERT INTO sectiuni_caen (cod_sectiune, denumire) VALUES
    ('A', 'Agricultură, silvicultură și pescuit'),
    ('B', 'Industria extractivă'),
    ('C', 'Industria prelucrătoare'),
    ('D', 'Producția și furnizarea de energie electrică și termică, gaze'),
    ('E', 'Distribuția apei, salubritate, gestionarea deșeurilor'),
    ('F', 'Construcții'),
    ('G', 'Comerț cu ridicata și cu amănuntul'),
    ('H', 'Transport și depozitare'),
    ('I', 'Hoteluri și restaurante'),
    ('J', 'Informații și comunicații'),
    ('K', 'Intermedieri financiare și asigurări'),
    ('L', 'Tranzacții imobiliare'),
    ('M', 'Activități profesionale, științifice și tehnice'),
    ('N', 'Activități de servicii administrative și activități de servicii suport'),
    ('O', 'Administrație publică și apărare'),
    ('P', 'Învățământ'),
    ('Q', 'Sănătate și asistență socială'),
    ('R', 'Artă, spectacole, activități recreative'),
    ('S', 'Alte activități de servicii'),
    ('T', 'Activități ale gospodăriilor private')
ON CONFLICT (cod_sectiune) DO NOTHING;

INSERT INTO coduri_caen (cod_caen, id_sectiune, descriere)
SELECT v.cod, s.id_sectiune, v.descriere
FROM (VALUES
    ('0111', 'A', 'Cultivarea cerealelor, plantelor leguminoase și a plantelor producătoare de semințe oleaginoase'),
    ('0141', 'A', 'Creșterea bovinelor de lapte'),
    ('0161', 'A', 'Activități de servicii anexe agriculturii'),
    ('1011', 'C', 'Prelucrarea și conservarea cărnii'),
    ('1013', 'C', 'Prelucrarea și conservarea cărnii de pasăre'),
    ('1071', 'C', 'Fabricarea pâinii; fabricarea prăjiturilor și a produselor proaspete de patiserie'),
    ('1089', 'C', 'Fabricarea altor produse alimentare'),
    ('1520', 'C', 'Fabricarea încălțămintei'),
    ('2229', 'C', 'Fabricarea altor produse din material plastic'),
    ('2511', 'C', 'Fabricarea de elemente de construcții metalice'),
    ('2562', 'C', 'Activități de tratare și acoperire a metalelor'),
    ('3100', 'C', 'Fabricarea de mobilă'),
    ('3230', 'C', 'Fabricarea de articole sportive'),
    ('4120', 'F', 'Lucrări de construcții de clădiri rezidențiale și nerezidențiale'),
    ('4211', 'F', 'Lucrări de construcții de drumuri și autostrăzi'),
    ('4322', 'F', 'Lucrări de instalații sanitare, de încălzire și de aer condiționat'),
    ('4332', 'F', 'Lucrări de tâmplărie și montaj de ferestre și uși'),
    ('4520', 'G', 'Întreținerea și repararea autovehiculelor'),
    ('4611', 'G', 'Intermedieri în comerțul cu materii prime agricole'),
    ('4690', 'G', 'Comerț cu ridicata nespecializat'),
    ('4711', 'G', 'Comerț cu amănuntul în magazine nespecializate cu vânzare predominantă de produse alimentare'),
    ('4771', 'G', 'Comerț cu amănuntul al articolelor de îmbrăcăminte'),
    ('4910', 'H', 'Transporturi interurbane de călători pe calea ferată'),
    ('4941', 'H', 'Transporturi rutiere de mărfuri'),
    ('5210', 'H', 'Depozitări'),
    ('5229', 'H', 'Alte activități anexe transporturilor'),
    ('5510', 'I', 'Hoteluri și alte facilități de cazare similare'),
    ('5610', 'I', 'Restaurante'),
    ('6201', 'J', 'Activități de realizare a softului la comandă'),
    ('6202', 'J', 'Activități de consultanță în tehnologia informației'),
    ('6311', 'J', 'Prelucrarea datelor, administrarea paginilor web și activități conexe'),
    ('6411', 'K', 'Activități ale băncii centrale'),
    ('6820', 'L', 'Închirierea și subînchirierea bunurilor imobiliare proprii'),
    ('7022', 'M', 'Activități de consultanță pentru afaceri și management'),
    ('7112', 'M', 'Activități de inginerie și consultanță tehnică'),
    ('7311', 'M', 'Activități ale agențiilor de publicitate'),
    ('7500', 'M', 'Activități veterinare'),
    ('8121', 'N', 'Activități generale de curățenie a clădirilor'),
    ('8610', 'Q', 'Activități de asistență spitalicească'),
    ('9602', 'S', 'Coafură și alte activități de înfrumusețare')
) AS v(cod, cod_sectiune, descriere)
JOIN sectiuni_caen s ON s.cod_sectiune = v.cod_sectiune
ON CONFLICT (cod_caen) DO NOTHING;

-- patru coduri cu secțiune necunoscută (id_sectiune NULL) – caz permis de schemă
INSERT INTO coduri_caen (cod_caen, id_sectiune, descriere)
VALUES
    ('9920', NULL, 'Activități de sprijin pentru alte activități de servicii (secțiune neconfirmată)'),
    ('8299', NULL, 'Alte activități de servicii suport pentru întreprinderi (secțiune neconfirmată)'),
    ('7490', NULL, 'Alte activități profesionale, științifice și tehnice (secțiune neconfirmată)'),
    ('4791', NULL, 'Comerț cu amănuntul prin intermediul caselor de comenzi sau prin internet (secțiune neconfirmată)')
ON CONFLICT (cod_caen) DO NOTHING;

-- -----------------------------------------------------------------------------
-- 3. Stări firmă
-- -----------------------------------------------------------------------------
INSERT INTO stari_firma (denumire) VALUES
    ('Activa'),
    ('Suspendata'),
    ('Inactiv'),
    ('Dizolvare'),
    ('Radiata')
ON CONFLICT (denumire) DO NOTHING;

-- -----------------------------------------------------------------------------
-- 4. 1.000 de firme fictive
--    CUI-urile sunt fictive (interval 9000001–9001000), prefixul SINTETIC e explicit.
-- -----------------------------------------------------------------------------
INSERT INTO firme (cui, denumire, id_localitate, cod_caen, id_stare, id_import,
                   data_creare, data_actualizare)
SELECT
    (9000000 + g)::text,
    'SINTETIC '
        || (ARRAY['ALFA','BETA','GAMA','DELTA','OMEGA','VERTEX','PRIMA','NORD','SUD','EST',
                  'VEST','CRISTAL','DUNAREA','MOLDOVA','CARPATI','LUMINA','SPERANTA','TITAN',
                  'ATLAS','FENIX'])[1 + (g % 20)]
        || ' '
        || (ARRAY['COM','SRL','SA','PFA','II'])[1 + (g % 5)]
        || ' ' || lpad(g::text, 4, '0'),
    CASE WHEN g % 19 = 0 THEN NULL
         ELSE locs[1 + (g * 7) % array_length(locs, 1)] END,
    CASE WHEN g % 23 = 0 THEN NULL
         ELSE caens[1 + (g * 17) % array_length(caens, 1)] END,
    CASE WHEN g % 37 = 0 THEN stari[4]          -- Dizolvare
         WHEN g % 29 = 0 THEN stari[5]          -- Radiata
         WHEN g % 17 = 0 THEN stari[2]          -- Suspendata
         WHEN g % 41 = 0 THEN stari[3]          -- Inactiv
         ELSE stari[1] END,                     -- Activa
    imp.id_import,
    TIMESTAMPTZ '2026-12-02 12:00:00+02',
    TIMESTAMPTZ '2026-12-02 12:00:00+02'
FROM generate_series(1, 1000) AS g
CROSS JOIN LATERAL (
    SELECT (SELECT array_agg(id_localitate ORDER BY id_localitate) FROM localitati) AS locs,
           (SELECT array_agg(cod_caen ORDER BY cod_caen) FROM coduri_caen) AS caens,
           (SELECT array_agg(id_stare ORDER BY id_stare) FROM stari_firma) AS stari
) arr
CROSS JOIN LATERAL (
    SELECT i.id_import
    FROM importuri i
    JOIN surse_date s ON s.id_sursa = i.id_sursa
    WHERE s.este_sintetica AND i.nume_fisier = 'demo_sintetic_firme.csv'
) imp;

-- -----------------------------------------------------------------------------
-- 5. 5.000 înregistrări financiare: fiecare firmă x 2021–2025
--    Include: profit negativ, cifră de afaceri 0, valori NULL, 0 salariați,
--    firme cu creștere și firme cu descreștere.
-- -----------------------------------------------------------------------------
INSERT INTO firma_financiar (id_firma, an_fiscal, cifra_afaceri, profit_net, nr_salariati, id_import)
SELECT
    p.id_firma,
    p.an_fiscal,
    v.cifra_afaceri,
    v.profit_net,
    v.nr_salariati,
    p.id_import
FROM (
    SELECT
        f.id_firma,
        an.an_fiscal,
        i.id_import,
        -- ciclul economic: 2 din 3 firme cresc, 1 din 3 scade
        CASE WHEN f.id_firma % 3 = 0 THEN -0.07 ELSE 0.09 END                       AS crestere,
        (50000 + (f.id_firma * 137) % 900000)::numeric                               AS baza
    FROM firme f
    CROSS JOIN generate_series(2021, 2025) AS an(an_fiscal)
    CROSS JOIN LATERAL (
        SELECT i.id_import
        FROM importuri i
        JOIN surse_date s ON s.id_sursa = i.id_sursa
        WHERE s.este_sintetica AND i.nume_fisier = 'demo_sintetic_financiar.csv'
    ) i
) p
CROSS JOIN LATERAL (
    SELECT
        CASE
            WHEN (p.id_firma + p.an_fiscal) % 29 = 0 THEN NULL::bigint          -- valoare lipsă
            WHEN (p.id_firma + p.an_fiscal) % 13 = 0 THEN 0::bigint             -- cifră de afaceri 0
            WHEN (p.id_firma + p.an_fiscal) % 19 = 0 THEN NULL::bigint          -- valoare lipsă
            ELSE greatest(
                     round(p.baza * power(1 + p.crestere, p.an_fiscal - 2021))::bigint, 0)
        END AS cifra_afaceri,
        CASE
            WHEN (p.id_firma + p.an_fiscal) % 31 = 0 THEN NULL::bigint          -- profit lipsă
            ELSE round(
                     p.baza
                     * power(1 + p.crestere, p.an_fiscal - 2021)
                     * CASE WHEN p.id_firma % 5 IN (0, 1) THEN -0.15 ELSE 0.08 END
                 )::bigint                                                          -- negativ = pierdere
        END AS profit_net,
        CASE
            WHEN (p.id_firma + p.an_fiscal) % 23 = 0 THEN NULL                   -- salariați lipsă
            WHEN p.id_firma % 10 = 0 THEN 0                                      -- firmă fără angajați
            ELSE (p.id_firma * 7 + p.an_fiscal) % 250
        END AS nr_salariati
) v;

-- -----------------------------------------------------------------------------
-- 6. 720 indicatori locali (24 localități x primele 30 coduri CAEN)
--    Situația CURENTĂ – fără perioadă (contractul nu definește încă una).
--    Formule PRELIMINARE, de confirmat cu Business Logic Developer.
-- -----------------------------------------------------------------------------
WITH combos AS (
    SELECT
        l.id_localitate,
        l.populatie,
        c.cod_caen,
        (SELECT count(*) FROM firme f
          WHERE f.id_localitate = l.id_localitate
            AND f.cod_caen = c.cod_caen) AS nr_firme
    FROM localitati l
    CROSS JOIN (SELECT cod_caen FROM coduri_caen ORDER BY cod_caen LIMIT 30) c
), calc AS (
    SELECT
        id_localitate,
        cod_caen,
        nr_firme,
        CASE
            WHEN populatie IS NULL OR populatie = 0 THEN NULL
            ELSE round(nr_firme::numeric * 1000 / populatie, 2)
        END AS firme_la_1000
    FROM combos
), stats AS (
    SELECT
        c.*,
        avg(firme_la_1000) OVER (PARTITION BY cod_caen) AS benchmark,
        max(firme_la_1000) OVER (PARTITION BY cod_caen) AS maxim_caen
    FROM calc c
)
INSERT INTO indicator_local (id_localitate, cod_caen, firme_la_1000_locuitori,
                             benchmark, gap, scor_oportunitate, id_import)
SELECT
    s.id_localitate,
    s.cod_caen,
    s.firme_la_1000,
    round(s.benchmark, 2),
    CASE WHEN s.firme_la_1000 IS NULL OR s.benchmark IS NULL THEN NULL
         ELSE round(s.firme_la_1000 - s.benchmark, 2) END,
    CASE WHEN s.firme_la_1000 IS NULL OR s.maxim_caen IS NULL OR s.maxim_caen = 0 THEN NULL
         ELSE round(100::numeric * s.firme_la_1000 / s.maxim_caen, 2) END,
    imp.id_import
FROM stats s
CROSS JOIN LATERAL (
    SELECT i.id_import
    FROM importuri i
    JOIN surse_date sr ON sr.id_sursa = i.id_sursa
    WHERE sr.este_sintetica AND i.nume_fisier = 'demo_sintetic_indicatori.csv'
) imp
ON CONFLICT (id_localitate, cod_caen) DO NOTHING;

-- -----------------------------------------------------------------------------
-- 7. Actualizarea contoarelor de import (valorile reale inserate)
-- -----------------------------------------------------------------------------
UPDATE importuri i
SET nr_inregistrari = c.n,
    nr_inregistrari_importate = c.n,
    nr_inregistrari_respinse = 0
FROM (
    SELECT 'demo_sintetic_firme.csv'      AS nume_fisier, (SELECT count(*) FROM firme)           AS n
    UNION ALL
    SELECT 'demo_sintetic_financiar.csv',        (SELECT count(*) FROM firma_financiar)
    UNION ALL
    SELECT 'demo_sintetic_indicatori.csv',       (SELECT count(*) FROM indicator_local)
) c
WHERE i.nume_fisier = c.nume_fisier;

COMMIT;

-- =============================================================================
-- 8. Verificare rapidă (rulează după COMMIT, doar citire)
-- =============================================================================
\echo '--- Volume ---'
SELECT 'judete'           AS tabel, count(*) FROM judete
UNION ALL SELECT 'localitati',        count(*) FROM localitati
UNION ALL SELECT 'sectiuni_caen',     count(*) FROM sectiuni_caen
UNION ALL SELECT 'coduri_caen',       count(*) FROM coduri_caen
UNION ALL SELECT 'stari_firma',       count(*) FROM stari_firma
UNION ALL SELECT 'surse_date',        count(*) FROM surse_date
UNION ALL SELECT 'importuri',         count(*) FROM importuri
UNION ALL SELECT 'firme',             count(*) FROM firme
UNION ALL SELECT 'firma_financiar',   count(*) FROM firma_financiar
UNION ALL SELECT 'indicator_local',   count(*) FROM indicator_local
ORDER BY 1;

\echo '--- Distribuție financiară (2021-2025) ---'
SELECT min(an_fiscal) AS primul_an, max(an_fiscal) AS ultimul_an,
       count(*) FILTER (WHERE profit_net < 0)   AS in_pierdere,
       count(*) FILTER (WHERE profit_net > 0)   AS profitabile,
       count(*) FILTER (WHERE profit_net = 0)   AS profit_zero,
       count(*) FILTER (WHERE profit_net IS NULL) AS profit_lipsa,
       count(*) FILTER (WHERE cifra_afaceri = 0) AS ca_zero,
       count(*) FILTER (WHERE cifra_afaceri IS NULL) AS ca_lipsa,
       count(*) FILTER (WHERE nr_salariati = 0)  AS fara_salariati,
       count(*) FILTER (WHERE nr_salariati IS NULL) AS salariati_lipsa
FROM firma_financiar;

\echo '--- Firme fără date complete ---'
SELECT count(*) FILTER (WHERE id_localitate IS NULL) AS fara_localitate,
       count(*) FILTER (WHERE cod_caen IS NULL)      AS fara_caen
FROM firme;
