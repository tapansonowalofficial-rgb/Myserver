# TALORA system architecture

## Product boundary

TALORA is an independent communication product. It is not part of LIFE OS or VOXERA. The current repository contains a static marketing site and a small FastAPI foundation only.

## Target architecture

- Web client: Next.js + TypeScript when the authenticated product workspace is implemented.
- Android client: Kotlin + Jetpack Compose.
- Real-time media: WebRTC, initially evaluated through LiveKit.
- Backend API: Python + FastAPI.
- Speech pipeline: streaming speech recognition, translation and speech synthesis, evaluated per language pair.
- Data: PostgreSQL for users, rooms, consent records and metadata; Redis for ephemeral coordination; S3-compatible object storage for consented media.
- Notifications: Firebase Cloud Messaging for Android and web push where appropriate.

## Media and language flow

1. A participant joins an authenticated TALORA room.
2. Each participant publishes an individual WebRTC audio track.
3. The media service routes tracks to authorized participants.
4. A separate speech pipeline produces timestamped partial and confirmed transcript segments.
5. Translation is generated from the source segment, preserving source language, target language, speaker, timestamps and confidence metadata.
6. Optional speech synthesis delivers translated audio to the receiving participant.
7. The UI distinguishes provisional, confirmed and corrected transcript text. It must not silently overwrite the source transcript.

The system must optimize latency while measuring end-to-end delay and language-specific quality. It must never promise zero delay or perfect transcription.

## Recording and meeting intelligence

- Recording is off by default until the consent flow is implemented.
- Every participant must receive a clear recording indicator and consent information.
- Store consent events and recording metadata separately from media.
- Provide access, export and deletion workflows.
- Summaries, decisions and action items should link to transcript timestamps and speakers.
- Never present generated summaries as verbatim transcript.

## Mobile calling boundary

Android app-to-app VoIP calls are in scope. Capturing arbitrary SIM/cellular call audio from another app is not a supported assumption. PSTN/SIP calling would require a compliant telephony provider integration and its own user disclosures.

## Current implementation

- Static marketing website and demo workspace.
- FastAPI health endpoints.
- Platform status endpoint.
- Dockerfile and environment template.

## Not implemented yet

Authentication, database, room lifecycle, WebRTC tokens, calls, camera/microphone access, live ASR, translation, TTS, recording, transcript storage, AI summaries, payments and notifications.
