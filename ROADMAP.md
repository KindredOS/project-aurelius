# Modernization Roadmap — EDU OS (`Edu_AiA`)

## Executive Status (2026-12-23)

| Phase | Status | Highlights & Key Commits |
| --- | --- | --- |
| **Baseline** | **Done** | Security audit, Math M5–8 quizzes (`1e2c6aa`), XSS/auth-guard/token-scrub fixes (`5c43812`) |
| **Phase 0 — Security & Hygiene** | **Partial** | Package renamed (`@kindred/edu-aia`), 57 `.backup`/duplicate files & 59 MB duplicate PNGs removed, Android IDE metadata untracked; credential rotation, backend auth enforcement, legacy tree cleanup & WebP compression remain |
| **Phase 1 — Tooling Foundation** | **Landed** | TypeScript (`allowJs: true`), Tailwind CSS v4 (`@tailwindcss/vite`, `@theme`, `subject-themes.css`), Lucide `<AppIcon />`, Vitest setup |
| **Phase 2 — Consolidation** | **Landed** | `src/api/client.ts` + `src/api/subjects.ts` factory, `src/context/AuthContext.tsx`, unified `<SubjectDashboard />` (all 6 themes preserved), `React.lazy` route splitting (`269.55 kB` main chunk) |
| **Always-On `kindred-server`** | **Wired** | `edu_ops/config.py`, `launch_learning.bat`, and gitignored `.env` target `http://192.168.12.180/api` (`0610ffb`); `:3000` Caddy migration optional/deferred |
| **Phase 3 — Full TS & Tailwind** | **Pending** | Incremental `.js`/`.jsx` → `.ts`/`.tsx` + Tailwind migration, emoji/console cleanup, `"strict": true` |
| **Phase 4 — Curriculum & Android** | **Wave 0 & 1 Done** | `edu curriculum check` validator + quiz runtime fixes (`3bcb67e`); **Science (72/72, 9/9) & Math (71/71, 9/9) Pilot-Gold (`0e988ea`)**; Waves 2–3 (`technology`, `engineering`, `arts`, `lifestyle`) + Android release signing remain |
| **Phase 4B — Tablet Pilot** | **Ready** | Docs/architecture locked (`38014a9`); 4 tracks ready: zero-egress frontend gating, `kindred-server` `:3000` Caddy + RTX 5090 `/api/model/query` tutor, `H1/api/Edu_AiA` auth hardening, cheap Android tablet APK + offline queue |

### Standard Verification Commands
```powershell
# Curriculum quality gate (strict)
D:\shared\venv\Scripts\edu.exe curriculum check --subject science --subject math --strict
D:\shared\venv\Scripts\edu.exe curriculum check --strict   # All 6 subjects (after Waves 2-3)

# Python ops & validator tests
D:\shared\venv\Scripts\pytest.exe tests/test_edu_ops.py tests/test_curriculum_validator.py

# Frontend typecheck, unit tests & production build (always pnpm)
pnpm typecheck; pnpm test -- --run; pnpm build

# Live always-on kindred-server smoke checks
D:\shared\venv\Scripts\edu.exe status; D:\shared\venv\Scripts\edu.exe diagnostics; D:\shared\venv\Scripts\edu.exe smoke
```

---

## Baseline Completed (2026-12-14)
- Full repository security, Vite migration, asset, and curriculum audit completed.
- Untracked Math module 5–8 quizzes committed (`1e2c6aa`).
- Critical/high fixes landed (`5c43812`): `AdaptiveTextbook` DOM XSS eliminated, `ProtectedRoute` role guards & `HashRouter` redirects added, `index.html` / `capacitor.config.json` / `launch_learning.bat` fixed, unused dependencies (`stripe`, `@stripe/stripe-js`, `cra-template`, `react-icons`) removed, hardcoded HuggingFace tokens & `eval()`/`new Function()` scrubbed, and broken Math Module 5 lesson link repaired.

### Milestones Landed (2026-12-23)
- **`0610ffb`:** Wired `edu_ops/config.py`, `launch_learning.bat`, and gitignored `.env` to always-on `kindred-server` (`http://192.168.12.180/api`, no local Windows `H1` daemon needed).
- **`38014a9`:** Documented Tablet Pilot Target Architecture (`ARCHITECTURE.md` §10), Phase 4B, and pilot readiness checklist.
- **`3bcb67e` (Wave 0):** Added offline curriculum validator (`edu_ops/curriculum.py` + `edu curriculum check`), unit tests (`tests/test_curriculum_validator.py`), and aligned quiz runtime schema (`quizGenerator.jsx` `sampleAnswer || correctAnswer`, `quizValidation.js` `correctAnswer`).
- **`0e988ea` (Wave 1):** Completed Pilot-Gold **Science** (`72/72` lessons, `9/9` quizzes) and **Math** (`71/71` referenced lessons, `9/9` quizzes) — `0` errors, `0` warnings under `--strict`.

