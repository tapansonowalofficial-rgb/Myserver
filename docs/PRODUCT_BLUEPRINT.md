# TALORA Product Blueprint

TALORA is an independent communication platform designed to make voice and video conversations more useful across languages. It is not an extension of LIFE OS or VOXERA.

## Product promise

Help people communicate across language differences, then preserve the useful context of conversations—with clear consent and control.

## Target users

- Individuals and families communicating across languages.
- Distributed teams and international businesses.
- Customer support and service teams.
- Education, training and professional collaboration.
- Organizations that need meeting records and follow-up workflows.

Initial launch should focus on app-to-app calls and scheduled meetings. PSTN/cellular calling is a separate provider-led capability and must not be implied as universal Android call interception.

## Product pillars

### 1. Connect
- One-to-one voice calls.
- One-to-one video calls.
- Group meetings.
- Join links, invitations and waiting rooms.
- Participant roles and moderation.
- Screen sharing where platform support permits.
- Device selection and network-quality indicators.

### 2. Understand
- Streaming speech recognition.
- Two-way translation.
- Optional translated speech playback.
- Original and translated captions.
- Language auto-detection only when confidence is adequate.
- User-selectable language glossary.
- Speaker-aware transcript segments.
- Clear interim, confirmed and corrected transcript states.

### 3. Remember
- Explicitly consented recordings.
- Transcript archive.
- Search by authorized participants, date and phrase.
- Meeting summaries.
- Decisions, tasks and follow-up suggestions.
- Timestamp links from generated insights to the source transcript.
- Export, deletion and retention controls.

### 4. Control
- Account and session security.
- Device and permission management.
- Participant-level recording consent.
- Visible recording indicator.
- Data export and deletion.
- Retention configuration.
- Organization-level policy controls in a later release.

## Core user journeys

### First launch
1. Explain the product and privacy model.
2. Create account or sign in.
3. Select preferred language and optional translation languages.
4. Explain microphone, camera and notification permissions at the moment they are needed.
5. Run a device and network check.
6. Enter the home workspace.

### Start a translated call
1. Select a contact or create a private invitation.
2. Choose source and target languages or enable supported detection.
3. Confirm microphone and speaker devices.
4. Establish an encrypted real-time media session.
5. Show connection state and participant identity.
6. Stream audio to the speech pipeline with clear processing status.
7. Deliver original captions and translated captions as distinct tracks.
8. Let each participant control translated voice playback.
9. End the call and show only the records permitted by the session's consent and retention settings.

### Host a meeting
1. Create a meeting with title, schedule and access policy.
2. Invite participants.
3. Admit participants through waiting room and role checks.
4. Configure languages and interpretation.
5. Request and record consent before recording starts.
6. Display a persistent recording indicator while active.
7. Stop recording and finalize processing.
8. Generate transcript and meeting intelligence only after processing succeeds.
9. Link summary items to their transcript evidence.

### Find a previous decision
1. Search authorized meeting history.
2. Filter by date, participant, language or meeting.
3. Open the relevant transcript segment.
4. Inspect the original statement and translation.
5. Review the linked summary or action item.
6. Export or delete according to permissions.

## Information architecture

- Home: overview, quick actions and recent activity.
- Calls: contacts, call history and active call.
- Meetings: schedule, rooms and meeting details.
- Interpreter: language setup and translation preferences.
- Archive: transcripts and consented recordings.
- Intelligence: summaries, decisions and action items.
- Contacts: people, teams and invitations.
- Settings: account, devices, language, privacy and security.

## Data model direction

Core entities:
- User
- Organization
- Membership
- DeviceSession
- Contact
- Conversation
- ConversationParticipant
- Room
- RoomRole
- MediaSession
- LanguagePreference
- Transcript
- TranscriptSegment
- TranslationSegment
- Recording
- ConsentEvent
- Summary
- Decision
- ActionItem
- AuditEvent

Every conversation-scoped record must have an authorization boundary. Do not expose room, recording, transcript or participant data by guessing an identifier.

## Technical architecture

- Web client: Next.js + TypeScript.
- Android client: Kotlin + Jetpack Compose.
- API: FastAPI.
- Real-time media: WebRTC via LiveKit.
- Relational persistence: PostgreSQL.
- Ephemeral coordination and rate limits: Redis.
- Object storage: S3-compatible private buckets.
- Push: Firebase Cloud Messaging.
- Speech pipeline: provider abstraction for streaming ASR, translation and TTS.
- Observability: structured logs, metrics, traces and error reporting.

Provider integrations must be replaceable behind interfaces. Provider credentials belong only in managed server-side secrets.

## Reliability requirements

- Reconnect and retry states must be visible.
- Use idempotency for room creation and post-processing jobs.
- Handle duplicate, delayed and out-of-order transcript events.
- Keep original speech text immutable; corrections create new versions.
- Record language/model/provider metadata for debugging and quality analysis.
- Measure end-to-end latency, translation quality, packet loss, jitter and call drop rate.
- Degrade gracefully when translation is unavailable; the underlying call should not necessarily end.
- Never claim zero latency or perfect translation.

## Privacy and trust requirements

- Recording off by default.
- Obtain and persist participant consent before recording.
- Show a persistent recording indicator.
- Enforce authorization on every API and media operation.
- Use private object storage and short-lived access URLs.
- Provide retention, export and deletion workflows.
- Minimize transcript and audio retention.
- Separate operational logs from sensitive transcript content.
- Document subprocessors and data-processing regions before public launch.

## Release gates

A feature is not launch-ready until it has:
1. A complete user flow.
2. Server-side authorization.
3. Unit and integration tests.
4. Error and empty states.
5. Accessibility review.
6. Mobile and desktop verification where applicable.
7. Observability and operational documentation.
8. Privacy and data-retention review.
9. Honest capability labeling in product UI and marketing.

## Delivery sequence

### Phase 0 — Product and design foundation
- Lock tokens, navigation and interaction standards.
- Map user journeys and capability states.
- Audit current static site and preserve working behavior.

### Phase 1 — Application foundation
- Introduce typed API contracts.
- Implement authentication and session management.
- Add PostgreSQL schema and migrations.
- Establish organization and conversation authorization.
- Build responsive authenticated workspace.

### Phase 2 — Real-time calling
- Create authorized room lifecycle.
- Issue short-lived media tokens only after authentication and room authorization.
- Implement one-to-one audio calls.
- Add device selection, connection recovery and call quality metrics.

### Phase 3 — Translation
- Add streaming speech recognition and translation.
- Implement original and translated caption tracks.
- Add translated speech playback and language preferences.
- Evaluate quality and latency for supported language pairs.

### Phase 4 — Video and meetings
- Add video, group rooms, roles, invitations and moderation.
- Add screen sharing where supported.
- Add consent-gated recording.

### Phase 5 — Conversation intelligence
- Finalize transcript processing.
- Add searchable archive.
- Generate timestamp-grounded summaries, decisions and action items.
- Add export and deletion workflows.

### Phase 6 — Production readiness
- Load, security and privacy testing.
- Monitoring, incident response and backups.
- Android release hardening and web deployment.
- Controlled beta, feedback and staged rollout.

## Current implementation truth

The existing repository contains a static marketing site, an interactive sample workspace and a FastAPI health/status scaffold. These are foundations only. Authentication, persistent user data, real calls, speech recognition, translation, recording, transcript search and AI meeting intelligence remain unimplemented until built and tested.
