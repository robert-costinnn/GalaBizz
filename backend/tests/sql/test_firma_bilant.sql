-- Exclusiv pe o bază de test. Rulare cu psql -X -v ON_ERROR_STOP=1 -f ...
SET client_encoding = 'UTF8';

BEGIN;

DO $$
DECLARE
    firma BIGINT;
    sursa BIGINT;
    lot BIGINT;
    bilant firma_bilant%ROWTYPE;
BEGIN
    INSERT INTO firme (cui, denumire)
    VALUES ('9900000001', 'SINTETIC - test firma_bilant')
    RETURNING id_firma INTO firma;

    INSERT INTO surse_date (denumire, este_sintetica)
    VALUES ('SINTETIC - test firma_bilant', TRUE)
    RETURNING id_sursa INTO sursa;

    INSERT INTO importuri (id_sursa, nume_fisier)
    VALUES (sursa, 'test_firma_bilant.csv')
    RETURNING id_import INTO lot;

    INSERT INTO firma_bilant (id_firma, an_fiscal)
    VALUES (firma, 2024)
    RETURNING * INTO bilant;

    IF bilant.id_bilant IS NULL
        OR bilant.id_import IS NOT NULL
        OR bilant.active_imobilizate IS NOT NULL
        OR bilant.active_circulante IS NOT NULL
        OR bilant.stocuri IS NOT NULL
        OR bilant.creante IS NOT NULL
        OR bilant.disponibilitati_banesti IS NOT NULL
        OR bilant.datorii IS NOT NULL
        OR bilant.datorii_termen_scurt IS NOT NULL
        OR bilant.capitaluri_proprii IS NOT NULL THEN
        RAISE EXCEPTION 'Identitatea nu este generată sau câmpurile omise nu rămân NULL';
    END IF;

    INSERT INTO firma_bilant (id_firma, an_fiscal, id_import, active_imobilizate,
                             stocuri, datorii, capitaluri_proprii)
    VALUES (firma, 2025, lot, 5000000000, 0, 700, -300)
    RETURNING * INTO bilant;

    IF bilant.id_import IS DISTINCT FROM lot
        OR bilant.active_imobilizate IS DISTINCT FROM 5000000000
        OR bilant.stocuri IS DISTINCT FROM 0
        OR bilant.datorii IS DISTINCT FROM 700
        OR bilant.datorii_termen_scurt IS NOT NULL
        OR bilant.capitaluri_proprii IS DISTINCT FROM -300 THEN
        RAISE EXCEPTION 'Valorile raportate sau NULL pentru scadențe nu sunt păstrate';
    END IF;

    BEGIN
        INSERT INTO firma_bilant (id_firma, an_fiscal) VALUES (firma, 2025);
        RAISE EXCEPTION 'Unicitatea firmă/an nu este impusă';
    EXCEPTION WHEN unique_violation THEN NULL;
    END;

    BEGIN
        INSERT INTO firma_bilant (id_firma, an_fiscal) VALUES (-1, 2026);
        RAISE EXCEPTION 'A fost acceptat un id_firma inexistent';
    EXCEPTION WHEN foreign_key_violation THEN NULL;
    END;

    BEGIN
        INSERT INTO firma_bilant (id_firma, an_fiscal, id_import) VALUES (firma, 2026, -1);
        RAISE EXCEPTION 'A fost acceptat un id_import inexistent';
    EXCEPTION WHEN foreign_key_violation THEN NULL;
    END;

    BEGIN
        INSERT INTO firma_bilant (id_firma, an_fiscal) VALUES (firma, 2101);
        RAISE EXCEPTION 'A fost acceptat un an fiscal în afara intervalului';
    EXCEPTION WHEN check_violation THEN NULL;
    END;

    RAISE NOTICE 'firma_bilant: verificările SQL au trecut';
END;
$$;

ROLLBACK;
