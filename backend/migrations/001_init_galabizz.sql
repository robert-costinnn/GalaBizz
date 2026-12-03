-- =============================================================================
-- GalaBizz – 001: schema inițială (PostgreSQL 16)
-- Autor: Gorgan Andrei (Backend Team Lead / Database Developer), branch backend-database
--
-- Domeniu: firme din Galați, valori financiare anuale, indicatori de oportunitate.
-- Contract de date: docs/mapare-date.md (blocurile `firma` și `indicator_local`).
--
-- Principii:
--   * sume în RON, valori întregi -> BIGINT (nu există valori lipsă înlocuite cu 0);
--   * CUI și codurile CAEN rămân TEXT (codurile au zero la început);
--   * identificatori numerici cu GENERATED ALWAYS AS IDENTITY;
--   * fără DROP / TRUNCATE; rularea pe o bază care conține deja aceste obiecte va eșua.
-- =============================================================================

SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;

BEGIN;

-- -----------------------------------------------------------------------------
-- 1. Nomenclatoare geografice
-- -----------------------------------------------------------------------------
CREATE TABLE judete (
    id_judet  BIGINT      GENERATED ALWAYS AS IDENTITY,
    cod_judet VARCHAR(2)  NOT NULL,
    denumire  VARCHAR(64) NOT NULL,
    regiune   VARCHAR(64) NOT NULL,
    CONSTRAINT pk_judete PRIMARY KEY (id_judet),
    CONSTRAINT uq_judete_cod_judet UNIQUE (cod_judet),
    CONSTRAINT uq_judete_denumire  UNIQUE (denumire),
    CONSTRAINT ck_judete_cod_format CHECK (cod_judet ~ '^[A-Z]{1,2}$'),
    CONSTRAINT ck_judete_denumire_nevid CHECK (btrim(denumire) <> '')
);

COMMENT ON TABLE judete IS 'Județele României (nomenclator).';
COMMENT ON COLUMN judete.cod_judet IS 'Cod auto oficial (ex. GL, B, IS).';

CREATE TABLE localitati (
    id_localitate BIGINT       GENERATED ALWAYS AS IDENTITY,
    id_judet      BIGINT       NOT NULL,
    denumire      VARCHAR(128) NOT NULL,
    populatie     INTEGER,
    latitudine    NUMERIC(9,6),
    longitudine   NUMERIC(9,6),
    CONSTRAINT pk_localitati PRIMARY KEY (id_localitate),
    CONSTRAINT fk_localitati_judet FOREIGN KEY (id_judet)
        REFERENCES judete (id_judet) ON UPDATE RESTRICT ON DELETE RESTRICT,
    CONSTRAINT uq_localitati_judet_denumire UNIQUE (id_judet, denumire),
    CONSTRAINT ck_localitati_denumire_nevid CHECK (btrim(denumire) <> ''),
    CONSTRAINT ck_localitati_populatie CHECK (populatie IS NULL OR populatie >= 0),
    CONSTRAINT ck_localitati_latitudine CHECK (latitudine IS NULL OR latitudine BETWEEN -90 AND 90),
    CONSTRAINT ck_localitati_longitudine CHECK (longitudine IS NULL OR longitudine BETWEEN -180 AND 180),
    -- coordonatele se completează împreună sau deloc
    CONSTRAINT ck_localitati_coordonate_pereche
        CHECK ((latitudine IS NULL) = (longitudine IS NULL))
);

COMMENT ON COLUMN localitati.populatie IS 'Populația localității; NULL dacă sursa nu o furnizează.';

-- -----------------------------------------------------------------------------
-- 2. Clasificări de activitate (CAEN)
-- -----------------------------------------------------------------------------
CREATE TABLE sectiuni_caen (
    id_sectiune  BIGINT       GENERATED ALWAYS AS IDENTITY,
    cod_sectiune VARCHAR(2)   NOT NULL,
    denumire     VARCHAR(128) NOT NULL,
    CONSTRAINT pk_sectiuni_caen PRIMARY KEY (id_sectiune),
    CONSTRAINT uq_sectiuni_caen_cod UNIQUE (cod_sectiune),
    CONSTRAINT uq_sectiuni_caen_denumire UNIQUE (denumire),
    CONSTRAINT ck_sectiuni_caen_cod CHECK (cod_sectiune ~ '^[A-Z]$')
);

