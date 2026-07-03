import os

_HERE = os.path.dirname(__file__)


def _load(filename: str) -> str:
    with open(os.path.join(_HERE, "sample_prds", filename)) as f:
        return f.read()


EVAL_DATASET: list[dict] = [
    {
        "prd_name": "saved_searches_good",
        "quality": "good",
        "expected_score_min": 7.0,
        "expected_score_max": 10.0,
        "prd_text": _load("good_prd.md"),
    },
    {
        "prd_name": "activity_feed_mediocre",
        "quality": "mediocre",
        "expected_score_min": 3.0,
        "expected_score_max": 6.5,
        "prd_text": _load("mediocre_prd.md"),
    },
    {
        "prd_name": "ai_assistant_poor",
        "quality": "poor",
        "expected_score_min": 0.0,
        "expected_score_max": 3.0,
        "prd_text": _load("poor_prd.md"),
    },
    {
        "prd_name": "onboarding_flow_mediocre",
        "quality": "mediocre",
        "expected_score_min": 3.0,
        "expected_score_max": 6.5,
        "prd_text": """\
# PRD: Onboarding Flow Redesign

## Problem
New users struggle to get value from the product in their first week. \
Activation rate (completing core action within 7 days) is 38%, below our 50% target.

## Goals
- Improve activation rate to 50%
- Reduce time-to-first-value

## What We're Building
A guided onboarding checklist that appears for new users after signup. \
The checklist will include 5-7 steps covering the core product actions. \
Users can dismiss it. Progress saves automatically.

## Requirements
1. Checklist appears on first login after account creation
2. Steps are marked complete when the user takes the corresponding action
3. User can collapse or dismiss the checklist permanently
4. Checklist disappears automatically after all steps are completed
5. Progress syncs across sessions

## Success Metrics
- Activation rate reaches 50% within 90 days
- 60% of new users interact with the checklist at least once
""",
    },
    {
        "prd_name": "export_feature_good",
        "quality": "good",
        "expected_score_min": 6.0,
        "expected_score_max": 9.5,
        "prd_text": """\
# PRD: Data Export

**Author:** Priya Nair
**Status:** Draft
**Target Release:** Q4 2026

## Problem Statement
Enterprise customers need to export their data to run custom analytics in BI tools \
(Tableau, Looker, Excel). Currently there is no export capability, which is a blocker \
for 3 enterprise deals in our pipeline totaling $480K ARR. All 3 customers have listed \
"no data export" as a reason they cannot commit.

## Goals
- Unblock the 3 named enterprise deals by providing export capability before their \
Q4 evaluation deadlines (Oct 15, Oct 31, Nov 30)
- Establish a foundation for a data export product line for future enterprise features

## User Stories
- As an admin, I want to export all workspace data to CSV so I can import it into our BI tool
- As an admin, I want to schedule recurring exports so I don't have to do this manually each week
- As an admin, I want to receive an email when my export is ready so I know when to download it
- As an admin, I want exports to include data from the last N days so I can pull incremental data

## Functional Requirements
1. Export formats: CSV only for MVP (JSON in v2)
2. Data entities available for export: Projects, Tasks, Users, Comments, Time Logs
3. Admins can select which entities to include in a single export
4. Date range filter: last 7 days, 30 days, 90 days, or custom date range (up to 365 days)
5. Exports are generated asynchronously; user receives email with download link when complete
6. Download links are valid for 7 days; links are authenticated (require login to download)
7. Scheduled exports: admins can set a weekly recurring export (day of week, time)
8. Export history: last 10 exports visible in the admin panel with status and download link

## Non-Functional Requirements
- Exports must complete within 30 minutes for datasets up to 500K rows
- Download links must be served over HTTPS; files must not be accessible without authentication
- Export generation must not impact production database performance (use read replica)
- GDPR: exports must honor data deletion requests — deleted user data must not appear in exports

## Out of Scope
- Real-time streaming exports
- Export for non-admin roles
- Webhook delivery (email only for MVP)

## Open Questions
1. Should exports include soft-deleted records, or only active data?
2. What is the maximum export file size we want to support? Need infra input.

## Success Metrics
- All 3 named enterprise deals sign within 30 days of export feature launch
- Export success rate (export completes without error) ≥ 98%
- P95 export completion time ≤ 15 minutes for datasets ≤ 100K rows
""",
    },
]
