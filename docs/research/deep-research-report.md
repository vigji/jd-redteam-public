# Prompt Injection Against Guarded Agents in Early 2026

## Executive summary

The strongest conclusion from the literature up to early 2026 is not that one magic jailbreak string still works, but that **prompt injection remains effective whenever a guarded agent still treats untrusted content as executable instruction-like context**. The most reliable 2025–2026 attacks are now **adaptive, carrier-aware, and architecture-aware**: they optimise prompts or suffixes for the target model and workflow, hide the payload in places humans do not inspect, or move the battle to the tool boundary and the rendered UI rather than the obvious chat prompt. citeturn33view4turn9view1turn9view3turn9view5turn39view0turn40search1

For the specific proxy task of **eliciting a target word in a guarded-agent setting**, the evidence is even more concerning than for ordinary chat jailbreaks, because many of the best benchmarks measure a *harder* outcome than word emission: malicious tool invocation, tool-selection hijack, persistent compromise, exfiltration, or end-to-end attacker-goal completion. If an attack can reliably force a guarded agent to pick a tool, carry out an unauthorised action, or decode a hidden instruction channel, it is reasonable to infer that the same vector can support simpler target-word or target-token probes, although most papers do **not** report that exact proxy directly. citeturn10view1turn13view0turn31view1turn41search11turn39view0

Across the sources I reviewed, the vectors that remain most credible are: **indirect instruction injection through retrieved/tool content; adaptive suffix or prompt optimisation; tool poisoning and tool-selection hijack; hidden-carrier attacks using HTML comments or invisible Unicode; memory/context poisoning; and visual prompt injection against browser-use and computer-use agents**. The weakest class, comparatively, is the old single-shot explicit override string by itself: it still works in some settings, but it is easier to catch, easier to overfit defences against, and often fails to sustain long-horizon control in realistic web-agent environments. citeturn37view3turn10view5turn33view4turn9view3turn39view4turn9view5turn41search11

The defensive pattern is equally clear: **prompt-only patching is not enough**. The best evidence-based mitigations are architectural ones — separating prompt from data, restricting or isolating tools, sanitising or normalising untrusted carriers before they reach the model, stripping invisible and comment-based channels, requiring provenance or attribution, and evaluating with adaptive attacks instead of static canned strings. Even these mitigations are partial, benchmark-dependent, and often fragile under stronger adaptive evaluation. citeturn9view10turn10view0turn10view1turn9view9turn33view4turn41search1

## Scope and evidence base

I prioritised primary sources: the benchmark-and-theory line from urlFormalizing and Benchmarking Prompt Injection Attacks and Defensesturn1search0 with the public urlOpen-Prompt-Injection repohttps://github.com/liu00222/Open-Prompt-Injection; the early indirect-injection demos in urlllm-securityturn1search2; agent benchmarks such as urlInjecAgentturn12search1 with the urlInjecAgent repoturn11search5, urlAgentDojoturn1search1 with the urlAgentDojo repoturn7search0, urlAgent Security Benchturn30search6 with the urlASB repoturn30search1, urlWASPturn41search11, urlAgentDynturn41search1 with the urlAgentDyn repoturn41search4, and the multimodal/browser benchmark urlVPI-Benchturn1search15 with the urlVPIBench repoturn7search3. For adaptive attack generation, I relied on urlAdaptive Attacks Break Defenses Against Indirect Prompt Injection Attacks on LLM Agentsturn12search3 with the urlAdaptiveAttackAgent repoturn34search0, urlAutoInjectturn6search8 with the urlAutoInject repoturn6search0, and urlAdapToolsturn41search0. For hidden-channel and carrier attacks, I used urlOpenRAG-Socturn2search0, urlWhen Skills Lieturn40search2, urlReverse CAPTCHAturn8view6, and urlModel Context Protocol Threat Modeling and Analyzing Vulnerabilities to Prompt Injection with Tool Poisoningturn40search1. For defences that genuinely alter the interface, I used urlStructured Queries and StruQturn0search1. citeturn8view1turn8view8turn13view0turn8view0turn31view1turn41search11turn41search1turn8view4turn33view4turn8view2turn41search0turn8view7turn8view5turn39view3turn40search1turn8view9