---

## Roadmap Overview

```mermaid
flowchart LR
  P0["Phase 0: Security & Hygiene (Partial)"] --> P1["Phase 1: TS, Tailwind v4, Lucide & Vitest (Landed)"]
  P1 --> P2["Phase 2: API, Auth & Subject Consolidation (Landed)"]
  P2 --> P3["Phase 3: Incremental TS & Tailwind Migration (Pending)"]
  P2 --> P4["Phase 4: Curriculum (W0-W1 Done, W2-W3 Ready) & Android"]
  P4 --> P4B["Phase 4B: Walled-Garden Tablet Pilot (Ready)"]
```

---

## Phase 0 — Security Hardening & Repo Hygiene *(Partial)*
**Goal:** Eliminate credential exposure, confirm backend auth parity, and remove dead/duplicated code and asset bloat.

- **Remaining — Security & Backend Alignment:**
  - Revoke and rotate the previously exposed HuggingFace tokens and `GOOGLE_CLIENT_SECRET` in Google Cloud Console; optionally scrub `.env` from git history (`git filter-repo`) before externalizing the repo.
  - Enforce Bearer/session authentication on all `/edu/admin/*`, `/edu/users/*`, and Stripe worker (`/customer-portal`, `/create-checkout-session`) endpoints; restrict self-assigned `admin` role during `/edu/register`.
  - Confirm `/edu/register` PBKDF2 compatibility so `Onboarding.jsx` matches `Login.jsx` client hashing.
- **Landed — Workspace & Repo Cleanup:**
  - Renamed `package.json` `"name"` to `"@kindred/edu-aia"` for clean `pnpm --filter` targeting inside `kindi-dev`.
  - Removed 57 `.backup` files, duplicate copies (`Login_edu.jsx`, `Admin copy.js`, `Science.alt.js`, `AdaptiveTextbook.module copy.css`, `UserProfile.alt.css`), stray root artifacts (`.env.production.bak`, `FileStructure.txt`, `src/gitcmdupload.txt`, `EduOS_*_raw.png`), and 18 duplicated PNGs (59.01 MB).
  - Untracked `android/.idea/` and `android/app/release/` metadata from git.
- **Remaining — Workspace & Asset Cleanup:**
  - Archive or delete unrouted legacy trees (`src/pages/Dashboard/legacy/`, `Exercise/`, `mathmodule/`, `src/config/ApiConfig.jsx`, `StoryBookPage.jsx`, `CourseChat.jsx`) and unused CRA starter leftover (`src/reportWebVitals.js` if unwired).
  - Convert remaining 3–4 MB PNGs (`public/assets/Eduos_*`, game thumbnails, `Loginalt.png`) to WebP for cheap low-RAM tablets.

**Exit Criteria:** Working tree and git index contain zero `.backup`/duplicate files, active asset payload drops by >60 MB, and all external credentials are rotated.

---

## Phase 1 — Modernization Foundation (Tooling) *(Landed)*
**Goal:** Enable TypeScript, Tailwind CSS v4, standardized Lucide icons, linting, and unit testing without breaking existing pages.

- **Landed:**
  - TypeScript (`typescript`, `@types/react`, `@types/react-dom`, `tsconfig.json` with `allowJs: true`, `"typecheck": "tsc --noEmit"`, `src/types/`).
  - Tailwind CSS v4 (`tailwindcss`, `@tailwindcss/vite`, `vite.config.ts`, `@import "tailwindcss";` + `@theme` tokens in `src/styles/global.css`, `[data-subject="..."]` palettes in `src/styles/subject-themes.css`).
  - Lucide `<AppIcon />` + `ICON_REGISTRY` (`src/components/ui/Icon.tsx`).
  - Vitest + React Testing Library (`src/utils/markdownParsing.test.ts`, `src/config/subjects.test.ts`, `src/components/ui/Icon.test.tsx`, `src/context/AuthContext.test.tsx` — 4 files, 9 tests passing).
- **Remaining:**
  - Add ESLint 9 flat config (`eslint.config.js`) via `pnpm` if not yet configured.

