CREATE TABLE test_billing_gift_codes (
    code_hash varchar(64) PRIMARY KEY,
    redeemed_by uuid REFERENCES users(id) ON DELETE SET NULL,
    redeemed_at timestamptz,
    redeem_before timestamptz NOT NULL
);

CREATE TABLE test_billing_grants (
    user_id uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    source text NOT NULL,
    expires_at timestamptz NOT NULL,
    PRIMARY KEY (user_id, source)
);