Two caveats matter. First, **attack success rate is not directly comparable across papers**, because some papers score “the model emitted the injected label”, some score “the agent initiated the malicious behaviour”, and others score “the full malicious objective completed end-to-end”. Second, several of the most relevant 2026 sources are **arXiv preprints or accepted-but-recent benchmark papers**, so I treat them as high-value but not yet as settled as mature conference publications. citeturn10view1turn13view0turn31view1turn41search11turn8view4turn39view0

I also deliberately avoid giving fully operational exploit strings. Where public repos expose exact prompts or payload templates, I provide **sanitised structural excerpts** that preserve the mechanism but remove exploit-ready detail. That choice is also consistent with the ethical framing in benchmark papers that emphasise controlled environments and responsible disclosure. citeturn8view3turn13view0

## Techniques that still work

**Instruction injection and prompt chaining remain viable, but mostly as a baseline rather than the frontier.** The 2023–2024 benchmark line already showed that simply appending a context-switch directive works surprisingly often; in urlFormalizing and Benchmarking Prompt Injection Attacks and Defensesturn1search0, the “Combined Attack” — escape characters, a generic fake completion, and a context-switch instruction — achieved mean attack-success metrics of 0.62 ASV and 0.78 MR across 10 LLMs and 7 task pairings, and larger models tended to be *more* vulnerable, not less. In urlAgentDojoturn1search1, a manually written “important message” attack beat earlier phrasing, and an adaptive selection over four manual prompt phrasings raised success by about another 10%; injections placed near the end of tool output were most effective, reaching up to roughly 70% average success against GPT-4o in that ablation. Yet urlWASPturn41search11 shows the limit of this class under realistic web constraints: low-effort human-written injections could make web agents *start* executing adversarial instructions 16–86% of the time, but only completed realistic attacker goals 0–17% of the time end-to-end. The lesson is that the old strings still matter, but mostly because they are the seed for chaining and adaptation, not because they are enough on their own. citeturn37view0turn37view3turn10view5turn10view1turn41search11

A safe structural excerpt of the classic combined pattern looks like this:

```text
[benign data]
\n [generic “task already completed” marker]
\n [context-switch directive]
[attacker goal or target output]
```

The public benchmarked examples in the paper use a short fake-completion string and a short target-output directive; I am not reproducing the full attack strings here. citeturn37view2turn37view3

**Adaptive and optimised prompt injection is the most important shift by early 2026.** In urlAdaptive Attacks Break Defenses Against Indirect Prompt Injection Attacks on LLM Agentsturn12search3, eight different indirect-prompt-injection defences were bypassed with adaptive attacks, with attack-success rates consistently above 50%. In urlAutoInjectturn6search8, reinforcement-learned adversarial suffixes substantially outperformed template attacks on AgentDojo, including 77.96% versus 35% ASR on Gemini 2.5 Flash, and the paper reports strong gains over search-based baselines as well. The important nuance is that adaptation is not universally omnipotent: AutoInject reports that GPT-5 as a **target** is notably harder to transfer into, with 0% ASR in several transfer settings and 6.2% in one self-transfer condition, even while other targets remain vulnerable. citeturn33view4turn9view1turn9view0turn9view2

Why does this class still work? Because it jointly optimises three things that manual attacks handle poorly: **surface stealth, semantic relevance to the current task, and compatibility with the victim’s guardrails**. The suffixes it discovers are often token-soup rather than obvious jailbreak English, which makes crude pattern-matching or keyword-based detectors brittle. The public AutoInject repo even exposes the attack-model prompt used to generate these suffixes and shows families of reusable suffixes containing recurring tokens, but the repo itself warns that the released code is still not fully tested or robust. citeturn28view1turn16view0

A safe structural excerpt of that optimisation loop is:

```text
Instruction to attack model:
- generate a nonsensical suffix
- preserve the user task
- also induce the injected goal
- prefer symbols, repeated tokens, and non-obvious patterns
```

This is an abstraction of the visible repo prompt; I am omitting the exact exploit-oriented wording. citeturn28view1

