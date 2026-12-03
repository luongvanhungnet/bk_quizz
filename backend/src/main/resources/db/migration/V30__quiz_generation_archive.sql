CREATE TABLE quiz_model_catalog (
    id varchar(160) PRIMARY KEY,
    label text NOT NULL,
    base_model text NOT NULL,
    training_description text NOT NULL,
    runtime_model text,
    runtime_status varchar(40) NOT NULL,
    artifact_sha256 varchar(64),
    provenance jsonb NOT NULL DEFAULT '{}'::jsonb,
    updated_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE quiz_generation_outputs (
    id uuid PRIMARY KEY,
    owner_id uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    quiz_id uuid REFERENCES quizzes(id) ON DELETE SET NULL,
    job_id uuid REFERENCES jobs(id) ON DELETE SET NULL,
    model_id varchar(160) NOT NULL,
    title text NOT NULL,
    origin text NOT NULL,
    raw_text text NOT NULL,
    parsed_questions jsonb NOT NULL DEFAULT '[]'::jsonb,
    parse_status varchar(40) NOT NULL,
    error_message text,
    metadata jsonb NOT NULL DEFAULT '{}'::jsonb,
    evidence_sha256 varchar(64) NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE(owner_id, evidence_sha256)
);
CREATE INDEX ix_quiz_generation_outputs_owner_created ON quiz_generation_outputs(owner_id,created_at DESC,id);
CREATE INDEX ix_quiz_generation_outputs_quiz ON quiz_generation_outputs(quiz_id,created_at DESC);
CREATE TABLE quiz_generation_artifact_sources (
    owner_id uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    artifact_path text NOT NULL,
    record_pointer text NOT NULL,
    output_id uuid NOT NULL REFERENCES quiz_generation_outputs(id) ON DELETE CASCADE,
    file_sha256 varchar(64),
    PRIMARY KEY(owner_id,artifact_path,record_pointer)
);
