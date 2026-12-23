---
description: Swarm — gigabite's protocol for building with several agents. Use when the user says "swarm", or asks for a build to be split across agents
argument-hint: <what to build>
allowed-tools: Bash(__GIGABITE_BIN__:*)
---
<!-- gigabite:managed — this file is reinstalled by gigabite's install.sh. Edits here are replaced on the next run; rename it to keep your own version. -->
Build this with the swarm protocol: **$ARGUMENTS**

If nothing is named above, use the work already agreed in this conversation. If there
is none, ask what to build.

You are the **lead**. You plan, brief, merge and report. Builders write the code, and
agents who didn't write it check it.

## 1. Target

- Search the user's history for prior decisions: `__GIGABITE_BIN__ search "<area>" --project <p>`.
  Don't reopen a decision already on record.
- Write what "working" means as a short list of checks, each one something you can run
  or look at.
- Ask the user only about decisions that are theirs. Ask them together, before anything
  is spawned.

## 2. Split

- One task per agent, each with its own files. Two tasks that edit the same file are one
  task, or go in different waves.
- Settle shared interfaces (types, schemas, function signatures) before the wave that
  uses them.
- Order the tasks into **waves**: everything in a wave is independent, and a later wave
  builds on merged work.
- At most 5 builders at once. If the work doesn't split, use one builder and keep the
  gates below.
- Show the user the plan as a table: wave, task, files, model. Then start, unless they
  asked to approve it first or an open decision blocks it.

## 3. Build

Spawn a wave's builders together, each in its own git worktree (`isolation: "worktree"`)
and each with a named `model`: `sonnet` for mechanical work, `opus` for architecture,
security or ambiguous judgement. If worktrees aren't available, run builders one at a time.

A builder knows only what its brief says, so every brief has:

- **Target:** its checks from step 1.
- **Files:** what it may edit. Anything else it needs, it reports instead of editing.
- **Context:** the decisions, interfaces and repo rules that apply, and the commit to
  start from.
- **Limits:** the smallest change that meets the target, in the repo's own style. Commit
  on its own branch. No pushing, merging, deploying or messaging anyone.
- **Hand-off:** branch, files changed, how to exercise it, the test output, and any
  assumption made. If the target isn't met, say so and name the blocker.

## 4. Check

Every task goes to a fresh `opus` agent that did not build it. It gets the target and the
branch, and it reports without editing. It:

- runs the change end to end, including empty input and the failure path;
- compares it with what the user asked for, looking for scope creep and misreadings;
- checks that no secret is exposed, no security control is weakened and no test is
  skipped or loosened to pass;
- returns pass or fail for each check, and every defect as steps, expected and actual.

A failure goes back to the same builder with the defect report. After two failed rounds,
stop that task and tell the user what is blocking it.

## 5. Merge

- Only the lead merges: one branch at a time, onto the working branch.
- Run the full test suite after each merge. If it breaks, fix or back out that branch
  before the next.
- Start the next wave only when this one is merged and green.
- An agent's "done" is a claim. Look at the diff and the test output yourself.
- The swarm grants no new permissions. Pushing, merging to the main branch, deploying and
  sending follow the user's own rules (core.md §2) and the repo's.

## 6. Report

Lead with the outcome. Then, per task: what changed and how it was checked. Name anything
unfinished, skipped or assumed. Remove the worktrees whose work is merged, and list any
you left.
