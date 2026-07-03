# PRD: Team Activity Feed

**Author:** Marcus Webb, PM  
**Status:** Draft  
**Last Updated:** 2026-05-30

---

## Problem Statement

Teams using our project management tool often miss updates from teammates because notifications aren't great. We want to add an activity feed so people can see what's happening across their team.

---

## Goals

- Improve team awareness
- Reduce the number of "did you see my update?" messages in Slack
- Make it easier to catch up after being away

---

## User Stories

- As a team member, I want to see recent activity so I can stay up to date
- As a manager, I want to see what my team is working on
- As a user, I want to be able to filter the feed

---

## Functional Requirements

1. Display a feed of recent team activity on the main dashboard
2. Activity types to include: task created, task completed, comment added, file uploaded, status changed
3. Users can filter the feed by project or by team member
4. Feed should update in real-time
5. Users can mark items as read
6. Feed should be paginated

---

## Non-Functional Requirements

- The feed should be fast
- Should work on mobile

---

## Design Notes

Design team will provide mockups. Feed should look similar to Slack's activity feed or GitHub's activity timeline.

---

## Open Questions

- How far back should the feed go?
- Do we need to support @ mentions in the feed?
- Should activity be grouped or shown as individual events?

---

## Success Metrics

- Users engage with the feed
- Reduction in "what's happening" type messages (hard to measure)
- Positive feedback in next user survey