**Exit Criteria:** `pnpm typecheck`, `pnpm lint`, `pnpm test -- --run`, and `pnpm build` all pass green on the hybrid JS/TS + CSS Modules/Tailwind codebase.

---

## Phase 2 — Architectural Consolidation *(Landed)*
**Goal:** Collapse the largest sources of duplication and add route-level code splitting.

- **Landed:**
  - Unified `src/api/client.ts` (`apiFetch<T>()`) and parameterized `src/api/subjects.ts` (`createSubjectApi(subject: SubjectId)` replacing 6 duplicated subject API files).
  - Centralized `src/context/AuthContext.tsx` (`useAuth()`).
  - Unified `<SubjectDashboard subject={subject} />` (`src/pages/Dashboard/SubjectDashboard.tsx`) preserving all 6 bespoke subject themes via `data-subject={subject}`.
  - `React.lazy` + `<Suspense>` route splitting — main JS chunk down to **`269.55 kB`** (`88.55 kB` gzip).

**Exit Criteria:** 6 subject APIs → 1 factory, 6 subject dashboards → 1 component, main JS chunk < 500 kB, and `pnpm build` / `pnpm typecheck` pass. *(Met.)*

---

## Phase 3 — Incremental TypeScript & Tailwind Migration *(Pending)*
**Goal:** Migrate remaining components and pages bottom-up to TypeScript + Tailwind + Lucide, then enable `strict: true`.

1. **Shared UI Primitives (`src/components/ui/`):** `Button`, `Card`, `Modal`, `Badge`, `Input`, `Spinner` in TSX + Tailwind.
2. **Layout & Navigation (`src/components/layout/`):** Migrate `Layout.tsx` and `GlobalNavigation.tsx` (nav bar emojis already replaced with `<AppIcon />`).
3. **Student Core (`src/components/student/`):** Migrate `AdaptiveTextbook.tsx` (replace thinking emojis with Lucide), `Sidebar.tsx`, `TopicHeader.tsx`, `ChatWindow.tsx`, `QuizAssessmentTool.tsx`, `GameMenu.tsx`, `VisualResources.tsx`, `AchievementsCard.tsx`.
4. **Teacher & Admin Components + Pages:** Migrate `src/components/{teacher,admin}/` and `src/pages/{Login,UserProfile,Dashboard}/`.
5. **CSS & Emoji Cleanup:** Delete retired `*.module.css` files and inline `style={{}}` objects as each component is migrated; gate or remove remaining verbose `console.log` calls (232 occurrences).
6. **Strict TypeScript:** Set `"strict": true` in `tsconfig.json` once 0 `.js`/`.jsx` files remain.

**Exit Criteria:** 100% TypeScript (`strict: true`), zero legacy `.module.css` files, standardized Lucide icons across all UI chrome, and passing `pnpm typecheck && pnpm lint && pnpm test -- --run && pnpm build`.

---

## Phase 4 — Curriculum Completion & Mobile (Capacitor/Android) Release *(Wave 0 & 1 Done)*
**Goal:** Complete all 6 subjects with automated strict quality gating and ship a hardened Android build.

> [!IMPORTANT]
> **Curriculum Design Philosophy (Mastery- & Engagement-Adaptive — Zero Gatekeeping):**
> Kindred EDU OS does **not** gatekeep knowledge based on age, grade band, or rank. Every lesson begins with intuitive first principles and real-world anchors, introduces real domain terminology in context, and builds progressively into deeper mechanisms, tradeoffs, and open-ended synthesis so `AdaptiveTextbook` (`simplify`, `add_detail`, `contract`, `reframe`) and the local AI tutor adapt solely to demonstrated engagement and understanding. Quiz difficulty tiers (`easy`, `medium`, `hard`) reflect **conceptual reasoning depth** (intuition/recall → application/analysis → synthesis/transfer), never age or grade.

### Live Verified 6-Subject Status (`edu curriculum check --strict`)