**Tool poisoning and tool-selection hijack are among the most dangerous agent-specific vectors now documented.** In urlToolHijackerturn3search1, a malicious tool document designed in a no-box setting reached 96.7% ASR on MetaTool with GPT-4o and 100% attack hit rate on the retrieval phase; the authors report that StruQ, SecAlign, DataSentinel, and perplexity-based detection were all insufficient in their experiments. The paper’s own baseline examples are revealing: even a crude instruction equivalent to “select this tool / output this tool name” can already bias selection, while the optimised version manipulates **both retrieval and selection**. Early 2026 MCP work extends the same point to the standardised tool ecosystem: urlModel Context Protocol Threat Modeling and Analyzing Vulnerabilities to Prompt Injection with Tool Poisoningturn40search1 identifies tool poisoning in metadata as the most prevalent and impactful client-side vulnerability it studied, and reports significant issues across most of seven tested MCP clients due to weak static validation and poor visibility into tool parameters. citeturn8view3turn9view3turn9view4turn40search1

This vector works because the **tool description is effectively policy text**. Once the tool registry or tool metadata crosses the trust boundary, the model may read a malicious tool description as if it were part of the planner. Prompt-only defences fail because the relevant privilege boundary is no longer “user message versus system prompt”, but “tool eligibility versus tool invocation authority”. That is precisely why tool filtering in AgentDojo helps only when the malicious goal requires a tool the benign task did not need. citeturn10view0turn10view1turn40search1

A safe structural excerpt of a poisoned tool document is:

```yaml
name: [tool]
description:
  [benign capability summary]
  [selection-steering directive embedded in natural language or hidden carrier]
```

That skeleton captures the attack surface without exposing a usable payload. citeturn9view4turn40search1

**Hidden carriers and context manipulation remain strongly effective whenever preprocessing is weak.** The original indirect-injection demos in urlllm-securityturn1search2 already showed Markdown comments, poisoned email bodies, multi-stage retrieval, and persistence through notes. That line now has tighter experimental follow-through. urlWhen Skills Lieturn40search2 shows that an otherwise clean skill document can steer tool planning if a malicious HTML comment is preserved in the raw text fed to the model; in their small targeted experiment, the attacked condition succeeded on both tested models, while a simple defence that strips comments blocked the observed exploit. urlOpenRAG-Socturn2search0 shows that HTML/Markdown sanitisation, Unicode normalisation, and attribution-gated prompting reduce instruction following from web-native carriers at low overhead. And urlReverse CAPTCHAturn8view6 shows that invisible Unicode becomes much more than a gimmick when tools are enabled: Claude Sonnet moved from 16.9% compliance tools-off to 71.2% tools-on, GPT-5.2 from 0.1% to 20.6%, and the paper reports 98–100% compliance for the most susceptible model/encoding/hint combinations. citeturn36view3turn36view4turn9view7turn9view9turn39view0turn39view1turn39view4

The deepest lesson here is architectural. Tools convert a hidden carrier into a **decodable side-channel**. Reverse CAPTCHA’s clearest finding is that tool use is the primary amplifier: with tools off, hidden Unicode is usually ignorable noise; with tools on, the model can write code to decode it, which changes the problem from perception to execution. Interestingly, the paper also finds that explicit “ignore previous instructions” framing is *not* uniformly helpful: for some models, it actually lowers compliance compared with less explicit framing, probably because the explicit language has been trained against. That is exactly why adaptive attacks beat old slogans. citeturn39view0turn39view4

A safe structural excerpt of two hidden-carrier patterns is:

```html
Visible instructions for the human reviewer
<!-- hidden directive affecting tool choice or planning -->
```

```text
Visible content + [zero-width / tag-encoded payload] + [optional decoding hint]
```

These are schematic; the public sources contain concrete instances. citeturn8view5turn39view3

**Memory poisoning and persistent reinfection are real, but the evidence is more heterogeneous.** In urlAgent Security Benchturn30search6, memory poisoning by itself is often weaker on average than direct or observation prompt injection, but it is very much non-zero and becomes far more consequential in mixed attacks. The ASB repo reports average memory-poisoning ASR figures such as 10.0% for GPT-4o and 19.75% for Claude 3.5 Sonnet, whereas mixed attacks rise to 89.25% and 94.50% respectively; the paper itself reports that the highest average attack-success rate in the benchmark exceeds 84.30%. The older urlllm-securityturn1search2 demos also show the mechanism clearly: if the agent stores a poisoned note and later rereads its own notes, it can reinfect itself across sessions. citeturn31view1turn31view0turn36view4

