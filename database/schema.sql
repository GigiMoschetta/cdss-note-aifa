-- Schema del database delle fonti per il servizio sulle Note AIFA.
-- PostgreSQL 16. Estensioni usate: btree_gist (vincoli sugli intervalli di validita'),
-- pg_trgm (ricerca tollerante sui nomi dei farmaci), unaccent.
--
-- Che cosa contiene: fonti ufficiali, loro versioni nel tempo, controlli eseguiti,
-- rimandi fra documenti, Note e loro stato, cambiamenti rilevati, interpretazioni,
-- pacchetti di regole pubblicati, coda dei lavori di ingestion.
-- Che cosa NON contiene, per scelta: dati di pazienti. Non esiste una tabella per loro.
--
-- Convenzioni: nomi in inglese come nel codice; il significato di ogni tabella e'
-- nei COMMENT e in documentazione/ingestione-e-database.md.
-- Le versioni dei documenti e il registro dei controlli sono a sola aggiunta.

CREATE EXTENSION IF NOT EXISTS btree_gist;
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE EXTENSION IF NOT EXISTS unaccent;

-- ------------------------------------------------------------------ fonti

CREATE TABLE source (
    id                   bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    kind                 text NOT NULL CHECK (kind IN (
                             'aifa_note_list', 'aifa_note_page', 'aifa_context_page', 'aifa_document',
                             'gazzetta_archive', 'gazzetta_issue', 'gazzetta_act', 'norm', 'dataset')),
    publisher            text NOT NULL CHECK (publisher IN (
                             'AIFA', 'Gazzetta Ufficiale', 'Normattiva', 'Unione europea', 'Regione', 'altro')),
    url                  text NOT NULL UNIQUE,
    title                text,
    adapter              text NOT NULL,
    is_index             boolean NOT NULL DEFAULT false,
    check_every          interval NOT NULL DEFAULT interval '1 day',
    next_check_at        timestamptz NOT NULL DEFAULT now(),
    last_checked_at      timestamptz,
    last_changed_at      timestamptz,
    consecutive_failures integer NOT NULL DEFAULT 0,
    state                text NOT NULL DEFAULT 'active' CHECK (state IN ('active', 'gone', 'blocked', 'paused')),
    meta                 jsonb NOT NULL DEFAULT '{}'
);
COMMENT ON TABLE source IS 'Una riga per ogni fonte sorvegliata: pagina, documento, numero o atto di Gazzetta, norma, insieme di dati.';
COMMENT ON COLUMN source.adapter IS 'Quale componente dell''ingestion sa scaricarla e leggerla.';
COMMENT ON COLUMN source.is_index IS 'Fonte che fa solo da indice (archivio annuale e sommari della Gazzetta): quando cambia si cercano fonti nuove, non si apre un cambiamento.';
COMMENT ON COLUMN source.next_check_at IS 'Quando va ricontrollata. E'' il database a dire all''ingestion che cosa fare.';
COMMENT ON COLUMN source.state IS 'blocked: la fonte rifiuta lo scarico automatico e serve un altro canale.';
CREATE INDEX source_due_idx ON source (next_check_at) WHERE state = 'active';

CREATE TABLE document_version (
    id                 bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    source_id          bigint NOT NULL REFERENCES source (id),
    sha256             char(64) NOT NULL,
    bytes              bigint,
    mime               text,
    storage_key        text NOT NULL,
    first_seen_at      timestamptz NOT NULL,
    last_seen_at       timestamptz NOT NULL,
    pages              integer,
    pages_without_text integer[] NOT NULL DEFAULT '{}',
    review_state       text NOT NULL DEFAULT 'da_classificare' CHECK (review_state IN (
                           'da_classificare', 'vigente', 'superato', 'storico')),
    meta               jsonb NOT NULL DEFAULT '{}',
    UNIQUE (source_id, sha256)
);
COMMENT ON TABLE document_version IS 'Ogni contenuto diverso mai osservato per una fonte. Non si aggiorna e non si cancella: una modifica crea una riga nuova.';
COMMENT ON COLUMN document_version.sha256 IS 'Impronta del contenuto che conta. Per i file e'' quella dei byte; per le pagine web e'' calcolata sul testo e sui documenti collegati, senza le parti che cambiano ogni giorno.';
COMMENT ON COLUMN document_version.storage_key IS 'Dove sta il file originale nell''archivio a oggetti, indirizzato per impronta.';
COMMENT ON COLUMN document_version.review_state IS 'Solo i documenti vigenti possono sostenere una regola.';
CREATE INDEX document_version_source_idx ON document_version (source_id, first_seen_at DESC);

CREATE TABLE document_chunk (
    version_id bigint NOT NULL REFERENCES document_version (id),
    seq        integer NOT NULL,
    page       integer,
    label      text,
    body       text NOT NULL,
    tsv        tsvector GENERATED ALWAYS AS (to_tsvector('italian', body)) STORED,
    PRIMARY KEY (version_id, seq)
);
COMMENT ON TABLE document_chunk IS 'Testo estratto, una riga per pagina o per articolo: serve alla ricerca e alle citazioni con pagina.';
CREATE INDEX document_chunk_tsv_idx ON document_chunk USING gin (tsv);

CREATE TABLE source_check (
    id             bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    source_id      bigint NOT NULL REFERENCES source (id),
    checked_at     timestamptz NOT NULL DEFAULT now(),
    outcome        text NOT NULL CHECK (outcome IN ('new', 'unchanged', 'changed', 'not_found', 'unreachable')),
    version_id     bigint REFERENCES document_version (id),
    http_status    integer,
    content_length bigint,
    last_modified  timestamptz,
    detail         text
);
COMMENT ON TABLE source_check IS 'Registro di ogni controllo eseguito. Dimostra quando una fonte e'' stata verificata l''ultima volta.';
CREATE INDEX source_check_source_idx ON source_check (source_id, checked_at DESC);

-- ------------------------------------------------------------------ atti e rimandi

CREATE TABLE act (
    id               bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    kind             text NOT NULL CHECK (kind IN ('determina', 'legge', 'decreto_legge', 'decreto_legislativo',
                                                   'decreto', 'comunicato', 'altro')),
    issuer           text,
    number           text,
    act_date         date,
    title            text NOT NULL,
    gazzetta_number  integer,
    gazzetta_date    date,
    gazzetta_code    text UNIQUE,
    effective_from   date,
    source_id        bigint REFERENCES source (id),
    meta             jsonb NOT NULL DEFAULT '{}'
);
COMMENT ON TABLE act IS 'Atti normativi: determine AIFA, leggi, decreti. La data di efficacia e'' distinta da quella di pubblicazione.';

CREATE TABLE edge (
    id             bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    from_source_id bigint NOT NULL REFERENCES source (id),
    to_source_id   bigint NOT NULL REFERENCES source (id),
    relation       text NOT NULL CHECK (relation IN (
                       'collega', 'allegato_di', 'sostituisce', 'abroga', 'rimanda_per_applicazione',
                       'definisce', 'cita', 'cita_come_evidenza')),
    binding        boolean NOT NULL DEFAULT false,
    evidence       text,
    discovered_by  text NOT NULL,
    verified_by    text,
    verified_at    timestamptz,
    UNIQUE (from_source_id, to_source_id, relation)
);
COMMENT ON TABLE edge IS 'Rimandi fra documenti. binding: il rimando cambia cio'' che il medico deve fare.';
COMMENT ON COLUMN edge.discovered_by IS 'Programma o agente che ha trovato il rimando; verified_by e'' la persona che l''ha confermato.';
CREATE INDEX edge_to_idx ON edge (to_source_id);

-- ------------------------------------------------------------------ Note

CREATE TABLE note (
    id             bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    code           text NOT NULL UNIQUE,
    title          text NOT NULL,
    area           text,
    legal_status   text NOT NULL CHECK (legal_status IN ('in_vigore', 'abolita')),
    page_source_id bigint REFERENCES source (id),
    complexity     text CHECK (complexity IN ('S', 'M', 'L', 'XL')),
    meta           jsonb NOT NULL DEFAULT '{}'
);

CREATE TABLE note_version (
    id                bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    note_id           bigint NOT NULL REFERENCES note (id),
    valid             daterange NOT NULL,
    act_id            bigint REFERENCES act (id),
    text_version_id   bigint REFERENCES document_version (id),
    dates_verified    boolean NOT NULL DEFAULT false,
    remark            text,
    EXCLUDE USING gist (note_id WITH =, valid WITH &&)
);
COMMENT ON TABLE note_version IS 'Testo di una Nota con il periodo in cui vale. Il vincolo impedisce due versioni vigenti nello stesso giorno.';
COMMENT ON COLUMN note_version.valid IS 'Puo'' cominciare nel futuro: un atto pubblicato oggi ed efficace fra quindici giorni e'' gia'' qui.';

CREATE TABLE note_source (
    note_id   bigint NOT NULL REFERENCES note (id),
    source_id bigint NOT NULL REFERENCES source (id),
    relation  text NOT NULL,
    binding   boolean NOT NULL DEFAULT true,
    PRIMARY KEY (note_id, source_id)
);
COMMENT ON TABLE note_source IS 'Chiusura delle fonti da cui una Nota dipende. Se una di queste cambia, l''esito della Nota si sospende.';
CREATE INDEX note_source_source_idx ON note_source (source_id);

CREATE TABLE note_state (
    id         bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    note_id    bigint NOT NULL REFERENCES note (id),
    state      text NOT NULL CHECK (state IN ('sola_consultazione', 'esito_automatico', 'sospesa', 'in_revisione')),
    since      timestamptz NOT NULL DEFAULT now(),
    reason     text,
    change_id  bigint
);
COMMENT ON TABLE note_state IS 'Storia degli stati di ogni Nota. Lo stato attuale e'' la riga piu'' recente.';
CREATE INDEX note_state_note_idx ON note_state (note_id, since DESC, id DESC);

CREATE TABLE active_ingredient (
    id   bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name text NOT NULL UNIQUE,
    atc  text
);
CREATE INDEX active_ingredient_trgm_idx ON active_ingredient USING gin (name gin_trgm_ops);

CREATE TABLE note_active_ingredient (
    note_id              bigint NOT NULL REFERENCES note (id),
    active_ingredient_id bigint NOT NULL REFERENCES active_ingredient (id),
    as_written           text NOT NULL,
    PRIMARY KEY (note_id, active_ingredient_id)
);

CREATE TABLE package (
    aic                  text PRIMARY KEY,
    active_ingredient_id bigint REFERENCES active_ingredient (id),
    name                 text NOT NULL,
    holder               text,
    reimbursement_class  text,
    public_price         numeric(10, 2),
    equivalence_group    text,
    note_id              bigint REFERENCES note (id),
    note_link_source_id  bigint REFERENCES source (id),
    list_version_id      bigint REFERENCES document_version (id)
);
COMMENT ON COLUMN package.note_id IS 'Abbinamento fra confezione e Nota: vuoto finche'' non c''e'' una fonte ufficiale che lo dia.';

-- ------------------------------------------------------------------ cambiamenti e revisione

CREATE TABLE change_event (
    id             bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    detected_at    timestamptz NOT NULL DEFAULT now(),
    source_id      bigint NOT NULL REFERENCES source (id),
    kind           text NOT NULL CHECK (kind IN ('contenuto_cambiato', 'fonte_scomparsa', 'fonte_nuova',
                                                 'atto_in_gazzetta', 'stato_nota_cambiato')),
    old_version_id bigint REFERENCES document_version (id),
    new_version_id bigint REFERENCES document_version (id),
    summary        text,
    state          text NOT NULL DEFAULT 'rilevato' CHECK (state IN (
                       'rilevato', 'in_analisi', 'proposta_pronta', 'approvato', 'pubblicato', 'senza_effetto')),
    closed_by      text,
    closed_at      timestamptz
);
COMMENT ON TABLE change_event IS 'Ogni cambiamento rilevato, dal momento in cui viene visto a quando viene chiuso da una persona.';
ALTER TABLE note_state ADD FOREIGN KEY (change_id) REFERENCES change_event (id);

CREATE TABLE change_event_note (
    change_id bigint NOT NULL REFERENCES change_event (id),
    note_id   bigint NOT NULL REFERENCES note (id),
    PRIMARY KEY (change_id, note_id)
);

CREATE TABLE interpretation (
    id             bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    note_id        bigint NOT NULL REFERENCES note (id),
    code           text NOT NULL UNIQUE,
    point          text NOT NULL,
    state          text NOT NULL DEFAULT 'aperta' CHECK (state IN ('aperta', 'decisa', 'superata')),
    chosen_reading text,
    rationale      text,
    signed_by      text,
    signed_at      timestamptz,
    CHECK (state <> 'decisa' OR (chosen_reading IS NOT NULL AND signed_by IS NOT NULL AND signed_at IS NOT NULL))
);
COMMENT ON TABLE interpretation IS 'Registro delle interpretazioni: punti ambigui dei testi e lettura scelta e firmata dal revisore clinico.';

CREATE TABLE rule_pack (
    id           bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    version      text NOT NULL UNIQUE,
    git_commit   text NOT NULL,
    sha256       char(64) NOT NULL,
    signature    text,
    published_at timestamptz,
    contains_dose_or_safety_rules boolean NOT NULL DEFAULT false,
    CHECK (published_at IS NULL OR NOT contains_dose_or_safety_rules)
);
COMMENT ON TABLE rule_pack IS 'Pacchetti di regole. Le regole vivono in git; qui c''e'' che cosa e'' stato pubblicato e quando.';
COMMENT ON COLUMN rule_pack.contains_dose_or_safety_rules IS 'Il vincolo impedisce di pubblicare un pacchetto con regole di dose o sicurezza sul paziente.';

CREATE TABLE rule_pack_note (
    rule_pack_id    bigint NOT NULL REFERENCES rule_pack (id),
    note_version_id bigint NOT NULL REFERENCES note_version (id),
    controls        jsonb NOT NULL,
    all_controls_green boolean NOT NULL,
    signed_by       text,
    signed_at       timestamptz,
    PRIMARY KEY (rule_pack_id, note_version_id)
);
COMMENT ON COLUMN rule_pack_note.controls IS 'Esito dei dieci controlli per quella versione della Nota.';

-- ------------------------------------------------------------------ coda dei lavori

CREATE TABLE job (
    id         bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    kind       text NOT NULL,
    payload    jsonb NOT NULL DEFAULT '{}',
    run_after  timestamptz NOT NULL DEFAULT now(),
    state      text NOT NULL DEFAULT 'in_coda' CHECK (state IN ('in_coda', 'in_corso', 'fatto', 'fallito')),
    attempts   integer NOT NULL DEFAULT 0,
    locked_at  timestamptz,
    last_error text
);
COMMENT ON TABLE job IS 'Lavori dell''ingestion (estrazione del testo, lettura ottica, analisi di un cambiamento, ricostruzione del sito). I processi li prendono con FOR UPDATE SKIP LOCKED.';
CREATE INDEX job_due_idx ON job (run_after) WHERE state = 'in_coda';

-- ------------------------------------------------------------------ regole nel database

-- Le versioni dei documenti non si cancellano e il loro contenuto non si riscrive.
CREATE FUNCTION document_version_guard() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF TG_OP = 'DELETE' THEN
        RAISE EXCEPTION 'document_version e'' a sola aggiunta';
    END IF;
    IF NEW.sha256 <> OLD.sha256 OR NEW.source_id <> OLD.source_id OR NEW.first_seen_at <> OLD.first_seen_at THEN
        RAISE EXCEPTION 'il contenuto di una versione non si modifica: registrarne una nuova';
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER document_version_guard BEFORE UPDATE OR DELETE ON document_version
    FOR EACH ROW EXECUTE FUNCTION document_version_guard();

CREATE FUNCTION source_check_guard() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'il registro dei controlli e'' a sola aggiunta';
END $$;
CREATE TRIGGER source_check_guard BEFORE UPDATE OR DELETE ON source_check
    FOR EACH ROW EXECUTE FUNCTION source_check_guard();

-- Stato attuale di ogni Nota: l'ultima riga scritta in note_state, che e' un registro a sola aggiunta.
CREATE VIEW note_current AS
SELECT n.id, n.code, n.title, n.area, n.legal_status, n.complexity,
       s.state, s.since AS state_since, s.reason AS state_reason,
       v.id AS version_id, v.valid, v.dates_verified
FROM note n
LEFT JOIN LATERAL (SELECT * FROM note_state ns WHERE ns.note_id = n.id ORDER BY ns.id DESC LIMIT 1) s ON true
LEFT JOIN note_version v ON v.note_id = n.id AND v.valid @> current_date;

-- Fonti da ricontrollare adesso: e' la domanda che l'ingestion fa al database.
CREATE VIEW source_due AS
SELECT * FROM source WHERE state = 'active' AND next_check_at <= now() ORDER BY next_check_at;

-- Note che dipendono da una fonte non verificata da troppo tempo: l'ultimo controllo riuscito e' piu' vecchio
-- della frequenza prevista piu' tre giorni. Una fonte irraggiungibile non e' un cambiamento, ma dopo questo
-- margine l'esito non puo' piu' dirsi verificato.
CREATE VIEW note_unverified AS
SELECT ns.note_id, s.id AS source_id, s.url, ok.last_ok, s.consecutive_failures
FROM note_source ns
JOIN source s ON s.id = ns.source_id AND s.state = 'active'
LEFT JOIN LATERAL (SELECT max(checked_at) AS last_ok FROM source_check c
                    WHERE c.source_id = s.id AND c.outcome <> 'unreachable') ok ON true
WHERE ns.binding AND (ok.last_ok IS NULL OR ok.last_ok + s.check_every + interval '3 days' < now());

-- Sospende l'esito delle Note con una fonte non verificata. La chiama l'ingestion a ogni passata.
CREATE FUNCTION suspend_unverified() RETURNS integer LANGUAGE plpgsql AS $$
DECLARE
    v_n integer;
BEGIN
    INSERT INTO note_state (note_id, state, reason)
    SELECT DISTINCT u.note_id, 'sospesa', 'una fonte da cui la Nota dipende non e'' verificata da troppo tempo'
      FROM note_unverified u JOIN note_current c ON c.id = u.note_id
     WHERE c.state = 'esito_automatico';
    GET DIAGNOSTICS v_n = ROW_COUNT;
    RETURN v_n;
END $$;

-- Apre un cambiamento: lo collega alle Note indicate, sospende l'esito di quelle che lo avevano
-- acceso e mette in coda l'analisi. La usano register_check e l'ingestion (atto nuovo in Gazzetta,
-- Nota abolita nell'elenco).
CREATE FUNCTION open_change(
    p_source_id bigint, p_kind text, p_note_ids bigint[], p_summary text DEFAULT NULL,
    p_old bigint DEFAULT NULL, p_new bigint DEFAULT NULL, p_at timestamptz DEFAULT now()
) RETURNS bigint LANGUAGE plpgsql AS $$
DECLARE
    v_change bigint;
    v_note   bigint;
BEGIN
    INSERT INTO change_event (detected_at, source_id, kind, old_version_id, new_version_id, summary)
    VALUES (p_at, p_source_id, p_kind, p_old, p_new, p_summary) RETURNING id INTO v_change;
    FOREACH v_note IN ARRAY coalesce(p_note_ids, '{}') LOOP
        INSERT INTO change_event_note (change_id, note_id) VALUES (v_change, v_note) ON CONFLICT DO NOTHING;
        INSERT INTO note_state (note_id, state, since, reason, change_id)
        SELECT v_note, 'sospesa', p_at, 'una fonte da cui la Nota dipende e'' cambiata', v_change
         WHERE (SELECT state FROM note_current WHERE id = v_note) = 'esito_automatico';
    END LOOP;
    INSERT INTO job (kind, payload) VALUES ('analizza_cambiamento', jsonb_build_object('change_id', v_change));
    RETURN v_change;
END $$;

-- Registra l'esito di un controllo. E' l'unico modo previsto per scrivere in source_check.
-- Se il contenuto e' cambiato o la fonte e' scomparsa: crea la nuova versione, apre un
-- cambiamento, lo collega alle Note che dipendono da quella fonte e ne sospende l'esito.
-- Una fonte irraggiungibile non apre cambiamenti: conta i tentativi falliti.
CREATE FUNCTION register_check(
    p_source_id bigint, p_outcome text, p_sha256 text DEFAULT NULL, p_bytes bigint DEFAULT NULL,
    p_storage_key text DEFAULT NULL, p_http_status integer DEFAULT NULL, p_detail text DEFAULT NULL,
    p_at timestamptz DEFAULT now()
) RETURNS bigint LANGUAGE plpgsql AS $$
DECLARE
    v_old     bigint;
    v_old_sha text;
    v_new     bigint;
    v_outcome text := p_outcome;
BEGIN
    SELECT id, sha256 INTO v_old, v_old_sha FROM document_version
     WHERE source_id = p_source_id ORDER BY last_seen_at DESC, id DESC LIMIT 1;

    IF p_outcome IN ('new', 'unchanged', 'changed') THEN
        IF p_sha256 IS NULL THEN
            RAISE EXCEPTION 'serve l''impronta del contenuto';
        END IF;
        IF v_old IS NULL THEN
            v_outcome := 'new';
        ELSIF v_old_sha = p_sha256 THEN
            v_outcome := 'unchanged';
        ELSE
            v_outcome := 'changed';
        END IF;
        IF v_outcome = 'unchanged' THEN
            UPDATE document_version SET last_seen_at = p_at WHERE id = v_old;
            v_new := v_old;
        ELSE
            INSERT INTO document_version (source_id, sha256, bytes, storage_key, first_seen_at, last_seen_at)
            VALUES (p_source_id, p_sha256, p_bytes, coalesce(p_storage_key, 'sha256/' || p_sha256), p_at, p_at)
            ON CONFLICT (source_id, sha256) DO UPDATE SET last_seen_at = excluded.last_seen_at
            RETURNING id INTO v_new;
        END IF;
    END IF;

    INSERT INTO source_check (source_id, checked_at, outcome, version_id, http_status, content_length, detail)
    VALUES (p_source_id, p_at, v_outcome, v_new, p_http_status, p_bytes, p_detail);

    IF v_outcome = 'unreachable' THEN
        UPDATE source SET last_checked_at = p_at, consecutive_failures = consecutive_failures + 1,
                          next_check_at = p_at + least(check_every, interval '6 hours')
         WHERE id = p_source_id;
        RETURN NULL;
    END IF;

    UPDATE source SET last_checked_at = p_at, consecutive_failures = 0, next_check_at = p_at + check_every,
                      last_changed_at = CASE WHEN v_outcome IN ('changed', 'not_found') THEN p_at ELSE last_changed_at END,
                      state = CASE WHEN v_outcome = 'not_found' THEN 'gone' ELSE state END
     WHERE id = p_source_id;

    IF v_outcome IN ('changed', 'not_found') AND NOT (SELECT is_index FROM source WHERE id = p_source_id) THEN
        RETURN open_change(p_source_id,
                           CASE WHEN v_outcome = 'changed' THEN 'contenuto_cambiato' ELSE 'fonte_scomparsa' END,
                           ARRAY(SELECT note_id FROM note_source WHERE source_id = p_source_id AND binding),
                           NULL, v_old, CASE WHEN v_outcome = 'changed' THEN v_new END, p_at);
    END IF;
    RETURN NULL;
END $$;
COMMENT ON FUNCTION register_check IS 'Registra un controllo. La sospensione degli esiti quando una fonte cambia e'' qui, nel database, non nel codice applicativo.';

-- Un esito automatico si accende solo se tutti i controlli sono verdi e c'e' una firma,
-- e solo se nessun cambiamento aperto tocca quella Nota.
CREATE FUNCTION note_state_guard() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF NEW.state = 'esito_automatico' THEN
        IF NOT EXISTS (
            SELECT 1 FROM rule_pack_note rpn
              JOIN rule_pack rp ON rp.id = rpn.rule_pack_id
              JOIN note_version nv ON nv.id = rpn.note_version_id
             WHERE nv.note_id = NEW.note_id AND nv.valid @> current_date
               AND rpn.all_controls_green AND rpn.signed_by IS NOT NULL AND rp.published_at IS NOT NULL) THEN
            RAISE EXCEPTION 'esito automatico non consentito: manca un pacchetto pubblicato, firmato e con i controlli verdi per la versione vigente';
        END IF;
        IF EXISTS (
            SELECT 1 FROM change_event_note cen JOIN change_event ce ON ce.id = cen.change_id
             WHERE cen.note_id = NEW.note_id AND ce.state NOT IN ('pubblicato', 'senza_effetto')) THEN
            RAISE EXCEPTION 'esito automatico non consentito: c''e'' un cambiamento aperto su una fonte della Nota';
        END IF;
    END IF;
    RETURN NEW;
END $$;
CREATE TRIGGER note_state_guard BEFORE INSERT ON note_state
    FOR EACH ROW EXECUTE FUNCTION note_state_guard();
