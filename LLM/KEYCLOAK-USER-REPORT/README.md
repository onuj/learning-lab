# Keycloak user report

A Python script that reads the users of a Keycloak realm through the admin API, flags accounts that need attention (disabled, setup not finished, no email), and asks a local LLM to explain the risk of each finding and suggest a next step.

## How it works

1. Gets a token from Keycloak as its own client (client-credentials grant). No person logs in.
2. Calls the admin users API with that token. Keycloak returns a list of users, each one a dictionary.
3. `flag_user` checks one user and returns a list of flags. The main loop runs it for every user and builds a finding line for each user that has at least one flag.
4. `summarise` sends the finding lines to the LLM through an OpenAI-compatible `/chat/completions` endpoint, with a system prompt that says what to write.
5. Prints two labelled sections: the findings, then the model's summary.

```text
FINDINGS (computed by the script):
  bob.contractor: setup not finished
  carol.left: disabled
  svc-backup: no email, so no owner to contact

SUMMARY (written by the model, check against the findings):
  ...
```

## What the model does and doesn't do

The script decides which accounts are flagged. That part is plain Python, so it gives the same answer on every run and can be tested.

The model only writes the wording: why each finding is a risk and what to do next. It never sees the full user records, only the finding lines, and it cannot add or remove a finding. The output labels which section came from where, so a reader can check the summary against the facts above it.

## Run it

Needs [uv](https://docs.astral.sh/uv/). The script's header lists its one dependency (`requests`), and `uv run` installs it on first use.

Required variables:

```bash
export KC_CLIENT_SECRET="<client secret>"
export LLM_API_KEY="<model server key>"
export LLM_URL="https://your-model-server/v1"
```

Read the two secrets from a password store rather than typing them, since typed values end up in shell history.

Optional variables, each with a default in the code:

| Variable | Default |
|---|---|
| `KC_URL` | `http://localhost:8081` |
| `KC_REALM` | `ops` |
| `KC_CLIENT_ID` | `user-report` |
| `LLM_MODEL` | `qwen3.6` |

Then:

```bash
uv run user_report.py
```

## Keycloak setup

Create a client in the realm for this script:

- Client authentication on, service accounts roles on. Standard flow and direct access grants off, because no person logs in through this client.
- Service account role `view-users` (from the `realm-management` client). Read only.
- Client scope `kc-admin-api` added as a default scope. Recent Keycloak versions (26.8.2 and later, as far as I could confirm) answer the admin API with `401` without it, even when the role is right.

## Limits

- The model's text is advice, not fact. Told not to invent anything, it still described a disabled account as belonging to a departed employee, a guess from the username. The account it calls most urgent can also change between runs.
- No last-login check. Keycloak keeps login times in events, which are off by default, so the user record has nothing to read.
- Reads at most 500 users in one call, with no paging.
- Usernames go into the prompt as they are. A hostile username could try to steer the model; the system prompt tells it to treat findings as data, which lowers the risk without removing it.
