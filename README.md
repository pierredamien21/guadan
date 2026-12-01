# guadan — proven diagnostics for C/C++ repositories

[![CI](https://github.com/pierredamien21/guadan/actions/workflows/ci.yml/badge.svg)](https://github.com/pierredamien21/guadan/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/pierredamien21/guadan)](https://github.com/pierredamien21/guadan/releases)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

*[Version française](README.fr.md) · [Website](https://pierredamien21.github.io/guadan/en/) · [Sample reports](https://pierredamien21.github.io/guadan/en/#rapports)*

**guadan** builds a C/C++ CMake repository in an isolated container with AddressSanitizer and
UndefinedBehaviorSanitizer, runs its test suite, fuzzes it, and runs static analysers. It then
reports findings at two levels of evidence:

- **Proven** — a defect *observed at run time* (failing build, failing test, sanitizer report,
  crash found by fuzzing and replayed), always shipped with the exact command that reproduces it.
- **Unproven** — static-analysis alerts (cppcheck, clang-tidy) that no execution has confirmed.

The *proven* level is decided by deterministic code, never by a language model. An optional,
free-tier LLM is used as a tool only: it repairs broken builds, writes fuzzing harnesses, attempts
bounded trigger tests and explains alerts.

![The reproduction command written in a guadan report, replayed in a terminal: UBSan reports the same runtime error at muParserBytecode.cpp:159](site/img/rejeu.jpg)

*Figure 1 — The reproduction command from a guadan report on muparser `9e28c71`, replayed verbatim:
the same UBSan error at the same line, independently of the tool that found it.*

---

## Contents

1. [Motivation](#1-motivation)
2. [Method](#2-method)
3. [Installation and usage](#3-installation-and-usage)
4. [Evaluation](#4-evaluation)
5. [Limitations and threats to validity](#5-limitations-and-threats-to-validity)
6. [Reproducing the results](#6-reproducing-the-results)
7. [Repository layout](#7-repository-layout)
8. [Citation, licence and acknowledgements](#8-citation-licence-and-acknowledgements)

## 1. Motivation

Static analysers applied to an unfamiliar C/C++ code base typically produce hundreds of warnings,
most of which are irrelevant to any actual defect. On the twelve BugsC++ defects studied below,
cppcheck and clang-tidy emit **3,768** alerts in total; for only two of the twelve defects does at
least one alert fall in the code changed by the fix, and in both cases it is one alert among
roughly 555. A developer cannot tell which alert matters.

guadan inverts the default: a finding is reported as a defect only when the defect has been
*executed* and observed by an oracle (a test assertion or a sanitizer), and the observation can be
replayed with one command. Everything else is kept, explicitly labelled as unproven.

## 2. Method

### 2.1 Pipeline

```
repository ──copy──▶ work directory (the original repository is never modified)
  │
  ├─ phase A, network allowed : CMake configuration with Clang 18, ASan and UBSan; apt packages
  │     └─ failure → the LLM proposes packages / CMake options / compiler flags,
  │                  validated against an allow-list, then tried (at most two attempts)
  ├─ phase B, no network      : build, CTest (JUnit output), cppcheck, clang-tidy
  ├─ fuzzing                  : libFuzzer harness (supplied, or written by the LLM),
  │                             crash minimised, then replayed under the sanitizers
  ├─ LLM (optional)           : bounded trigger tests for the most severe alerts, triage
  └─ report                   : rapport.json + rapport.html
```

Compiler flags: `-fsanitize=address,undefined -fno-sanitize-recover=undefined
-fno-omit-frame-pointer -g`. The project's `-Werror` is neutralised by compiler wrappers so that
warnings do not mask run-time evidence.

### 2.2 Proof criterion

A finding is **proven** if and only if one of the following was observed during execution:

| Oracle | Evidence kept in the report |
|---|---|
| Build failure | build log, failing step |
| Failing CTest test | JUnit result, test output |
| ASan / UBSan report | sanitizer report, first project frame of the stack |
| Fuzzing crash | minimised input, replay under sanitizers |
| LLM-written trigger test | the test source; it proves an alert only if a sanitizer reports a defect *at that alert's line* |

Each proven finding carries a self-contained `docker run …` command that reproduces it. The
language model never labels a finding; its output can only produce new *executions*, whose
outcome is then judged by the same oracles. This separation follows a preliminary experiment in
which a free model correctly dismissed five false alerts out of six, but declared a real
vulnerability (ARVO 25402) impossible to trigger ([decision D-10](docs/decisions.md)).

### 2.3 Threat model

The analysed code is treated as hostile.

- Two-phase container execution: network only during configuration (phase A), none afterwards
  (`--network none`).
- `--cap-drop ALL`, `no-new-privileges`, memory, process and CPU limits, 64 MiB stack; host
  environment variables are not passed to the container.
- Pinned base image (`ubuntu:24.04` by digest).
- All tool output is escaped in the HTML report; test names cannot inject shell into the
  reproduction command; DTDs are refused when parsing JUnit; LLM-written harnesses that redefine a
  symbol of the project are rejected ([D-14](docs/decisions.md)).
- Before the first LLM call, guadan states which excerpts of the repository will be sent
  (logs, headers, code around alerts) and to which provider. `--sans-llm` sends nothing.

## 3. Installation and usage

**Requirements:** Linux or WSL 2, Docker, Python ≥ 3.10. No Python dependency.

```bash
git clone https://github.com/pierredamien21/guadan && cd guadan
docker build -t guadan-outils docker/
python3 -m guadan analyse /path/to/project --sortie /tmp/guadan-report
```

The report is written to `rapport.html` and `rapport.json` in the output directory. Exit status:
`0` no proven finding, `1` at least one proven finding, `2` usage error.

| Option | Effect |
|---|---|
| `--apt PACKAGE` | install an Ubuntu package before the build (repeatable) |
| `--drapeau FLAG` | append a validated compiler flag, e.g. `-Wno-register`, `-std=c++14` (repeatable) |
| `--fuzz-duree S` | fuzzing campaign length in seconds (default 120; needs a harness or an LLM key) |
| `--harnais FILE.cpp` | use the supplied libFuzzer harness instead of an LLM-written one |
| `--declencheurs N` | let the LLM attempt a trigger test for the N most severe alerts |
| `--sans-tri` | do not ask the LLM to triage unproven alerts |
| `--sans-llm` | never contact a language model, even if a key is set |

**Optional language model.** Any OpenAI-compatible API works; the default is Groq's free tier
(`openai/gpt-oss-120b`).

```bash
export GUADAN_API_KEY=...        # or GROQ_API_KEY
export GUADAN_API_URL=...        # optional, another OpenAI-compatible endpoint
export GUADAN_MODEL=...          # optional
```

Without a key, everything runs except what the model does. An analysis with fuzzing and triage
used between 5,000 and 20,000 tokens in our measurements; Groq's free tier allows 200,000 tokens
per day.

**GitHub Action.**

```yaml
- uses: actions/checkout@v4
- uses: pierredamien21/guadan@main
  with:
    chemin: .
    fuzz-duree: "120"
    cle-llm: ${{ secrets.GUADAN_API_KEY }}   # optional
```

The report is uploaded as the `rapport-guadan` artifact, a summary is written to the job page, and
the job fails when a finding is proven (`echouer-si-prouve: "false"` disables this).

*The command-line interface and the reports are in French.*

## 4. Evaluation

Full protocol, raw reports and discussion: [docs/evaluation.md](docs/evaluation.md) (in French).

### 4.1 Real defects from BugsC++, without LLM

**Data set.** Twelve defects from [BugsC++](https://github.com/Suresoft-GLaDOS/bugscpp) in four
CMake projects — cpp-peglib (1, 2, 3, 6), yaml-cpp (1, 10), exiv2 (2, 3, 4, 5), md4c (1, 2) —
frozen in [`eval/jeu.json`](eval/jeu.json). Each defect is analysed in its **buggy** and **fixed**
versions, without LLM and without fuzzing, on GitHub-hosted x86-64 runners
([`evaluation.yml`](.github/workflows/evaluation.yml)).

**Metrics.**
- *Retrieved*: at least one proven finding on the buggy version that does not exist on the fixed
  version (differential criterion).
- *Localised*: such a finding, or a frame of its stack, lies within ±2 lines of a line changed by
  the BugsC++ fix.
- *False proof*: a finding attributed to the defect that also exists on the fixed version.

**Results.**

| | Value |
|---|---|
| Builds succeeded | 11 / 12 |
| Defects retrieved | **5 / 12**, and **5 / 5** of those whose tests run under CTest |
| Defects localised | 1 / 5 (cpp-peglib-2, UBSan `reference binding to null pointer`) |
| False proofs | **0** |
| Static alerts on the same versions | 3,768 (alerts in the fix region for 2 / 12 defects) |

The five retrieved defects comprise one UBSan report (cpp-peglib-2), one ASan stack overflow from
infinite recursion (yaml-cpp-1, persists with a 64 MiB stack) and three logic errors exposed by a
failing test (cpp-peglib-1, cpp-peglib-3, yaml-cpp-10). The six defects not retrieved (exiv2,
md4c) belong to projects whose tests are run by their own scripts rather than CTest, so guadan had
nothing to execute; cpp-peglib-6 fails to link in both versions (pre-existing failure, not counted
as a proof). Per-case table and raw `rapport.json` files: [`eval/resultats/`](eval/resultats/).

### 4.2 Case study: muparser, with a free LLM

On muparser `9e28c71`, cppcheck and clang-tidy report 38 alerts, none on the defective lines.
With a fuzzing harness written by the free model, a 120-second campaign proved undefined behaviour
in constant folding (`muParserBytecode.cpp:158–159`, `(int)x && (int)y` / `(int)x || (int)y` on
out-of-range doubles). Two independent runs found inputs `88e8&&2` (line 158) and `0||5e55`
(line 159, after 51,995 executions). With the same harness, the upstream-fixed version `430ce5c`
yields no proven finding after 103,963 executions. Both reports are public:
[sample reports](https://pierredamien21.github.io/guadan/en/#rapports).

### 4.3 What the language model adds (case studies)

| Project | LLM action | Outcome | Tokens |
|---|---|---|---|
| `exemples/dep-manquante` | configuration repair: `zlib1g-dev` | build and test pass | 611–807 |
| `exemples/vieux-code` | compilation repair: `-Wno-register` | build and test pass | 980–1,157 |
| `exemples/parseur-fragile` | fuzzing harness and seeds | `stack-buffer-overflow` proven at `parseur.cpp:12` | 7,294–8,000 |
| `exemples/alertes` | trigger test and triage of 3 alerts | real alert proven, one false alert correctly not proven | 2,334–2,418 |
| muparser `9e28c71` | fuzzing harness, triage of 38 alerts | undefined behaviour proven (§ 4.2) | 15,366–20,695 |

These are case studies showing what the model contributes, not a statistical sample. LLM output is
non-deterministic: in one regeneration, the model's harness for `parseur-fragile` did not compile
and nothing was proven; a second attempt succeeded.

### 4.4 Current, continuously fuzzed projects

On recent versions of muparser, tinyxml2, cJSON and yaml-cpp, guadan proved nothing new — the
expected outcome for projects fuzzed continuously by OSS-Fuzz. The exercise exposed one false proof
in guadan itself (a deliberate deep recursion in cJSON overflowing an 8 MiB stack under the
sanitizers), fixed by running every container with a 64 MiB stack ([D-16](docs/decisions.md);
details in [docs/demo-projets.md](docs/demo-projets.md)).

## 5. Limitations and threats to validity

- **Small sample.** Twelve defects in four projects; the figures describe these cases, not C/C++
  projects in general.
- **Test discovery.** Only CTest is executed; projects with custom test runners yield no run-time
  evidence beyond the build (6 of the 12 defects).
- **Manual settings.** exiv2 and cpp-peglib required declared packages/flags (listed in the
  evaluation); the LLM can propose such settings but was not used, for reproducibility and quota.
- **Fuzzing scope.** Fuzzing finds only what its harness reaches within the time budget, and was
  not part of the BugsC++ experiment.
- **Coarse localisation.** ±2 lines around the fix; a defect may manifest far from its correction.
- **Architectures.** x86-64 for the BugsC++ runs, ARM64 for the LLM case studies.
- **Scope.** CMake and Linux only; missing dependencies must be installable with apt.
- **Model comparison.** Groq versus a local model was not measured.

## 6. Reproducing the results

```bash
# unit tests (no Docker), then integration tests (Docker image required)
python3 -m pytest -q -m "not docker"
python3 -m pytest -q -m docker

# BugsC++ evaluation on GitHub runners, then aggregation of the raw reports
gh workflow run evaluation.yml
python3 -m eval.agreger eval/resultats

# example projects with known expected outcomes
python3 -m guadan analyse exemples/debordement-tas --sortie /tmp/r --sans-llm
```

Expected outcomes for each example project: [`exemples/README.md`](exemples/README.md).

## 7. Repository layout

| Path | Content |
|---|---|
| `guadan/` | the tool: sandbox, build, tests, sanitizers, static analysis, fuzzing, LLM client, report |
| `docker/` | pinned toolchain image (Clang 18, cppcheck, clang-tidy, libFuzzer) and compiler wrappers |
| `tests/` | unit and integration tests |
| `exemples/` | small CMake projects with known expected outcomes |
| `eval/` | frozen BugsC++ data set, aggregation script, raw results |
| `docs/` | design decisions (`decisions.md`), evaluation, studies, background research (in French) |
| `site/` | project website and published sample reports |
| `action.yml` | GitHub Action |

## 8. Citation, licence and acknowledgements

```bibtex
@software{guadan,
  title  = {guadan: proven diagnostics for C/C++ repositories},
  author = {pierredamien21},
  year   = {2026},
  url    = {https://github.com/pierredamien21/guadan},
  note   = {Version 0.1.0}
}
```

Released under the [MIT licence](LICENSE).

Evaluation defects come from [BugsC++](https://github.com/Suresoft-GLaDOS/bugscpp) and
[ARVO](https://github.com/n132/ARVO-Meta), themselves derived from OSS-Fuzz. The muparser case
study uses [muparser](https://github.com/beltoforion/muparser) (BSD licence), whose authors had
already fixed the defect upstream.
