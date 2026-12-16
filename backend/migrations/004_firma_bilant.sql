-- =============================================================================
-- GalaBizz – 004: situația patrimonială anuală a firmelor (PostgreSQL 16)
-- Depinde de 001; nu depinde de datele sintetice din 003.
-- Exclusiv aditivă: nu schimbă tabelele, view-urile sau datele existente.
-- =============================================================================

SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;

BEGIN;

CREATE TABLE firma_bilant (
    id_bilant               BIGINT  GENERATED ALWAYS AS IDENTITY,
    id_firma                BIGINT  NOT NULL,
    an_fiscal               INTEGER NOT NULL,
    active_imobilizate      BIGINT,
    active_circulante       BIGINT,
    stocuri                 BIGINT,
    creante                 BIGINT,
    disponibilitati_banesti BIGINT,
    datorii                 BIGINT,
    datorii_termen_scurt    BIGINT,
    capitaluri_proprii      BIGINT,
    id_import               BIGINT,
    CONSTRAINT pk_firma_bilant PRIMARY KEY (id_bilant),
    CONSTRAINT fk_firma_bilant_firma FOREIGN KEY (id_firma)
        REFERENCES firme (id_firma) ON UPDATE RESTRICT ON DELETE RESTRICT,
    CONSTRAINT fk_firma_bilant_import FOREIGN KEY (id_import)
        REFERENCES importuri (id_import) ON UPDATE RESTRICT ON DELETE RESTRICT,
    CONSTRAINT uq_firma_bilant_firma_an UNIQUE (id_firma, an_fiscal),
    CONSTRAINT ck_firma_bilant_an CHECK (an_fiscal BETWEEN 1990 AND 2100)
);

COMMENT ON TABLE firma_bilant IS
    'O situație patrimonială per firmă și an fiscal. Sume întregi în RON; NULL = valoare indisponibilă, 0 = valoare raportată zero.';
COMMENT ON COLUMN firma_bilant.active_imobilizate IS 'MF I1: active imobilizate – total.';
COMMENT ON COLUMN firma_bilant.active_circulante IS 'MF I2: active circulante – total.';
COMMENT ON COLUMN firma_bilant.stocuri IS 'MF I3: stocuri, componentă a activelor circulante.';
COMMENT ON COLUMN firma_bilant.creante IS 'MF I4: creanțe, componentă a activelor circulante.';
COMMENT ON COLUMN firma_bilant.disponibilitati_banesti IS 'MF I5: casă și conturi la bănci.';
COMMENT ON COLUMN firma_bilant.datorii IS 'MF I7: datorii totale, fără separare pe scadențe.';
COMMENT ON COLUMN firma_bilant.datorii_termen_scurt IS
    'Indisponibile în exporturile MF standard analizate; NULL până la o sursă cu scadențe explicite. Nu se copiază I7.';
COMMENT ON COLUMN firma_bilant.capitaluri_proprii IS
    'MF I10: Capitaluri – total (nu I11: capital subscris vărsat). Poate fi negativ.';
COMMENT ON COLUMN firma_bilant.id_import IS 'Importul care a furnizat bilanțul; NULL dacă proveniența importului nu este înregistrată.';

-- UNIQUE (id_firma, an_fiscal) acoperă deja istoricul și căutarea după firmă.
CREATE INDEX ix_firma_bilant_an_fiscal ON firma_bilant (an_fiscal);
CREATE INDEX ix_firma_bilant_id_import ON firma_bilant (id_import);

COMMIT;