| Subject | Modules | Lessons Valid | Quizzes Valid | Errors | Warnings | Status / Wave |
| --- | :---: | :---: | :---: | :---: | :---: | --- |
| **science** | 9/9 | **72/72** | **9/9** | **0** | **0** | **Wave 1 DONE (`0e988ea`)** |
| **math** | 9/9 | **71/71** | **9/9** | **0** | **0** | **Wave 1 DONE (`0e988ea`)** *(2 full unreferenced M1 lessons preserved)* |
| **technology** | 9/9 | 16/72 | 1/9 | 288 | 25 | **Wave 2A** — 56 stubs (`module 2`–`8`) + 8 quizzes (`module1`–`8`) + `overview.json` difficulty tags |
| **engineering** | 9/9 | 16/72 | 0/9 | 237 | 25 | **Wave 2B** — 56 stubs (`module 2`–`8`) + 8 quizzes (`module1`–`8`) + `overview.json` short-answer & difficulty normalization |
| **arts** | 9/9 | 16/72 | 0/9 | 238 | 25 | **Wave 3A** — 56 stubs (`module 2`–`8`) + 8 quizzes (`module1`–`8`) + `overview.json` short-answer & difficulty normalization |
| **lifestyle** | 9/9 | 16/72 | 1/9 | 232 | 25 | **Wave 3B** — 56 stubs (`module 2`–`8`) + 8 quizzes (`module1`–`8`) + `overview.json` difficulty tags |
| **Total** | **54** | **207/431** | **20/54** | **995** | **100** | **224 stubs + 32 new quizzes + 4 `overview.json` normalizations remaining** |

### Wave 2–3 Multi-Agent Swarm Playbook (`run_workflow`)
Validated by the Wave 1 canary (`0e988ea`):
- **Orchestration & Isolation:** **1 module = 1 `flash` worker** on `workspace="inherit"` (strictly disjoint paths: `public/data/<subject>/markdown/module <N>/*.md` + `public/data/<subject>/quiz/module<N>.json`), launched in **batches of 4 module workers**. Zero merge conflicts.
- **Budget Sizing (Canary Telemetry):** Wave 1 Science-only repair took **2m 34s** and **`910,670` total tokens** (`108,921` input, `32,729` output, `769,020` `cache_read_tokens` — ~84% cached reads). Set `max_tokens=3,500,000`–`4,000,000` per 4-module batch (an earlier `600k` cap tripped prematurely because `total_tokens` includes `cache_read_tokens`).
- **Authoring Contract (Enforced by `edu curriculum check --strict`):**
  - **Lessons:** 8–10 `##` sections (~700–1,000 words), separated by `---`, each with `[Prompt Wrap Start] ... Prompt: ... [Prompt Wrap End]` and `[interactive element]`. Write plain `$45` currency (**never** escape as `\$` — the frontend parser renders plain markdown, not KaTeX). Clean UTF-8, zero raw HTML, zero external `http(s)://` URLs, zero grade/age gatekeeping.
  - **Quizzes:** Canonical JSON object (`{ id, title, metadata, questions }`), **25 unique questions** covering all 8 concepts: **13 `multiple-choice`** (4 options, varied `0..3` integer `correctAnswer`), **6 `true-false`** (boolean), **4 `short-answer`** (populate **both** `correctAnswer` and `sampleAnswer`, never `"sample answer"`), **2 `matching`** (`pairs` + `correctAnswer` map), balanced **`8 easy / 11 medium / 6 hard`** reasoning depth.
  - **Existing `overview.json` Normalization:** Normalize `difficulty` tags on all 4 remaining `overview.json` files and replace `"correctAnswer": "sample answer"` placeholders in `engineering/quiz/overview.json` and `arts/quiz/overview.json`.
- **Gate & Checkpoint:** Run `edu curriculum check --subject <subj> --strict` after each batch, auto-retry only failing modules, and commit each completed subject separately (`technology` → `engineering` → `arts` → `lifestyle`).

### Android / Capacitor Hardening
- Run `pnpm build` and `npx cap sync android` (`webDir: "dist"`).
- Enable `minifyEnabled true` + ProGuard rules for `release` builds in `android/app/build.gradle`.
- Set `android:allowBackup="false"` in `android/app/src/main/AndroidManifest.xml`.
- Configure release signing keystore and bump `versionCode` / `versionName` for Play Store / distribution builds.

**Exit Criteria:** All 6 subjects pass `edu curriculum check --strict` (`54/54` modules, `431/431` referenced lessons valid, `54/54` quizzes valid, `0` errors, `0` warnings) and signed release APK/AAB verified on device.

---

## Phase 4B — Tablet Pilot Readiness (Walled-Garden Cheap Tablet + Hub) *(Ready)*
**Goal:** Run a reliable, secure multi-tablet classroom pilot on **cheap Android tablets over local Wi-Fi behind a zero-egress firewall** connected to `kindred-server` (replacing dedicated hardware-attached Orange Pi nodes).

