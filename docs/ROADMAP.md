# TALORA implementation roadmap

## Stage 0 — Foundation (current)
- [x] Brand and responsive marketing website
- [x] Interactive workspace concept with clearly marked sample data
- [x] FastAPI service skeleton and health endpoints
- [x] Container and environment templates
- [x] Architecture and security notes

## Stage 1 — Production application foundation
- [ ] Confirm private repository strategy before storing sensitive product code
- [ ] Implement authentication, user profiles and sessions
- [ ] PostgreSQL schema, migrations and authorization model
- [ ] Workspace shell and responsive application navigation
- [ ] Automated tests, CI and deployment environments

## Stage 2 — App-to-app voice
- [ ] LiveKit room lifecycle and scoped token service
- [ ] Android and web audio rooms
- [ ] Call controls, reconnect handling and network-quality telemetry
- [ ] Device permissions and clear call-state UI

## Stage 3 — Live interpretation
- [ ] Streaming ASR evaluation by language pair
- [ ] Partial and confirmed transcript model
- [ ] Translation service with timestamps and confidence metadata
- [ ] Optional translated speech output
- [ ] Latency and quality benchmarks under real network conditions

## Stage 4 — Video and meetings
- [ ] Video rooms and group participant layout
- [ ] Screen sharing where supported
- [ ] Meeting scheduling and invitations
- [ ] Consent-led recording with visible indicators

## Stage 5 — Meeting intelligence
- [ ] Speaker-attributed searchable transcripts
- [ ] Timestamp-grounded summaries
- [ ] Decisions, tasks and follow-up extraction
- [ ] User export and deletion controls

## Stage 6 — Production readiness
- [ ] Load, latency, quality and recovery testing
- [ ] Security review and privacy/legal review
- [ ] Observability, incident response and backups
- [ ] Accessibility, localization and app-store release checks

## Quality principles

No claim of 100% transcription accuracy or zero delay. Measure word error rate, translation quality, end-to-end latency, reconnect success, and human correction rates for each supported language pair.
