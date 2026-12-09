CREATE TABLE quiz_rubric_reviews (
    quiz_id uuid NOT NULL REFERENCES quizzes(id) ON DELETE CASCADE,
    content_revision varchar(64) NOT NULL,
    rubric_version varchar(16) NOT NULL,
    version integer NOT NULL,
    questions jsonb NOT NULL,
    scores jsonb NOT NULL,
    final_score numeric(5,2),
    finalized_at timestamptz,
    PRIMARY KEY (quiz_id, content_revision, rubric_version)
);
