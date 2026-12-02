# TALORA Design System

Status: product design specification  
Scope: TALORA web and Android products  
Principle: premium clarity over decorative complexity.

## 1. Experience principles

1. **Human first:** the active conversation is always the visual priority.
2. **Meaning is visible:** original speech, translated speech and transcript confidence/state must never be confused.
3. **Calm power:** use depth, motion and light to communicate hierarchy, not as decoration.
4. **Trust is part of the interface:** consent, recording, permissions and data controls are visible and understandable.
5. **One system, two platforms:** web and Android share tokens and interaction principles while respecting platform conventions.

## 2. Brand palette

| Token | Value | Use |
|---|---|---|
| Obsidian | #070A12 | Primary application background |
| Midnight | #0B1020 | Secondary background |
| Panel | #101728 | Main surfaces |
| Elevated panel | #15213A | Dialogs, active surfaces |
| Electric blue | #5A8DFF | Primary action and focus |
| Signal cyan | #64D9FF | Live audio and active interpretation |
| Crimson | #FF4C68 | End call, destructive action, recording warning |
| Ultraviolet | #9D82FF | AI and intelligence accent |
| Success | #56DDB0 | Connected, completed and healthy states |
| Text primary | #F3F6FF | Main text |
| Text secondary | #A2AEC5 | Supporting text |
| Text muted | #71809B | Metadata |
| Border | rgba(153,177,220,.14) | Quiet separation |

Color must not be the only carrier of meaning. Pair status colors with labels and icons. Crimson is reserved for destructive or urgent states, never routine decoration.

## 3. Typography

- Display: Manrope, 600–800.
- Interface: DM Sans, 400–700.
- Use a clear type scale: 12, 14, 16, 20, 24, 32, 40, 56.
- Body copy should remain comfortably readable; avoid tiny uppercase text for essential information.
- Use tabular numerals for timers, durations and live metrics.

## 4. Surfaces and depth

- Base surfaces are opaque enough to preserve text contrast.
- Glass effects are reserved for floating controls, overlays and selected hero moments.
- Standard card radius: 14–18px; controls: 9–12px; pills: fully rounded.
- Borders are subtle; active focus uses a visible electric-blue ring.
- Shadows should be broad and restrained, not stacked into muddy halos.
- Avoid placing essential text over busy gradients or animation.

## 5. Motion language

| Motion | Guidance |
|---|---|
| Page transitions | 180–260ms, ease-out |
| Hover / press | 120–180ms |
| Dialog entry | 180–220ms, slight scale and fade |
| Audio waveform | Reactive to actual audio amplitude only |
| Connection state | Explicit connecting, connected, reconnecting and failed states |
| Ambient background | Very slow and low contrast; never compete with content |

Respect `prefers-reduced-motion`. Never simulate a live waveform, recording indicator, connected state or participant activity when the underlying capability is not active.

## 6. Core application shell

### Desktop
- Left navigation rail: 248px expanded, 76px collapsed.
- Main workspace: flexible, max content width 1600px.
- Context panel: optional 300–360px.
- Header: workspace title, global search, connection/notification state and profile.
- Keep active call controls reachable without scrolling.

### Mobile
- Bottom navigation for primary destinations.
- Full-screen call and meeting experiences.
- Sheets for secondary settings and participant details.
- Minimum touch target: 44 × 44 CSS px.
- Avoid desktop sidebars compressed into narrow columns.

## 7. Navigation map

- Home
- Calls
- Meetings
- Interpreter
- Conversation archive
- Intelligence
- Contacts
- Devices
- Settings and privacy

Global search should search only content the signed-in user is authorized to access.

## 8. Screen specifications

### Home
- Primary action: Start call / Create meeting.
- Upcoming meetings and recent conversations.
- Recent contacts and language shortcuts.
- Service status and device readiness.
- Empty states explain the next useful action.

### Call room
- Participant identity and connection quality.
- Microphone, camera, speaker/device, screen share and end-call controls.
- Interpreter controls: source language, target language, voice output and captions.
- Original and translated captions visually distinct.
- Clear reconnecting and degraded-network states.
- Recording controls only appear when the feature is enabled and consent state is satisfied.

### Interpreter
- Source and target language selectors.
- Input/output audio route.
- Original transcript and translated transcript side by side on desktop; stacked on mobile.
- Transcript state labels: interim, confirmed, corrected.
- Preserve the original transcript when corrections are applied.
- Translation glossary and pronunciation preferences.

### Meetings
- Schedule, join, invite, waiting room and participant roles.
- Meeting detail page with agenda and access policy.
- Post-meeting notes only when source transcript exists and user has permission.

### Conversation archive
- Search, date filters, participant filters and language filters.
- Each record displays recording/ transcript availability separately.
- Export, delete and retention controls.
- No hidden recording or indefinite retention defaults.

### Intelligence
- Summary, decisions, tasks and follow-ups.
- Every generated claim links to transcript timestamps and speaker attribution where available.
- Clearly label uncertain or inferred items.
- Never invent decisions, owners or deadlines.

### Settings and privacy
- Account, sessions, connected devices and security.
- Audio/video device preferences.
- Language and voice preferences.
- Recording consent and retention.
- Data export, deletion and notification settings.

## 9. Component standards

- Buttons: primary, secondary, tertiary, destructive; clear disabled/loading states.
- Inputs: persistent labels, inline validation and accessible error messages.
- Status chips: text plus icon; never color-only.
- Dialogs: explicit title, consequence and cancel path.
- Toasts: brief confirmation, not the only place errors are communicated.
- Skeletons: match final layout and avoid layout shift.
- Empty states: explain what is missing and how to proceed.

## 10. Accessibility and quality

- Target WCAG 2.2 AA contrast and keyboard operation.
- Visible focus states and semantic headings.
- Screen-reader labels for all icon-only controls.
- Captions must be resizable and support high contrast.
- Respect reduced motion and system font scaling.
- Test narrow mobile screens, landscape, tablet and desktop.
- Do not rely on flags alone to identify languages; show language names.

## 11. Honest capability states

Every feature must be one of:
- Available: implemented and verified in the current environment.
- Beta: implemented with known limitations.
- Coming soon: not yet available.
- Unavailable: blocked or not configured.

A visual prototype must never present sample data as a live call, live translation, real recording or actual AI analysis.
