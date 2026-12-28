# Requirements Document

## Introduction

`triage.py` today calls the model twice per ticket (once for `category`, once for `priority`) and prints the raw ticket text to stdout. This feature replaces that logic with a single-pass classifier that issues exactly one `invoke` call per valid ticket, extracts exactly three fields from the model response, rejects any model response that contains extra or unexpected fields, suppresses raw ticket text and draft response text from all logs and DynamoDB, enforces blank-input fast-fail, and injects `requiresHumanReview: true` into every successful Classification result so that callers know to route the result to a human before acting on it. The `requiresHumanReview` field is set by the Classifier, not by the model. Human review itself is a manual activity that takes place outside this API; the Classifier neither triggers, stores, nor sends the review. A pytest acceptance suite must accompany the implementation.

## Glossary

| Term | Definition |
|---|---|
| **Classifier** | The updated `triage` function in `triage.py` that produces a Classification result. |
| **Ticket** | A string submitted by a caller representing a support request. |
| **Blank ticket** | A ticket whose value is `None`, the empty string `""`, or a string containing only whitespace. |
| **Valid ticket** | Any ticket that is not a blank ticket. |
| **invoke** | A callable passed to `triage` that accepts a prompt string and returns a dict containing exactly the keys `"category"`, `"priority"`, and `"suggestedResponse"`. Any other key in the response is considered an extra field. |
| **Model response** | The dict returned by `invoke`. It must contain exactly `"category"`, `"priority"`, and `"suggestedResponse"` and no other keys. |
| **Classification result** | A dict with exactly the keys `"category"`, `"priority"`, `"suggestedResponse"`, and `"requiresHumanReview"` returned by the Classifier after the Classifier injects `"requiresHumanReview": true`. |
| **Draft response** | The value of the `"suggestedResponse"` key in the Classification result. It is a proposed reply to the ticket author and is treated as sensitive. |
| **requiresHumanReview** | A boolean field injected by the Classifier (not the model) into every successful Classification result. Its value is always `true`. It signals to the caller that a human must review the result before it is acted upon. |
| **Human review** | A manual activity performed outside the Classifier in which a human inspects the Classification result. The Classifier signals that review is needed via `requiresHumanReview`; it does not trigger, store, approve, or transmit the review. |
| **Log** | Any output written to stdout, stderr, a Python logger attached to the root logging hierarchy, or any DynamoDB table reachable at runtime. |
| **Single-pass** | Exactly one call to `invoke` per valid ticket, regardless of how many fields are extracted from the response. |

## Requirements

### Requirement 1: Single-pass model invocation

**User Story:** As a caller of `triage`, I want all classification fields returned from one model call, so that the number of `invoke` calls per ticket drops from two to one.

#### Acceptance Criteria

1.1 WHEN `triage` is called with a valid ticket, THE Classifier SHALL call `invoke` exactly once.

1.2 WHEN `invoke` returns a dict containing exactly `"category"`, `"priority"`, and `"suggestedResponse"`, THE Classifier SHALL extract all three fields from that single response dict.

1.3 WHEN `triage` is called with a valid ticket, THE Classifier SHALL return a Classification result whose `"category"`, `"priority"`, and `"suggestedResponse"` values each equal the corresponding value returned by `invoke`.

1.4 IF the dict returned by `invoke` contains any key other than `"category"`, `"priority"`, or `"suggestedResponse"`, THEN THE Classifier SHALL raise a `ValueError` and SHALL NOT return a Classification result.

---

### Requirement 2: Blank-input fast-fail

**User Story:** As a caller of `triage`, I want an immediate error when I pass a blank ticket, so that no `invoke` call is made for unusable input.

#### Acceptance Criteria

2.1 WHEN `triage` is called with a blank ticket, THE Classifier SHALL raise a `ValueError` before calling `invoke`.

2.2 WHEN `triage` is called with a blank ticket, THE Classifier SHALL call `invoke` zero times.

2.3 WHEN `triage` is called with `None` as the ticket, THE Classifier SHALL raise a `ValueError` before calling `invoke`.

---

### Requirement 3: No sensitive text in logs or DynamoDB

**User Story:** As a data-privacy stakeholder, I want raw ticket text and draft response text kept out of all logs and DynamoDB, so that sensitive support content is never inadvertently persisted or exposed.

#### Acceptance Criteria

3.1 WHEN `triage` is called with a valid ticket, THE Classifier SHALL NOT write the ticket string to stdout or stderr.

3.2 WHEN `triage` is called with a valid ticket, THE Classifier SHALL NOT write the ticket string to any logger attached to the root logging hierarchy.

3.3 WHEN `triage` is called with a valid ticket, THE Classifier SHALL NOT write the ticket string to any DynamoDB table.

3.4 WHEN `triage` is called with a valid ticket, THE Classifier SHALL NOT write the `suggestedResponse` string to stdout, stderr, or any logger attached to the root logging hierarchy.

3.5 WHEN `triage` is called with a valid ticket, THE Classifier SHALL NOT write the `suggestedResponse` string to any DynamoDB table.

3.6 WHEN `triage` is called with a blank ticket, THE Classifier SHALL NOT write the ticket string to stdout or stderr.

---

### Requirement 4: Human-review signal

**User Story:** As a support operations manager, I want every successful Classification result to carry `requiresHumanReview: true`, so that callers always know they must route the result to a human before acting on it.

#### Acceptance Criteria

4.1 WHEN `invoke` returns a valid Model response, THE Classifier SHALL add `"requiresHumanReview": true` to the Classification result before returning it.

4.2 THE Classifier SHALL set `"requiresHumanReview"` to `true` for every successful Classification result, regardless of the content of the Model response.

4.3 IF the Model response contains the key `"requiresHumanReview"`, THEN THE Classifier SHALL raise a `ValueError` (covered by criterion 1.4) and SHALL NOT return a Classification result.

4.4 THE Classifier SHALL NOT trigger, store, approve, or transmit a human-review action.

4.5 THE Classifier SHALL NOT accept or invoke a review callback.

---

### Requirement 5: Pytest acceptance suite

**User Story:** As a developer, I want a runnable pytest suite that verifies all functional requirements without real model or cloud calls, so that CI can pass fully offline.

#### Acceptance Criteria

5.1 THE acceptance suite SHALL use only synthetic fixtures and SHALL NOT make network calls or import cloud SDKs.

5.2 WHEN the acceptance suite is executed with `pytest`, THE suite SHALL contain at least one test verifying Requirement 1 (single `invoke` call per valid ticket and all three model fields propagated into the Classification result).

5.3 WHEN the acceptance suite is executed with `pytest`, THE suite SHALL contain at least one test verifying Requirement 2 (blank input raises `ValueError` and `invoke` is not called).

5.4 WHEN the acceptance suite is executed with `pytest`, THE suite SHALL contain at least one test verifying Requirement 3 (ticket string and `suggestedResponse` string absent from stdout and stderr).

5.5 WHEN the acceptance suite is executed with `pytest`, THE suite SHALL contain at least one test verifying that the Classifier injects `"requiresHumanReview": true` into every successful Classification result (Requirement 4.1 and 4.2).

5.6 WHEN the acceptance suite is executed with `pytest`, THE suite SHALL contain at least one test verifying that a Model response containing an extra field (including `"requiresHumanReview"`) causes the Classifier to raise a `ValueError` (Requirement 1.4 and 4.3).

5.7 WHEN the acceptance suite is executed with `pytest`, THE suite SHALL contain at least one test verifying that the Classifier does not accept a review callback (Requirement 4.5).
