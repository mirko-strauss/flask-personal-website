-- Database schema for the personal website (PostgreSQL)

-- Admin users. "password" holds a werkzeug hash, never the plain password.
CREATE TABLE IF NOT EXISTS users (
    user_id  SERIAL PRIMARY KEY,
    username VARCHAR(100) NOT NULL,
    password TEXT         NOT NULL,
    email    VARCHAR(255) NOT NULL UNIQUE
);

-- Profile data. The app always uses the row with info_id = 1 (UPSERT).
CREATE TABLE IF NOT EXISTS personal_info (
    info_id   INTEGER PRIMARY KEY,
    full_name VARCHAR(255) NOT NULL,
    bio       TEXT,
    location  VARCHAR(255),
    email     VARCHAR(255),
    picture   TEXT  -- URL or base64 data URI, therefore TEXT
);

-- Projects shown on the homepage
CREATE TABLE IF NOT EXISTS projects (
    project_id   SERIAL PRIMARY KEY,
    project_name VARCHAR(255) NOT NULL,
    demo_url     VARCHAR(255),
    image        TEXT,  -- URL or base64 data URI, therefore TEXT
    description  TEXT
);