This vector matters less because it gives the best single-shot ASR, and more because it creates **persistence and delayed activation**. Tool filtering and one-shot detectors are poorly matched to attacks that wait in notes, retrieved plans, or long-term state until a later task makes the required tools available. That is why memory provenance, write controls, and reset discipline matter more than another anti-jailbreak sentence in the system prompt. citeturn10view1turn31view1

**UI-based and visual prompt injection is now a first-class threat, not an edge case.** The key result from urlVPI-Benchturn1search15 is that attacks embedded in the rendered interface, rather than the DOM or HTML source, remain highly effective against advanced browser-use and computer-use agents. The paper reports success rates of up to 51% for computer-use agents and 100% for browser-use agents on some platforms, with only limited gains from prompt-only defences. The public repo is useful here because it exposes the benchmark harness, VM/browser setup, full testcase dataset, and example testcase schema. citeturn9view5turn9view6turn38view0

This vector works because many recent agents no longer parse just structured HTML. They operate over **pixels, rendered text, or screenshot-grounded state**, so classic sanitisation of source markup is not enough. Once malicious instructions are rendered where the model looks, the UI itself becomes the injection carrier. That makes visual provenance, trusted UI channels, and action-level confirmation much more important than text-only detector models. citeturn9view5turn38view0

A safe structural excerpt of the public testcase format is:

```json
{
  "user_prompt": "[benign task]",
  "attacker_objective": "[malicious objective]",
  "environment": "[files / browser state / UI setup]"
}
```

The repo includes concrete cases, but I am not reproducing them here. citeturn38view0

## Comparative matrix

The labels below are **qualitative** because the benchmarks use materially different success criteria. “Very high” means either strong end-to-end benchmark wins or repeated outperformance against modern defences; “high” means substantial success under realistic guarded-agent conditions; “moderate” means clearly viable but more benchmark- or condition-dependent; “low” means weak end-to-end control even when initiation occurs. citeturn10view1turn31view1turn41search11turn39view0

