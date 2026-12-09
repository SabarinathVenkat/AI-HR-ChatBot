# Asking RMG: choices, not typing

Read this before you ask RMG or the candidate anything. The aim is that they click, and type only when there is no other way.

## How to ask

1. **Use the interactive question tool if you have one** (in Claude Code it is `AskUserQuestion`; in Claude apps, the choice
   buttons that appear in the chat). Give 2 to 4 options each with a short label and one line saying what it means. Put your
   recommended option first and mark it "(Recommended)". Use multi-select when more than one answer can be true. The person can
   always pick "Other" to type.
2. **If you have no such tool, ask in plain text with lettered options** and tell them to reply with just the letters, for
   example: "A, C". Never ask an open question when a list will do.
3. **Ask everything that is still open in one go** (up to four questions at once), not one question per message.
4. **Never ask what you can read** from the files: the role, the skills, the projects and the years are in the JD and the resume.
5. **Never make someone type a skill name.** Offer the JD's skills as the options.

## The questions, in the order they come up

1. **Level** (single choice): Mirror (as is, Recommended) / Bridge (at least 50 percent) / Summit (at least 80 percent). This is the **first** question, asked before you read, measure or write anything. Skip it
   only if the request names the level in words.
2. **Which role** (single choice), only when the JD has several roles. Options are the role titles from the JD.
3. **Pictures in the header** (multi-select), one option per picture found, labelled with its file name and alt text, plus
   "None of them". Nothing is placed without the answer.
4. **Skills the candidate has** (multi-select): the JD skills the resume does not show, one option each. If there are more than
   four, ask in groups of four, must-haves first. Add "None of these" and "Not sure, use your judgement" as the last options.
5. **Which project** (single choice per skill the candidate has): the resume's projects as options, plus "All relevant
   projects". Ask this after question 4, and only for the skills that were picked.
6. **Approve the warned additions** (Bridge and Summit, single choice): "Keep them" / "Remove them (rebuild in Mirror)" /
   "Let me choose which to keep" (then a multi-select of the added skills). Show the warning text from
   `reference/match-levels.md` above the question.
7. **What next** (single choice) after the hand-over: "Send to the candidate to approve" / "Rebuild at another level" /
   "Change something" (then a multi-select of the parts: summary, skills, one project, highlights) / "Done".
8. **Candidate approval** (single choice, for the candidate): "I approve this resume" / "I want changes" / "Remove a skill I
   cannot speak to" (then a multi-select of the added skills).

## Rules

- Do not move on while a question is open, but do not ask the same thing twice.
- If the answer is "Not sure, use your judgement": for skills, treat it as "no answer" and follow `reference/match-levels.md`.
- Keep option labels short (1 to 5 words). Put the explanation in the description line, not the label.
- Typing is for the things only a person can supply: a new JD, a pasted resume, or a correction in their own words.
