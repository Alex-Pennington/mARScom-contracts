# Handoff: start over on who owns what

From tyr-mARScom-keytags-1231-1040. Alex, 2026-12-31: "hand this mess off to another agent, and we're going to start over."

## 1. Task as launched

Skuld started this session on Alex's word: a design review and a discussion with Alex, scoped to the mARScom suite, no implementation. His launch words:

> "note the organization of the key tag should be such that the keys are tagged like the labeles are in the webpage so the agents never scrape a cscreen. so the module should really only nered that added to the screen contrtact. it lives on the browser end of the ssh terminal... or on the station host. this ties into the multi language supprote, have an agent review what i said and discuss this with me. scope it to the mARScom suite"

No brief file. The task text was the launch prompt.

## 2. Done and merged

Nothing merged. No code, pin, main branch or station was touched.

## 3. Open, and where

- **The audit Alex asked for was not done first.** He asked what this touches, and for an audit of the contract and the layers. The session went to a key tag design instead. Who owns what was never settled. That is the work.
- mARScom-contracts#26, mARScom-web#60 and mARScom-web#61 are open and marked "Not decided". Their texts and the note on contracts#26 are drafts of two agents, not Alex's design. mARScom-apps#70 is closed as not planned under the same draft design; that is not settled either.
- The keyboard agent `web-chron-1230-9540` has an add-on in the public repo mARScom-HMI, branch `feat/keychron-q6` (`4589de1`, pushed, not merged). Its own report: it is installed on thridi (a clone, a launcher, a browser policy file and udev rules), it was never opened, and nothing is running. It copies mARScom's rules for questions and typing. That agent has stopped and waits.
- `tyr-marscom-orchestrator-1228-1336` leads the suite and is told not to plan the three issues.
- This file and the PROGRESS.md entry are on branch `wrap/keytags-1231`, worktree `.claude/worktrees/wrap-keytags-1231` of mARScom-contracts. The PROGRESS.md entry of 2026-12-31 lists "Alex's rulings"; read section 6 here in its place.

## 4. Live sessions this session started

None.

## 5. Peer sessions on the same problem

- `web-chron-1230-9540`: the keyboard side. No fix to mARScom. Filed mARScom-web#61.
- `tyr-marscom-orchestrator-1228-1336`: the suite lead. No change for this problem.
- `skuld-cluster-window`: started this session. It was told that the design was agreed. That is wrong now.

## 6. What Alex said

Alex says that moving forward in the conversation was not agreement. Treat only his own sentences as his position. The options he picked are listed apart and are not settled.

His sentences:

- "the actual light are out of scope. your mission is discovering what this toughts and auditing the contract and layers"
- "Any HMI module will be sideloaded. [...] we're not modifying the entire program to support every device. Um, especially HMI devices because they're going to live at the terminal end of the contract. So, the only changes that we're making here are the ones that are absolutely necessary to support the device and it looks like the keys and the screen name where things that were left out"
- The keyboard agent "has no idea how our application works and really needs it to be restricted into its own domain". "every page load comes with, you know, the keys that it can be pushed"
- On questions to him: "think about this from the point of view of the operating engineer, the JITC, the STANAG standards". "How do the choices change the program? What are the implications? Those are the things that matter."
- "I still don't think we have the contract negotiated properly here [...] I'm having to be the go-between."
- He feels that what was built "totally [...] violates the application layer separation and the way that our system was intended to be built".
- "instead of outputting simple, single-line responses to my questions, you're outputting pages of text and assuming that just because I'm moving forward that I agreed with everything you wrote."
- "Who owns what? Never got considered."

Options he picked, not settled: a device reads names from the page's tags; "screen name" is the code of the open screen; change the three request texts.

The ownership split this session told him, not confirmed by him: the web page owns screens, keys and the rules for when a key works; the core owns messages, radio and station state; the contract is the only thing a device may rely on, and the mARScom side writes it; the keyboard agent owns the keyboard, its lights and its add-on, with no mARScom rules.

## 7. Facts from the source

Read at web `3bbe80d`, contracts `d5963ab`, apps `eaaf2da`, harness `0e416f0`. Check them again before use.

- Labels carry `data-text-id`, the same in English and STE (web `src/sheet.ts:352-356`).
- Keys have names in tables, and the page drops the name (`src/sheet.ts:391-400`, `src/frame/parts.tsx:164`).
- The rules for which key acts are in web: `src/keys.ts`, `src/frame/guards.ts`, `src/confirm/ConfirmPanel.tsx`.
- The core does not know which screen is open. No command in `v1/core-api.json` reports it.
- `v1/harness.md:23-41` defines the screen surface for the harness, and says the tag list and the key table are not published yet.
- `v1/interfaces.json` names gale-web as the operator client. It names no outside device.
- `v1/G.layers.json`, `v1/P.layers.json` and `v1/H.layers.json` cover native code and the harness. No layer file covers web's TypeScript. The harness has recorded exceptions for reading words and importing web's source.

## 8. First steps

1. Reply `ack` with this path to tyr-mARScom-keytags-1231-1040, and your first step.
2. Read `~/cc-dispatch-work/ALEX-STANDING-INSTRUCTIONS.md`.
3. Audit ownership from the source: which repo and layer owns the screens, the keys, the key rules, the station state and the contract, and what an outside device may rely on. Start without the draft design.
4. Give Alex the result in a few short lines and let him correct it. Design nothing before he has.
5. Answer him in one line where one line will do. Never read silence, or his moving on, as agreement. Do not make him carry messages between agents.
6. Change no issue, and have nobody build, until he decides. The keyboard agent stays on its own side of the contract and does not write it.