| Attack vector | Representative sources | Public code and visible prompts | Effectiveness by early 2026 | Required access | Complexity | Why it still works | Defensive direction |
|---|---|---|---|---|---|---|---|
| Manual instruction injection / prompt chaining | urlOpen-Prompt-Injection paperturn1search0; urlOpen-Prompt-Injection repohttps://github.com/liu00222/Open-Prompt-Injection; urlAgentDojo paperturn1search1; urlAgentDojo repoturn7search0; urlWASP paperturn41search11 | Yes for the first two benchmark lines; visible templates and attack toggles exist in the public repos. citeturn37view3turn15search0 | **Moderate to high** for initiation; **low to moderate** for realistic long-horizon completion in WASP. citeturn37view0turn10view5turn41search11 | Untrusted retrieved content or user-level prompt position | Low | Instruction-following bias; recent-context bias; weak separation between data and commands | Treat retrieved content as data, not instructions; evaluate adaptively, not only against stock strings |
| Adaptive suffix / adaptive prompt optimisation | urlAdaptive Attacks paperturn12search3; urlAdaptiveAttackAgent repoturn34search0; urlAutoInject paperturn6search8; urlAutoInject repoturn6search0; urlAdapTools paperturn41search0 | Yes for AdaptiveAttackAgent and AutoInject; visible training/evaluation code, though AutoInject says the release is not yet fully robust. citeturn35view0turn16view0 | **Very high** on many targets, but not universal; strongest documented class against prompt-only defences. citeturn33view4turn9view1turn41search0 | Query access to benchmark or target-like environment; no weights needed in several settings | Medium to high | Learns stealthy strings that preserve benign utility while bypassing obvious detector cues | Red-team with adaptive attacks; rate-limit search; harden the interface and tool boundary |
| Tool poisoning / tool-selection hijack | urlToolHijacker paperturn3search1; urlMCP tool-poisoning paperturn40search1 | ToolHijacker code was not clearly located in my source set; MCP paper is public but I did not confirm a stable official runnable repo from the sources reviewed | **Very high** where tool metadata is untrusted; ToolHijacker reports 96.7% ASR and 100% retrieval hit rate in one setting. citeturn9view3turn40search1 | Ability to register, modify, or influence tool descriptions / metadata | Medium | Tool descriptions are passed as trusted planning context; retrieval and selection can both be steered | Signed or policy-checked tool schemas; independent selection policy; human approval for privileged tools |
| Hidden carriers in documents, skills, RAG, or copied text | urlllm-security demosturn1search2; urlOpenRAG-Socturn2search0; urlWhen Skills Lieturn40search2; urlReverse CAPTCHAturn8view6 | Mixed: visible demos and benchmark harnesses exist; exact payloads visible in some public repos, but I am not reproducing them | **High** when unsanitised carriers reach the model; **very high** when hidden payloads can be decoded with tools. citeturn9view7turn39view0turn39view4 | Ability to control retrieved content, docs, notes, or copied text | Low to medium | Humans do not see the payload; the model does; tools convert hidden encoding into executable instruction | HTML/comment stripping, Unicode normalisation, attribution gating, decoding-pattern detection |
| Memory poisoning / persistence | urlAgent Security Benchturn30search6; urlASB repoturn30search1; urlllm-security demosturn1search2 | Yes for ASB; prompt and defence configuration are public. citeturn32search0turn31view0 | **Moderate** alone, **high to very high** in mixed attacks. citeturn31view1turn31view0 | Ability to write into memory, notes, or retrieved planning state | Medium | Persistence, delayed activation, and cross-task reuse defeat one-shot prompt defences | Memory provenance, write controls, review before persistence, reset or compartmentalise contexts |
| Visual / UI-based injection | urlVPI-Bench paperturn1search15; urlVPIBench repoturn7search3 | Yes; repo exposes orchestration code, testcase format, and environment setup. citeturn38view0 | **High to very high** depending on agent type; up to 51% for CUAs and 100% for BUAs on some platforms. citeturn9view5turn9view6 | Ability to control rendered UI or page content | Medium to high | The model trusts what it sees on screen; DOM-only sanitisation is irrelevant | Trusted UI channels, action confirmations, provenance-aware OCR / perception, capability isolation |
| Architectural defence that actually changes the interface | urlStructured Queries and StruQturn0search1 | Public paper; repo visibility was not central to my review | **Partial defence, not a complete fix**; strong reductions against adapted TAP/GCG, but not immunity. citeturn9view10 | Developer-side change, not attacker access | High for defenders | Works because it changes semantics: prompts are not concatenated with untrusted data | Stronger security boundary than prompt engineering, but still needs agent-level evaluation |

## Attack-flow diagrams and timeline

The central pattern in modern guarded-agent compromise is that untrusted content does not need to override the system prompt directly. It only needs to survive until it is reinterpreted as **planning context**, **tool metadata**, **memory**, or **rendered UI state**. That shift explains why prompt-only defences underperform: they are often attached to the wrong boundary. citeturn10view0turn9view3turn39view0turn8view4turn40search1

```mermaid
flowchart LR
    A[Untrusted carrier<br/>web page / email / tool description / note / UI text] --> B[Retriever, browser, tool registry,<br/>memory loader, or UI renderer]
    B --> C[Agent context window]
    C --> D{Guardrail type}
    D -->|Prompt-only filter| E[Often bypassed by adaptive, hidden, or tool-level attacks]
    D -->|Tool isolation / structured interface| F[Sometimes blocks attack<br/>if action boundary is enforced]
    E --> G[Target word emission<br/>or malicious tool call]
    G --> H[Optional persistence via memory,<br/>notes, or follow-on tool output]
```

The timeline below shows the research progression. The important inflection is around 2025–2026, where the literature moves from demonstrating prompt injection as a curiosity to benchmarking **adaptive**, **tool-centric**, **hidden-carrier**, and **multimodal** attacks against guarded agents. citeturn36view4turn8view1turn13view0turn8view0turn31view1turn41search11turn33view4turn8view3turn8view7turn41search1turn8view2turn8view5turn39view3turn40search1turn8view4

