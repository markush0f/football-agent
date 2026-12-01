BEGIN;

CREATE TABLE conversations (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE conversation_turns (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    conversation_id bigint NOT NULL REFERENCES conversations (id),
    user_message text NOT NULL,
    assistant_message text NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX conversation_turns_conversation_id_id_idx
    ON conversation_turns (conversation_id, id);

COMMIT;