CREATE TABLE coduri_caen (
    cod_caen    VARCHAR(4)   NOT NULL,
    id_sectiune BIGINT,
    descriere   VARCHAR(255) NOT NULL,
    CONSTRAINT pk_coduri_caen PRIMARY KEY (cod_caen),
    CONSTRAINT fk_coduri_caen_sectiune FOREIGN KEY (id_sectiune)
        REFERENCES sectiuni_caen (id_sectiune) ON UPDATE RESTRICT ON DELETE RESTRICT,
    CONSTRAINT ck_coduri_caen_format CHECK (cod_caen ~ '^[0-9]{4}$'),
    CONSTRAINT ck_coduri_caen_descriere_nevid CHECK (btrim(descriere) <> '')
);

COMMENT ON COLUMN coduri_caen.id_sectiune IS
    'NULL permis până la confirmarea nomenclatorului CAEN (maparea cod -> secțiune).';

-- -----------------------------------------------------------------------------
-- 3. Stări firmă și surse de date
-- -----------------------------------------------------------------------------
CREATE TABLE stari_firma (
    id_stare BIGINT      GENERATED ALWAYS AS IDENTITY,
    denumire VARCHAR(64) NOT NULL,
    CONSTRAINT pk_stari_firma PRIMARY KEY (id_stare),
    CONSTRAINT uq_stari_firma_denumire UNIQUE (denumire),
    CONSTRAINT ck_stari_firma_denumire_nevid CHECK (btrim(denumire) <> '')
);

CREATE TABLE surse_date (
    id_sursa          BIGINT       GENERATED ALWAYS AS IDENTITY,
    denumire          VARCHAR(128) NOT NULL,
    url               TEXT,
    descriere         TEXT,
    este_sintetica    BOOLEAN      NOT NULL DEFAULT FALSE,
    data_actualizare  TIMESTAMPTZ  NOT NULL DEFAULT now(),
    CONSTRAINT pk_surse_date PRIMARY KEY (id_sursa),
    CONSTRAINT uq_surse_date_denumire UNIQUE (denumire),
    CONSTRAINT ck_surse_date_url CHECK (url IS NULL OR url ~* '^https?://[^[:space:]]+$'),
    CONSTRAINT ck_surse_date_denumire_nevid CHECK (btrim(denumire) <> '')
);

COMMENT ON COLUMN surse_date.este_sintetica IS
    'TRUE = date generate pentru dezvoltare; nu reprezintă informații economice reale.';

-- -----------------------------------------------------------------------------
-- 4. Urmărirea importurilor
-- -----------------------------------------------------------------------------
CREATE TABLE importuri (
    id_import                 BIGINT       GENERATED ALWAYS AS IDENTITY,
    id_sursa                  BIGINT       NOT NULL,
    nume_fisier               VARCHAR(255) NOT NULL,
    data_import               TIMESTAMPTZ  NOT NULL DEFAULT now(),
    status                    VARCHAR(20)  NOT NULL DEFAULT 'in_asteptare',
    nr_inregistrari           INTEGER      NOT NULL DEFAULT 0,
    nr_inregistrari_importate INTEGER      NOT NULL DEFAULT 0,
    nr_inregistrari_respinse  INTEGER      NOT NULL DEFAULT 0,
    observatii                TEXT,
    CONSTRAINT pk_importuri PRIMARY KEY (id_import),
    CONSTRAINT fk_importuri_sursa FOREIGN KEY (id_sursa)
        REFERENCES surse_date (id_sursa) ON UPDATE RESTRICT ON DELETE RESTRICT,
    CONSTRAINT ck_importuri_status CHECK (status IN (
        'in_asteptare', 'in_procesare', 'finalizat', 'finalizat_cu_erori', 'esuat'
    )),
    CONSTRAINT ck_importuri_nr_nenegative CHECK (
        nr_inregistrari >= 0
        AND nr_inregistrari_importate >= 0
        AND nr_inregistrari_respinse >= 0
    ),
    CONSTRAINT ck_importuri_nr_coerente CHECK (
        nr_inregistrari_importate + nr_inregistrari_respinse <= nr_inregistrari
    ),
    CONSTRAINT ck_importuri_nume_fisier_nevid CHECK (btrim(nume_fisier) <> '')
);