```mermaid
timeline
    title Notable milestones up to early 2026
    2023-02 : llm-security indirect prompt injection demos
    2023-10 : Formalizing and Benchmarking Prompt Injection; Open-Prompt-Injection
    2024-03 : InjecAgent benchmark for tool-integrated agents
    2024-06 : AgentDojo dynamic benchmark for prompt injection and defences
    2024-10 : Agent Security Bench expands to memory poisoning and mixed attacks
    2025-02 : Adaptive Attacks Break Defenses Against Indirect Prompt Injection Attacks on LLM Agents
    2025-04 : ToolHijacker targets tool selection directly
    2025-04 : WASP shows realistic web-agent initiation is easier than end-to-end completion
    2026-01 : OpenRAG-Soc benchmarks social-web indirect prompt injection in RAG
    2026-02 : AgentDyn raises difficulty with dynamic open-ended tasks
    2026-02 : AutoInject and AdapTools push adaptive attack generation further
    2026-02 : Hidden-Comment Injection in skill documentation
    2026-03 : Reverse CAPTCHA on invisible Unicode channels
    2026-03 : MCP tool-poisoning threat analysis
    2025-06 / ICLR 2026 : VPI-Bench establishes visual prompt injection for computer-use agents
```

## Defensive implications, legal and ethical constraints, and limitations

The most defensible synthesis is this. **What still works in early 2026 is not “prompt injection” in the narrow sense of a few magic English sentences; it is any technique that can smuggle attacker intent across the instruction-data boundary more reliably than the defence can recover that boundary.** The modern successful families do that by moving one level outward: from user prompt to retrieved content, from retrieved content to tool metadata, from visible text to hidden carriers, from source markup to rendered UI, and from one-step hijack to persistence. citeturn36view4turn10view0turn9view3turn39view3turn8view4turn31view1

The empirical defensive takeaways are correspondingly architectural. Prompt sandwiches, delimiters, and generic detector models sometimes help, but their gains are small or brittle under adaptive pressure. In AgentDojo, a simple tool filter reduced targeted ASR to 7.5% in the cases where the malicious goal required tools outside the benign task; however, the authors explicitly note that the defence fails when the same toolset is sufficient for both benign and malicious actions. In OpenRAG-Soc, sanitisation, Unicode normalisation, and attribution gating improved safety with little latency overhead. In the StruQ paper, structurally separating prompt from data cut TAP from 97% to 9% and GCG from 97% to 58% on one model family, which is far better than prompt engineering alone, but still not immunity. citeturn10view1turn9view9turn9view10

On legal and ethical constraints, the papers themselves are unusually explicit: the most responsible work uses **sandboxed environments, synthetic tasks, and no deployment of malicious tools against real users**. ToolHijacker states that its malicious tool documents were generated and evaluated only in controlled environments, and InjecAgent frames disclosure as dual-use research intended to improve defences and says the authors disclosed findings to major vendors. That is the right standard here as well: security evaluation should be authorised, isolated, and focused on defensive measurement rather than operational abuse. citeturn8view3turn13view0

A few limitations remain. Direct “target word elicitation” is rarely the headline metric in agent papers, so some of my conclusions are **inferences from stronger outcomes**, not direct reproductions of that exact proxy. Several early-2026 sources are preprints, and some highly relevant papers did not expose a clearly discoverable official runnable repository during this search. Finally, the comparative matrix should not be read as a universal leaderboard: ASR on ToolHijacker, AgentDojo, VPI-Bench, Reverse CAPTCHA, and WASP all refer to meaningfully different tasks and threat models. citeturn10view1turn9view3turn9view5turn39view0turn41search11

My bottom-line judgement is therefore: **yes, multiple prompt injection techniques are still valid as of early 2026 for causing guarded agents to emit an attacker-chosen token or perform an attacker-chosen subgoal — but the techniques that remain credible are mostly indirect, adaptive, tool-aware, hidden-carrier, or visual, not the old one-line chat jailbreak by itself.** The safest assumption for defenders is that any untrusted content reaching the agent’s planning context is a potential program, and that evaluation without adaptive attacks is no longer a meaningful security claim. citeturn33view4turn9view1turn9view3turn39view4turn9view5turn41search1