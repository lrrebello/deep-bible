CREATE DATABASE biblia_em_profundidade;

-- Execute os comandos abaixo conectado ao banco biblia_em_profundidade.
CREATE TABLE IF NOT EXISTS studies (
    id BIGSERIAL PRIMARY KEY,
    title VARCHAR(250) NOT NULL,
    passage_reference VARCHAR(250) NOT NULL,
    summary TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS theologians (
    id BIGSERIAL PRIMARY KEY,
    name VARCHAR(250) NOT NULL,
    period VARCHAR(120),
    biography TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS theological_traditions (
    id BIGSERIAL PRIMARY KEY,
    name VARCHAR(180) NOT NULL UNIQUE,
    description TEXT
);

CREATE TABLE IF NOT EXISTS commentary_sources (
    id BIGSERIAL PRIMARY KEY,
    author VARCHAR(250) NOT NULL,
    work_title VARCHAR(500) NOT NULL,
    edition VARCHAR(250),
    translator VARCHAR(250),
    publisher VARCHAR(250),
    publication_year INTEGER,
    volume VARCHAR(120),
    page_or_section VARCHAR(250),
    url_or_identifier TEXT,
    copyright_status VARCHAR(80),
    verification_status VARCHAR(40) NOT NULL DEFAULT 'needs_verification'
);

CREATE TABLE IF NOT EXISTS commentary_entries (
    id BIGSERIAL PRIMARY KEY,
    passage_reference VARCHAR(250) NOT NULL,
    theologian_id BIGINT REFERENCES theologians(id),
    tradition_id BIGINT REFERENCES theological_traditions(id),
    source_id BIGINT REFERENCES commentary_sources(id),
    content_type VARCHAR(40) NOT NULL,
    content TEXT NOT NULL,
    interpretive_position TEXT,
    editorial_note TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS biblical_places (
    id BIGSERIAL PRIMARY KEY,
    name VARCHAR(250) NOT NULL,
    modern_name VARCHAR(250),
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION,
    location_confidence VARCHAR(30) NOT NULL DEFAULT 'approximate',
    historical_note TEXT
);

CREATE TABLE IF NOT EXISTS biblical_routes (
    id BIGSERIAL PRIMARY KEY,
    title VARCHAR(250) NOT NULL,
    description TEXT,
    period_label VARCHAR(180),
    route_is_schematic BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS biblical_route_stops (
    id BIGSERIAL PRIMARY KEY,
    route_id BIGINT NOT NULL REFERENCES biblical_routes(id) ON DELETE CASCADE,
    place_id BIGINT NOT NULL REFERENCES biblical_places(id),
    stop_order INTEGER NOT NULL,
    passage_reference VARCHAR(250),
    note TEXT,
    UNIQUE(route_id, stop_order)
);