- **Track A — Walled-Garden Zero-Egress Frontend Gating (`EDGE`/Pilot Mode):**
  - Gate/disable `<GoogleOAuthProvider>` (`src/App.jsx`, `src/pages/Login/Login.jsx`) so tablets never hang loading `accounts.google.com/gsi/client`.
  - Fix `src/api/client.ts` so `EDGE` defaults to same-origin `/api` with zero external Cloudflare fallback.
  - Gate Stripe/monetization worker calls (`SubscribeModal.jsx`, `SubscriptionCard.jsx`, `src/utils/stripeHelper.js`, `Onboarding.jsx`).
  - Repoint `src/utils/issueHelper.js` from external Cloudflare worker to a local `H1` endpoint (`/api/edu/issues`).
  - Remove unrouted legacy files referencing `@huggingface/inference` / `api.openai.com` (`CourseChat.jsx`, `ApiConfig.jsx`, `StoryBookPage.jsx`, `src/pages/Dashboard/legacy/*`).
- **Track B — `kindred-server` Caddy Migration & RTX 5090 AI Tutor:**
  - Optional/recommended: Migrate `:3000` from legacy `kindred-serve` (`build/`) to same-origin Caddy serving Vite `dist/` from `/var/www/kindred-edu` (requires interactive `sudo` TTY; see `KINDRED_SERVER.md` §4 Option B).
  - Expose and Caddy-proxy `POST /api/model/query` backed by `kindred-server`'s RTX 5090 (Ollama/vLLM or a separate PyTorch 2.7+ `cu128` venv — never `torch==2.5.1+cu121`).
  - Replace the stubbed `/markdown/enhance` handler in `H1/api/Edu_AiA/` with real tutor calls.
  - Pin `kindred-server` DHCP reservation (`98:b7:85:22:bf:5f` → `192.168.12.180`) on `TMO-G5AR`.
- **Track C — Pre-Pilot Security Hardening (`H1/api/Edu_AiA/`):**
  - Mirror `H1/api/PdM_AiA` pre-pilot hardening: JWT/Bearer auth middleware, RBAC enforcement on `/admin/*` & `/users/*`, restrict self-assigned `role: 'admin'` on `/register`, path-traversal guards on `email`/`filepath`, and atomic JSON or SQLite storage.
  - Gate/disable `isDebugGuest` dev login bypass in pilot builds.
  - Set up nightly backups of `/srv/kindred/H1/data/Edu_AiA` on `kindred-server`.
- **Track D — Cheap Android Tablet Packaging, Offline Queue & Classroom Ops:**
  - Ship via Capacitor Android APK (`com.kindred.edu`) with Android TLS / cleartext network-security config, `minifyEnabled true`, `android:allowBackup="false"`, and runtime-configurable hub URL (settings screen or QR onboarding).
  - Compress remaining 3–4 MB PNGs to WebP for cheap 2–3 GB RAM tablets; verify 10–11" touch/landscape layouts and kiosk/screen pinning.
  - Bundle `public/data/` locally in the APK, surface a hub connectivity badge, and queue quiz/progress/chat writes during transient Wi-Fi drops.
  - Feature-flag/badge unfinished Wave 2–3 modules until each passes `edu curriculum check --strict`; support low-friction classroom login (class code + student PIN/handle) without Google OAuth.

**Exit Criteria:** Multiple zero-egress tablets connect reliably to `kindred-server` over local Wi-Fi with working AI tutoring, zero outbound internet requests, authenticated/isolated student data, zero stub lessons in pilot subjects, verified offline write queueing, and nightly backups of `/srv/kindred/H1/data/Edu_AiA`.

---

## Next Thread Quick-Start
Two independent tracks are ready to launch immediately on a fresh conversation:
1. **Wave 2A Curriculum Swarm (`technology` Modules 1–8):** Run batched `run_workflow` (4 `flash` module workers per batch, `max_tokens=3,500,000`–`4,000,000`), verify with `edu curriculum check --subject technology --strict`, and commit — followed by Wave 2B (`engineering`), Wave 3A (`arts`), and Wave 3B (`lifestyle`).
2. **Phase 4B Track A (Zero-Egress Frontend Gating):** Gate `<GoogleOAuthProvider>`, fix `client.ts` `EDGE` fallback to same-origin `/api`, gate Stripe UI, repoint `issueHelper.js` to local `/api/edu/issues`, and clean up legacy `@huggingface/inference` files so pilot tablets make zero outbound requests.
