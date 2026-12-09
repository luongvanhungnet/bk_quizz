# BKQuiz customer pilot acceptance

Use synthetic teaching materials and test accounts for the acceptance run. Record
the deployment revision, environment, time, devices, expected class size, and
observed results. Keep credentials and student data out of the evidence.

On December 8, 2026 the supplied Vercel deployment returned HTTP 503 with
`DEPLOYMENT_PAUSED` for the homepage, pricing, and registration routes.
Live workflow acceptance is pending a reachable deployment.

## Classroom workflow

1. Register a teacher and two students. Open the verification emails and check
   that verification and reset links return to the intended deployment.
2. Create two classrooms. Place each student in only one class. From the wrong
   account, verify that the other class's assignment, attempt, and private
   attachment cannot be accessed, including through a copied URL.
3. Upload a text-layer PDF. Wait for indexing. Generate a draft with the
   configured model and inspect its source, correct answer, and distractors.
   Verify that the teacher can correct the draft before publishing.
4. Repeat authoring with manual entry and XLSX import when generation is
   unavailable. On the test environment, force an upstream timeout and check
   that the job surfaces failure and can be retried. Verify that retries
   preserve accepted questions and do not create duplicates.
5. Assign the reviewed quiz. On a phone and a desktop, save answers, reconnect
   after dropping the connection, and submit. Verify the recorded grade and the
   configured answer-release policy from both roles.
6. Simulate simultaneous submissions with one disposable test account and
   attempt per expected student. Repeat one request with the same idempotency
   key. Check response errors, grade count, answer count, and submission latency
   against the expected class size and target agreed with the pilot teacher.

## Recovery and operations

Use the [production hardening guide](09-production-hardening.md) for the
isolated restore drill. Restore the database and a matching set of private
files and vector data. Open a restored quiz, verify an attachment checksum,
retrieve an indexed source, and compare a sample of grades. Record the age
of the recovered data and elapsed restore time. Trigger a staging alert
and confirm the person responsible receives it.

## Customer communication and data handling

Confirm the operator's identity and monitored contact before publishing
customer-facing terms and privacy notices. State what is stored and which
providers receive files, extracted text, or prompts under the deployed
configuration. Confirm actual retention periods for files, backups, and
provider records before promising a deletion deadline.

The current account-deletion request disables the account, revokes refresh
sessions, and queues a cancellation email. The scheduled job anonymizes the
account after the 30-day waiting period. It does not itself purge uploaded
objects, RAG indexes, or classroom records. Verify the live scheduled job
with disposable test data and have the operator decide which linked records
must be deleted, retained, or anonymized. Publish only the behavior verified
for the deployment.

## Release decision

Begin with one teacher and a low-stakes session after the classroom,
isolation, AI fallback, and recovery checks have passed. Confirm the
teacher's invitation, date, and support coverage with the operator.
For a paid release, confirm payment provider, prices, currency, plan
limits, and cancellation policy before enabling checkout. Verify paid
entitlements server-side and exercise the provider's test payment,
failure, cancellation, and webhook retry flows.

## Local billing simulation

Use a disposable PostgreSQL database. Start Spring with the `test-billing`
profile, Flyway enabled, and `WORKER_ENABLED=false` to avoid email delivery.
Start Vite with `VITE_TEST_BILLING_ENABLED=true`. The pricing page links to
the authenticated billing screen. Spring excludes the test endpoint when
`prod` or `production` is active.

Register dedicated teacher and student test accounts. An operator can
seed the verified state directly in the disposable database. Log in again
and check `GET /api/users/me/profile` for `emailVerified: true`.

```sql
UPDATE users
SET email_verified_at = CURRENT_TIMESTAMP
WHERE email IN ('teacher@example.test', 'student@example.test')
  AND email_verified_at IS NULL;
```

For a gift code, generate a random value, give the original only to the
tester, and insert its lowercase SHA-256 hex digest. The original code
is never stored. Use a different code for each recipient.

```sql
INSERT INTO test_billing_gift_codes (code_hash, redeem_before)
VALUES ('<64-character lowercase SHA-256 hex digest>',
        CURRENT_TIMESTAMP + INTERVAL '7 days');
```

The simulation and a successful gift-code claim each grant 30 days of
test Pro from the time of the grant. The active expiry is the latest
expiry among grants. Checkout retry and gift-code retry by the original
recipient are idempotent. A different recipient cannot redeem a used
code. Existing feature quotas stay in effect because production paid-plan
features and limits have not been defined. The simulation collects no
payment details and requires no payment-provider credentials.

Local smoke evidence on December 8, 2026: Flyway reached V33 on a
disposable PostgreSQL 17 database. Teacher and student registration,
database-seeded verification, and authenticated profile checks passed.
Checkout and gift grants survived retries. Two simultaneous claims by
different accounts produced one success and one rejection, with exactly
one persisted grant for that code. A teacher published a manual quiz,
assigned it to a class, and a student saved and submitted a correct
answer. Retrying the submission returned the stored 1/1 grade with
answers hidden and one persisted answer. A PostgreSQL dump restored into
a separate database contained the expected grant rows and grade.
Twelve parallel submissions from separate student accounts all returned
the correct grade with answers hidden in a 278 ms local batch.
Hosted, phone, AI provider, alert delivery, object and vector restore,
and production-sized load checks still need a running target.