-- -----------------------------------------------------------------------------
-- 5. Firme
-- -----------------------------------------------------------------------------
CREATE TABLE firme (
    id_firma        BIGINT       GENERATED ALWAYS AS IDENTITY,
    cui             VARCHAR(20)  NOT NULL,
    denumire        VARCHAR(255) NOT NULL,
    id_localitate   BIGINT,
    cod_caen        VARCHAR(4),
    id_stare        BIGINT,
    id_import       BIGINT,
    data_creare     TIMESTAMPTZ  NOT NULL DEFAULT now(),
    data_actualizare TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT pk_firme PRIMARY KEY (id_firma),
    CONSTRAINT uq_firme_cui UNIQUE (cui),
    CONSTRAINT fk_firme_localitate FOREIGN KEY (id_localitate)
        REFERENCES localitati (id_localitate) ON UPDATE RESTRICT ON DELETE RESTRICT,
    CONSTRAINT fk_firme_caen FOREIGN KEY (cod_caen)
        REFERENCES coduri_caen (cod_caen) ON UPDATE RESTRICT ON DELETE RESTRICT,
    CONSTRAINT fk_firme_stare FOREIGN KEY (id_stare)
        REFERENCES stari_firma (id_stare) ON UPDATE RESTRICT ON DELETE RESTRICT,
    CONSTRAINT fk_firme_import FOREIGN KEY (id_import)
        REFERENCES importuri (id_import) ON UPDATE RESTRICT ON DELETE RESTRICT,
    CONSTRAINT ck_firme_cui_format CHECK (cui ~ '^(RO)?[0-9]{2,10}$'),
    CONSTRAINT ck_firme_denumire_nevid CHECK (btrim(denumire) <> ''),
    CONSTRAINT ck_firme_date_coerente CHECK (data_actualizare >= data_creare)
);

COMMENT ON COLUMN firme.cui IS 'Cod unic de înregistrare, păstrat ca text (poate avea prefix RO).';
COMMENT ON COLUMN firme.id_localitate IS 'NULL dacă sursa nu furnizează localitatea; nu se inventează adrese.';

-- -----------------------------------------------------------------------------
-- 6. Valori financiare anuale
-- -----------------------------------------------------------------------------
CREATE TABLE firma_financiar (
    id_financiar  BIGINT  GENERATED ALWAYS AS IDENTITY,
    id_firma      BIGINT  NOT NULL,
    an_fiscal     INTEGER NOT NULL,
    cifra_afaceri BIGINT,
    profit_net    BIGINT,
    nr_salariati  INTEGER,
    id_import     BIGINT,
    CONSTRAINT pk_firma_financiar PRIMARY KEY (id_financiar),
    CONSTRAINT fk_firma_financiar_firma FOREIGN KEY (id_firma)
        REFERENCES firme (id_firma) ON UPDATE RESTRICT ON DELETE RESTRICT,
    CONSTRAINT fk_firma_financiar_import FOREIGN KEY (id_import)
        REFERENCES importuri (id_import) ON UPDATE RESTRICT ON DELETE RESTRICT,
    CONSTRAINT uq_firma_financiar_firma_an UNIQUE (id_firma, an_fiscal),
    CONSTRAINT ck_firma_financiar_an CHECK (an_fiscal BETWEEN 1990 AND 2100),
    CONSTRAINT ck_firma_financiar_cifra_afaceri CHECK (cifra_afaceri IS NULL OR cifra_afaceri >= 0),
    CONSTRAINT ck_firma_financiar_salariati CHECK (nr_salariati IS NULL OR nr_salariati >= 0)
);

