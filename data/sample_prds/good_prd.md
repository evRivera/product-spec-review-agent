# PRD: Saved Searches — Job Board

**Author:** Sarah Chen, PM  
**Status:** Draft  
**Last Updated:** 2026-06-15  
**Target Release:** Q3 2026

---

## Problem Statement

Job seekers on our platform spend an average of 23 minutes per session manually re-entering the same search criteria (role, location, salary range, job type) every time they visit. Our exit survey data (n=1,200) shows this repetition is the #2 reason users switch to competitor platforms. We need to let users save and reuse search configurations to reduce friction and increase return visit frequency.

---

## Goals

- Reduce average time-to-first-job-viewed per session from 4.2 minutes to under 60 seconds for returning users
- Increase 7-day return visit rate from 31% to 45% for users who have conducted 3+ searches
- Reduce support tickets related to "why do I have to re-enter everything" by 80%

---

## User Stories

- As a job seeker, I want to save my current search filters so that I can re-run the same search next visit without re-entering them
- As a job seeker, I want to name my saved searches so that I can distinguish between "NYC engineering roles" and "remote PM roles"
- As a job seeker, I want to see my saved searches on my dashboard so that I can quickly launch them
- As a job seeker, I want to delete saved searches I no longer need so that my list stays manageable
- As a job seeker, I want to edit a saved search so that I can adjust criteria without creating a new one from scratch
- As a job seeker, I want to receive email alerts when new jobs match a saved search so that I don't have to check manually

---

## Functional Requirements

1. Users can save up to 10 search configurations per account
2. Each saved search stores: keyword(s), location (city/remote/hybrid), radius (if location-based), job type (full-time/part-time/contract), salary range (min/max), date posted filter, and experience level
3. Saved searches are named by the user at save time; default name is the primary keyword if user leaves the field blank
4. Users can rename, edit, duplicate, or delete any saved search
5. Saved searches appear on the user dashboard, sorted by most recently used
6. Email alerts: users can toggle alerts on/off per saved search; alert cadence options are daily or weekly
7. Alert emails include up to 10 new matching jobs since the last alert, with a "View all results" link to the full search
8. Saved searches persist indefinitely until the user deletes them or closes their account

---

## Non-Functional Requirements

- Saved search retrieval must complete in under 200ms (p95) to not add perceptible latency to dashboard load
- Email alerts must be delivered within 2 hours of the scheduled send time
- Saved searches must be available across devices (mobile app and web) using the same account
- Data must be encrypted at rest; no search history shared with third parties
- Feature must be accessible: saved search list and controls must be keyboard-navigable and screen-reader compatible (WCAG 2.1 AA)

---

## Out of Scope

- Sharing saved searches with other users
- Folder/group organization of saved searches (can consider in v2)
- Push notifications via mobile app (email only for MVP)
- Saved searches for employers/recruiters (job seeker accounts only)

---

## Assumptions

- Users are authenticated (this feature is not available to anonymous visitors)
- The existing search filter system can serialize current filter state into a JSON object without backend changes
- Email infrastructure (SendGrid) is already in place and can be extended with a new template
- Mobile app team can consume the saved searches API without a separate native implementation in this cycle

---

## Open Questions

1. Do we limit saved searches to paid/premium accounts, or offer it to free users? (Decision needed from monetization team by 2026-07-01)
2. What happens to saved searches when a user downgrades from premium to free? (If we gate this feature)
3. Should we auto-delete saved searches after X months of inactivity to manage storage?

---

## Success Metrics

- Primary: 7-day return visit rate for users with ≥1 saved search reaches 45% within 60 days of launch
- Primary: Average time-to-first-job-viewed drops below 60 seconds for users who launch a saved search
- Secondary: 30% of users who conduct 3+ searches create at least one saved search within 14 days of feature launch
- Secondary: Email alert open rate ≥ 25% (industry benchmark for job alert emails)
- Guardrail: Unsubscribe rate from alert emails stays below 5% per send
