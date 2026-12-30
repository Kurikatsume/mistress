# Mistress Philosophy — Digital self-determination in the age of AI

> Every intelligent function must have a manual fallback. The human must remain in control.

**Design charter 1.1 · 30 December 2026** · M-01 through M-11 retained from 28 December.

## Why Mistress exists

Technology is a practice of care. Artificial intelligence can reduce barriers, extend human capabilities and make everyday life easier. Yet dependency can grow when everyday decisions, access to information, essential infrastructure and the ability to maintain systems are delegated to machines or concentrated in a small number of providers.

Individual AI use is only one part of this question. People may become indirectly dependent on automated decisions in workplaces, public services and society even when they never use an AI assistant themselves. The concentration of compute, data and decision-making power raises questions of democratic accountability, particularly in high-stakes and military contexts. Mistress is a small, practical response: make technology useful without making human agency contingent on its availability.

This is not a rejection of external AI or collective infrastructure. The goal is meaningful choice: use local, remote or no AI according to the task, with clear boundaries and the ability to leave.

## Design standards

| ID | Standard | Acceptance criterion |
| --- | --- | --- |
| M-01 | Human control and manual fallback | Essential functions remain usable through a manual or non-AI path; a user can stop automation without losing the underlying service. |
| M-02 | Local first, not local only | Ordinary household functions work without cloud inference; an external provider is an explicit, optional choice. |
| M-03 | Informed consent and privacy | Recording is visibly indicated and can be physically disabled where practical. External transmission of private content requires a clear, deliberate decision. |
| M-04 | Least privilege and bounded agency | Agents observe by default. Destructive, sensitive, costly or irreversible actions require explicit approval; no blanket access or autonomous escalation. |
| M-05 | Data sovereignty and portability | Preserve originals, use interoperable exports and independent backups, test recovery, and provide a practical exit path from each provider. |
| M-06 | Resilience and graceful degradation | Loss of internet, an AI model, the desktop or external storage must produce a transparent degraded mode rather than silently creating empty state, corrupting data or disabling essential controls. |
| M-07 | Transparent decisions | Identify the active model, data destination and action; distinguish measured facts, estimates and uncertainty. Record minimal operational metrics without collecting unnecessary conversations or credentials. |
| M-08 | Secure and maintainable supply chain | Document software/model sources and versions; pin compatible dependencies, review security updates, verify integrity where possible, test changes and retain rollback paths. Open source alone is not a security guarantee. |
| M-09 | Accessibility and energy awareness | Offer alternative input and output methods, readable controls and clear status. Measure energy and resource use; do not keep expensive computation active without a purpose. |
| M-10 | Solidarity without coercion | Share knowledge and reusable tools, not control over other people's systems. Participation must be voluntary, accessible without specialist hardware where feasible, and free from centralized household surveillance. |
| M-11 | No compulsory AI | Never make AI adoption a condition for access to essential household functions; maintain understandable documentation and independent human decision-making. |
| M-12 | Access and learning | A first-time user can start with ordinary hardware, preview changes and find the commands, costs and dependencies behind each step. |
| M-13 | Exit paths | For each critical dependency, document an export, an alternative and a restore test from an independent copy. |
| M-14 | Accessible interaction | Complete a routine task without speech or color cues. Stop audio and close the interface immediately. |
| M-15 | Right to rest | Scheduled work leaves focus and recordings intact. Test a week without routine intervention and record time spent on repairs. |
| M-16 | Privacy of others | A cancelled preview leaves no inventory. Unknown and guest devices have no persistent individual history by default. |
| M-17 | Independent authorization | An external policy check rejects out-of-scope actions even if a model requests them. A wake word grants no authority. |
| M-18 | Offline operation | With internet and remote access disconnected, verify local controls, document access and the recovery guide. Identify exceptions. |
| M-19 | Voluntary cooperation | A household can join, share a guide and leave without disclosing its device list or granting administrative access. |

## Hacker ethics in practice

The [Chaos Computer Club’s Hacker Ethics](https://www.ccc.de/de/hackerethik) inform these project decisions. The following tests are our interpretation.

| Principle | A practical question for reviewers |
| --- | --- |
| Access | Can a newcomer learn how the installer works and change its choices? |
| Freedom of information | Can someone reproduce a fix from a public example with synthetic data? |
| Decentralization | Can the household recover if a vendor, registry or administrator disappears? |
| Equal participation | Can anyone contribute under a chosen name and receive review based on the work? |
| Art and beauty | Does the design express a personal aesthetic while keeping controls legible in a plain theme? |
| Quality of life | What time or attention does this feature give back after maintenance costs? |
| Respect for other people’s data | What remains on disk after a guest leaves or a preview is cancelled? |
| Public knowledge and private lives | Can a report be shared without revealing who lives here or when someone was home? |

Publish methods, anonymized findings and reusable examples. Keep operational records inside the household. People affected by a sensor need a way to understand it, decline participation and request removal of their records.

See the [component guide and acceptance tests](COMPONENTS.md) for a review checklist.

## Application to Mistress

- **Home Assistant:** retain physical switches and ordinary controls, and prefer deterministic local automations for basic device commands. Voice and AI are optional control paths. Test behavior when internet, Ollama or the PC is unavailable.
- **Mistress Voice:** push-to-talk by default, visible recording state, microphone physically disconnectable, local speech recognition and speech output. The cloud route requires explicit consent; local models remain useful without a cloud account.
- **AI Router and Memory:** select the least powerful suitable system; keep private memory local by default, disclose destination, and allow review, export and deletion. No silent cloud fallback.
- **Night Agent and AI Monitor:** start with read-only jobs, bounded time and resource budgets, explicit approval for changes, and a user-controlled stop. Report token usage and failures, not personal transcripts by default.
- **Storage and recovery:** preserve independent offline access to essential documents and original photos. Verify mounts, backups and restoration; an unavailable disk must not cause writes to unintended storage.
- **Community:** no mandatory Raspberry Pi, central logging of residents, or pressure to adopt AI. Preserve non-digital alternatives.

## Release gate

Before a module is called reliable, document and test the manual fallback, offline behavior, permission boundaries, data flow, failure handling and rollback. Record resource usage and relevant limitations. A prototype or simulated test is not a production verification.

These are requirements for future design and acceptance, not a claim that every existing module already meets them. Public documentation is maintained in English; private operational planning is separate.

**Our infrastructure. Our data. Our rules.**