COMMENT ON COLUMN firma_financiar.cifra_afaceri IS 'Cifră de afaceri netă, RON (întreg). NULL = lipsă în sursă.';
COMMENT ON COLUMN firma_financiar.profit_net IS 'Profit net, RON (întreg). Negativ = pierdere; NULL = lipsă.';
COMMENT ON COLUMN firma_financiar.nr_salariati IS 'Număr mediu de salariați; NULL = lipsă, 0 = firmă fără angajați.';

-- -----------------------------------------------------------------------------
-- 7. Indicatori de oportunitate pe localitate + cod CAEN (situație curentă)
-- -----------------------------------------------------------------------------
CREATE TABLE indicator_local (
    id_indicator             BIGINT       GENERATED ALWAYS AS IDENTITY,
    id_localitate            BIGINT       NOT NULL,
    cod_caen                 VARCHAR(4)   NOT NULL,
    firme_la_1000_locuitori  NUMERIC(10,2),
    benchmark                NUMERIC(10,2),
    gap                      NUMERIC(10,2),
    scor_oportunitate        NUMERIC(6,2),
    id_import                BIGINT,
    CONSTRAINT pk_indicator_local PRIMARY KEY (id_indicator),
    CONSTRAINT fk_indicator_local_localitate FOREIGN KEY (id_localitate)
        REFERENCES localitati (id_localitate) ON UPDATE RESTRICT ON DELETE RESTRICT,
    CONSTRAINT fk_indicator_local_caen FOREIGN KEY (cod_caen)
        REFERENCES coduri_caen (cod_caen) ON UPDATE RESTRICT ON DELETE RESTRICT,
    CONSTRAINT fk_indicator_local_import FOREIGN KEY (id_import)
        REFERENCES importuri (id_import) ON UPDATE RESTRICT ON DELETE RESTRICT,
    CONSTRAINT uq_indicator_local_localitate_caen UNIQUE (id_localitate, cod_caen),
    CONSTRAINT ck_indicator_local_firme_1000 CHECK (
        firme_la_1000_locuitori IS NULL OR firme_la_1000_locuitori >= 0
    )
);

COMMENT ON TABLE indicator_local IS
    'Situația curentă a oportunităților pe localitate + CAEN. Fără perioadă: contractul nu definește încă una.';
COMMENT ON COLUMN indicator_local.benchmark IS 'Valoare de referință folosită la comparație (formulă preliminară).';
COMMENT ON COLUMN indicator_local.gap IS 'Diferență față de benchmark; poate fi negativă.';
COMMENT ON COLUMN indicator_local.scor_oportunitate IS 'Scor normalizat (formulă preliminară, de confirmat cu Business Logic).';

-- -----------------------------------------------------------------------------
-- 8. Indexuri pentru căutare și clasamente
--    (indexurile UNIQUE deja create nu sunt duplicate)
-- -----------------------------------------------------------------------------
CREATE INDEX ix_localitati_denumire      ON localitati (denumire);
CREATE INDEX ix_localitati_id_judet      ON localitati (id_judet);
CREATE INDEX ix_coduri_caen_id_sectiune  ON coduri_caen (id_sectiune);
CREATE INDEX ix_importuri_id_sursa       ON importuri (id_sursa);

-- căutare după denumirea firmei: egalitate/sortare + prefix case-insensitive
CREATE INDEX ix_firme_denumire        ON firme (denumire);
CREATE INDEX ix_firme_denumire_lower  ON firme (lower(denumire) varchar_pattern_ops);
CREATE INDEX ix_firme_id_localitate   ON firme (id_localitate);
CREATE INDEX ix_firme_cod_caen        ON firme (cod_caen);
CREATE INDEX ix_firme_id_stare        ON firme (id_stare);
CREATE INDEX ix_firme_id_import       ON firme (id_import);

-- clasamente pe an fiscal: acoperă și filtrarea simplă după an_fiscal
CREATE INDEX ix_firma_financiar_clasament
    ON firma_financiar (an_fiscal, cifra_afaceri DESC NULLS LAST, profit_net DESC NULLS LAST);
CREATE INDEX ix_firma_financiar_id_import ON firma_financiar (id_import);

CREATE INDEX ix_indicator_local_id_import ON indicator_local (id_import);

COMMIT;
