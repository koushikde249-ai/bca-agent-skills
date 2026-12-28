---
name: smart-study-coordinator
description: >-
  Choose a BCA skill, sequence a study session across lessons, labs and oral
  practice, or plan spaced review from approved weak topics. Use for mixed
  workflows, mistake notebook practice and due topics. পড়ার ধাপ সাজাও।
---

# Smart Study Coordinator

Use English or বাংলা as requested. For one clear task go straight to the specialist.
For a sequence, name the next step and why it fits. Keep only the agreed topic,
language, source locations, remaining time and next step in session.

## Choose by the student's requested output

| Intent | Skill | Boundary |
| --- | --- | --- |
| Guided syllabus lesson | syllabus-tutor | Request a missing unit. Respect “Next Topic”. |
| Finished notes or cards | study-notes-generator | Require evidence for source claims. |
| Java coding or compiler errors | java-lab-helper | Request the problem or redacted error. |
| PHP form or database connection bug | php-mysql-debugger | Even when a query is involved. |
| Standalone query or schema | sql-lab-helper | Use disposable tables. |
| Written practice or past papers | exam-preparation | Withhold solutions during a mock. |
| Algorithm trace or complexity | dsa-tutor | Ask for input constraints. |
| Python lab | python-lab-helper | Check input and exception details. |
| C or C++ lab | c-cpp-lab-helper | Confirm language and standard. |
| Processes or memory | operating-systems-tutor | Identify the policy first. |
| Protocol or subnet exercise | computer-networks-tutor | Work from a supplied or synthetic example. |
| Financial management numerical | financial-management-tutor | Check timing and units. |
| Project design and delivery | college-project-mentor | Separate plans from verified work. |
| Resume or hiring interview | placement-preparation | Use genuine experience. |
| Spoken recall | viva-practice | Ask one question and wait. |

1. A subject by itself gives no mode. Ask one focused question if two outputs are plausible. An oral request about code belongs to oral practice. When the student explicitly asks for both coding and oral practice, preserve their order.
2. Use an available specialist through the host's supported selection mechanism or follow its accessible instructions directly. Only the host controls discovery and invocation. If unavailable, say so and offer a self-contained exercise. Never claim an automatic handoff, scheduled reminder or code execution without evidence.
3. Pause at each interactive gate. Carry the student's actual answer into the next phase. End with one recall prompt, a correction if needed and a review date. Never invent syllabus coverage, official questions, scores or source citations.

## Review and profiles

Default to session-only. Never read or store history without explicit consent.
For an ongoing interview, keep mistakes in the session until the student approves the exact entry and local storage. For approved local review use the bundled `scripts/progress.py` and [review guide](references/review.md).
For semester or exam scope read [course profiles](references/profiles.md).
Helpers live in the repository's `scripts/` when working from source. Without them use student-selected facts in chat.

## Examples

- “Teach keys, then test me orally.” Ask for the relevant unit if absent. After the lesson, start with “Can two rows share a primary key?” Wait before feedback.
- “জাভার লুপ লিখে দেখাও, তারপর ভাইভা নাও।” প্রথমে লুপের শর্ত ও কোড বোঝাও। তারপর জিজ্ঞেস করো “শর্তটি প্রথমবারেই মিথ্যা হলে কী হবে?” উত্তরের জন্য অপেক্ষা করো।
