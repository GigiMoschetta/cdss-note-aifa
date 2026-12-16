-- Prova delle regole scritte nel database. Si esegue su un database gia' caricato con importa_corpus.py:
--   psql -v ON_ERROR_STOP=1 -f database/prova_regole.sql "<connessione>"
-- Tutto avviene in una transazione che alla fine viene annullata: il database resta com'era.
BEGIN;
DO $$
DECLARE
    n97   bigint;  v97 bigint;  pdf97 bigint;  det2007 bigint;  pack bigint;  chg bigint;  chg2 bigint;
    t     timestamptz := now() - interval '1 day';   -- le prove si svolgono nelle ultime ventiquattro ore
    k     integer;
BEGIN
    SELECT id INTO n97 FROM note WHERE code = '97';
    SELECT id INTO v97 FROM note_version WHERE note_id = n97 AND valid @> current_date;
    SELECT id INTO pdf97 FROM source WHERE url LIKE '%/1728116/nota-97.pdf';
    SELECT id INTO det2007 FROM source WHERE url LIKE '%/Determina_04-01-2007.pdf';

    -- 1. senza pacchetto firmato l'esito automatico non si accende
    BEGIN
        INSERT INTO note_state (note_id, state, since) VALUES (n97, 'esito_automatico', t);
        RAISE EXCEPTION 'PROVA FALLITA 1';
    EXCEPTION WHEN raise_exception THEN
        IF SQLERRM LIKE 'PROVA FALLITA%' THEN RAISE; END IF;
        RAISE NOTICE '1 ok  esito automatico rifiutato senza pacchetto: %', SQLERRM;
    END;

    -- 2. un pacchetto con regole di dose o sicurezza non si puo' pubblicare
    BEGIN
        INSERT INTO rule_pack (version, git_commit, sha256, published_at, contains_dose_or_safety_rules)
        VALUES ('prova-dosi', 'abc', repeat('0', 64), t, true);
        RAISE EXCEPTION 'PROVA FALLITA 2';
    EXCEPTION WHEN check_violation THEN
        RAISE NOTICE '2 ok  pacchetto con regole di dose rifiutato alla pubblicazione';
    END;

    -- 3. con pacchetto pubblicato, controlli verdi e firma, l'esito automatico si accende
    INSERT INTO rule_pack (version, git_commit, sha256, signature, published_at)
    VALUES ('prova-1', 'abc', repeat('1', 64), 'firma', t) RETURNING id INTO pack;
    INSERT INTO rule_pack_note VALUES (pack, v97, '{"controlli": 10, "verdi": 10}', true, 'revisore di prova', t);
    INSERT INTO note_state (note_id, state, since) VALUES (n97, 'esito_automatico', t);
    ASSERT (SELECT state FROM note_current WHERE id = n97) = 'esito_automatico';
    RAISE NOTICE '3 ok  Nota 97 in esito automatico';

    -- 4. stesso contenuto: nessun cambiamento
    ASSERT register_check(pdf97, 'changed', (SELECT sha256 FROM document_version WHERE source_id = pdf97), 1, NULL, 200, NULL, t + interval '1 hour') IS NULL;
    ASSERT (SELECT outcome FROM source_check WHERE source_id = pdf97 ORDER BY id DESC LIMIT 1) = 'unchanged';
    RAISE NOTICE '4 ok  contenuto identico registrato come invariato';

    -- 5. fonte irraggiungibile: non e' un cambiamento, la Nota resta com'e'
    ASSERT register_check(pdf97, 'unreachable', NULL, NULL, NULL, NULL, 'timeout', t + interval '2 hours') IS NULL;
    ASSERT (SELECT consecutive_failures FROM source WHERE id = pdf97) = 1;
    ASSERT (SELECT state FROM note_current WHERE id = n97) = 'esito_automatico';
    RAISE NOTICE '5 ok  fonte irraggiungibile: un tentativo fallito, nessuna sospensione';

    -- 6. cambia il testo della Nota 97: cambiamento aperto, esito sospeso, lavoro in coda
    chg := register_check(pdf97, 'changed', repeat('a', 64), 12345, NULL, 200, NULL, t + interval '3 hours');
    ASSERT chg IS NOT NULL;
    ASSERT (SELECT state FROM note_current WHERE id = n97) = 'sospesa';
    ASSERT (SELECT count(*) FROM document_version WHERE source_id = pdf97) = 2;
    ASSERT (SELECT count(*) FROM job WHERE kind = 'analizza_cambiamento' AND (payload ->> 'change_id')::bigint = chg) = 1;
    ASSERT (SELECT consecutive_failures FROM source WHERE id = pdf97) = 0;
    RAISE NOTICE '6 ok  testo cambiato: cambiamento %, Nota 97 sospesa, analisi in coda', chg;

    -- 7. finche' il cambiamento e' aperto l'esito non si riaccende
    BEGIN
        INSERT INTO note_state (note_id, state, since) VALUES (n97, 'esito_automatico', t + interval '4 hours');
        RAISE EXCEPTION 'PROVA FALLITA 7';
    EXCEPTION WHEN raise_exception THEN
        IF SQLERRM LIKE 'PROVA FALLITA%' THEN RAISE; END IF;
        RAISE NOTICE '7 ok  riaccensione rifiutata: %', SQLERRM;
    END;

    -- 8. chiuso il cambiamento da una persona, l'esito puo' tornare
    UPDATE change_event SET state = 'senza_effetto', closed_by = 'revisore di prova', closed_at = t + interval '5 hours' WHERE id = chg;
    INSERT INTO note_state (note_id, state, since) VALUES (n97, 'esito_automatico', t + interval '5 hours');
    RAISE NOTICE '8 ok  cambiamento chiuso, esito riacceso';

    -- 9. cambia un documento condiviso: tutte le Note che ne dipendono vengono collegate al cambiamento
    chg2 := register_check(det2007, 'changed', repeat('b', 64), 999, NULL, 200, NULL, t + interval '6 hours');
    SELECT count(*) INTO k FROM change_event_note WHERE change_id = chg2;
    ASSERT k = 7;
    ASSERT (SELECT state FROM note_current WHERE id = n97) = 'esito_automatico';  -- la 97 non dipende da quel documento
    RAISE NOTICE '9 ok  determina del 2007 cambiata: % Note collegate (%)', k,
        (SELECT string_agg(n.code, ', ' ORDER BY n.code) FROM change_event_note c JOIN note n ON n.id = c.note_id WHERE c.change_id = chg2);

    -- 9b. fonte non verificata da troppo tempo: l'esito si sospende anche senza cambiamenti
    ASSERT suspend_unverified() = 0;
    UPDATE source SET check_every = interval '-10 days' WHERE id = pdf97;   -- come se l'ultima verifica fosse di tredici giorni fa
    ASSERT (SELECT count(*) FROM note_unverified WHERE note_id = n97) = 1;
    ASSERT suspend_unverified() = 1;
    ASSERT (SELECT state_reason FROM note_current WHERE id = n97) LIKE '%non e'' verificata%';
    UPDATE source SET check_every = interval '1 day' WHERE id = pdf97;
    UPDATE change_event SET state = 'senza_effetto', closed_by = 'revisore di prova', closed_at = now() WHERE id = chg2;
    INSERT INTO note_state (note_id, state, since) VALUES (n97, 'esito_automatico', now() + interval '1 second');
    RAISE NOTICE '9b ok fonte non verificata da troppo tempo: Nota 97 sospesa, poi riaccesa dopo la verifica';

    -- 10. fonte scomparsa
    ASSERT register_check(pdf97, 'not_found', NULL, NULL, NULL, 404, NULL, now() + interval '1 minute') IS NOT NULL;
    ASSERT (SELECT state FROM source WHERE id = pdf97) = 'gone';
    ASSERT (SELECT state FROM note_current WHERE id = n97) = 'sospesa';
    RAISE NOTICE '10 ok fonte scomparsa: segnata, Nota 97 sospesa';

    -- 11. la storia non si riscrive
    BEGIN
        DELETE FROM document_version WHERE source_id = pdf97;
        RAISE EXCEPTION 'PROVA FALLITA 11a';
    EXCEPTION WHEN raise_exception THEN
        IF SQLERRM LIKE 'PROVA FALLITA%' THEN RAISE; END IF;
    END;
    BEGIN
        UPDATE source_check SET outcome = 'unchanged' WHERE source_id = pdf97;
        RAISE EXCEPTION 'PROVA FALLITA 11b';
    EXCEPTION WHEN raise_exception THEN
        IF SQLERRM LIKE 'PROVA FALLITA%' THEN RAISE; END IF;
    END;
    RAISE NOTICE '11 ok versioni e registro dei controlli non si cancellano ne'' si modificano';

    -- 12. due versioni della stessa Nota non possono valere nello stesso giorno
    BEGIN
        INSERT INTO note_version (note_id, valid) VALUES (n97, daterange('2026-12-01', NULL));
        RAISE EXCEPTION 'PROVA FALLITA 12';
    EXCEPTION WHEN exclusion_violation THEN
        RAISE NOTICE '12 ok versione sovrapposta rifiutata';
    END;

    -- 13. una versione futura, invece, si puo' registrare in anticipo
    UPDATE note_version SET valid = daterange(lower(valid), '2027-03-01') WHERE id = v97;
    INSERT INTO note_version (note_id, valid) VALUES (n97, daterange('2027-03-01', NULL));
    RAISE NOTICE '13 ok versione con efficacia futura registrata accanto a quella vigente';
END $$;
ROLLBACK;
