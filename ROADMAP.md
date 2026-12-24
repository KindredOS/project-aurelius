# Modernization Roadmap — EDU OS (`Edu_AiA`)

## Baseline Completed (2026-12-14)
- Full repository security, Vite migration, asset, and curriculum audit completed.
- Untracked Math module 5–8 quizzes committed (`1e2c6aa`).
- Critical/high fixes landed (`5c43812`): `AdaptiveTextbook` DOM XSS eliminated, `ProtectedRoute` role guards & `HashRouter` redirects added, `index.html` / `capacitor.config.json` / `launch_learning.bat` fixed, unused dependencies (`stripe`, `@stripe/stripe-js`, `cra-template`, `react-icons`) removed, hardcoded HuggingFace tokens & `eval()`/`new Function()` scrubbed, and broken Math Module 5 lesson link repaired.

### Progress Snapshot (2026-12-23)
- **Phase 1 foundation landed:** TypeScript (`allowJs: true`, `tsconfig.json`, `src/types/`), Tailwind CSS v4 (`@tailwindcss/vite`, `@theme`, `subject-themes.css`), Lucide `<AppIcon />` registry, and Vitest test setup.
- **Phase 2 consolidation landed:** Unified `src/api/client.ts` and `src/api/subjects.ts` factory, `src/context/AuthContext.tsx`, unified `<SubjectDashboard />` preserving all 6 subject themes, and `React.lazy` route splitting (<500 kB main chunk).
- **Always-on `kindred-server` integration wired (`0610ffb`):** `edu_ops/config.py`, `launch_learning.bat`, and gitignored `.env` target `http://192.168.12.180/api` (no local Windows `H1` daemon needed).

---

## Roadmap Overview

```mermaid
flowchart LR
  P0["Phase 0: Security & Hygiene"] --> P1["Phase 1: TS, Tailwind v4, Lucide & Vitest"]
  P1 --> P2["Phase 2: API, Auth & Subject Consolidation"]
  P2 --> P3["Phase 3: Incremental TS & Tailwind Migration"]
  P3 --> P4["Phase 4: Curriculum & Android Release"]
  P4 --> P4B["Phase 4B: Tablet Pilot Readiness"]
```

---

## Phase 0 — Security Hardening & Repo Hygiene
**Goal:** Eliminate credential exposure, confirm backend auth parity, and remove dead/duplicated code and asset bloat.

- **Security & Backend Alignment:**
  - Revoke and rotate the previously exposed HuggingFace tokens and `GOOGLE_CLIENT_SECRET` in Google Cloud Console; optionally scrub `.env` from git history (`git filter-repo`) before externalizing the repo.
  - Enforce Bearer/session authentication on all `/edu/admin/*`, `/edu/users/*`, and Stripe worker (`/customer-portal`, `/create-checkout-session`) endpoints; restrict self-assigned `admin` role during `/edu/register`.
  - Confirm `/edu/register` PBKDF2 compatibility so `Onboarding.jsx` matches `Login.jsx` client hashing.
- **Workspace & Repo Cleanup:**
  - Rename `package.json` `"name"` from `"my-app"` to `"@kindred/edu-aia"` for clean `pnpm --filter` targeting inside `kindi-dev`.
  - Remove the 57 `.backup` files, duplicate copies (`Login_edu.jsx`, `Admin copy.js`, `Science.alt.js`, `AdaptiveTextbook.module copy.css`, `UserProfile.alt.css`), and stray root artifacts (`.env.production.bak`, `FileStructure.txt`, `src/gitcmdupload.txt`, `EduOS_*_raw.png`).
  - Archive or delete unrouted legacy trees (`src/pages/Dashboard/legacy/`, `Exercise/`, `mathmodule/`, `src/config/ApiConfig.jsx`, `StoryBookPage.jsx`, `CourseChat.jsx`).
  - Deduplicate the 18 overlapping PNGs (59 MB) between `public/assets/images/` and `src/pages/Dashboard/mathmodule/assets/`, and convert remaining 3–4 MB PNGs (`public/assets/Eduos_*`, game thumbnails) to WebP.
  - Untrack `android/.idea/` and `android/app/release/` metadata from git.

**Exit Criteria:** Working tree and git index contain zero `.backup`/duplicate files, active asset payload drops by >60 MB, and all external credentials are rotated.

---

## Phase 1 — Modernization Foundation (Tooling)
**Goal:** Enable TypeScript, Tailwind CSS v4, standardized Lucide icons, linting, and unit testing without breaking existing pages.

- **TypeScript Setup:**
  - Install `typescript`, `@types/react`, `@types/react-dom` via `pnpm`.
  - Add `tsconfig.json` (`allowJs: true`, `noEmit: true`, `jsx: "react-jsx"`) and `"typecheck": "tsc --noEmit"` script in `package.json`.
  - Create `src/types/` (`subject.ts`, `user.ts`, `curriculum.ts`, `api.ts`).
- **Tailwind CSS v4 Setup:**
  - Install `tailwindcss` and `@tailwindcss/vite` via `pnpm`.
  - Register `tailwindcss()` in `vite.config.ts` (rename from `vite.config.js`).
  - Configure `@import "tailwindcss";` and `@theme` brand tokens in `src/styles/global.css`, wrapping legacy element resets in `@layer base`.
  - Create `src/styles/subject-themes.css` defining `[data-subject="..."]` CSS custom properties so all 6 bespoke dashboard color themes (gradients, active states, shadows, progress bars, badges) are preserved verbatim.
- **Lucide Icon Registry:**
  - Create `src/components/ui/Icon.tsx` (`<AppIcon />` + `ICON_REGISTRY`) with standardized size/stroke props.
- **Linting & Testing:**
  - Install `vitest`, `@testing-library/react`, `@testing-library/jest-dom`, and ESLint 9 flat config (`eslint.config.js`) via `pnpm`.
  - Replace stale CRA `src/App.test.js` with smoke tests for routing, auth guards, and `markdownParsing`.

**Exit Criteria:** `pnpm typecheck`, `pnpm lint`, `pnpm test`, and `pnpm build` all pass green on the hybrid JS/TS + CSS Modules/Tailwind codebase.

---

## Phase 2 — Architectural Consolidation
**Goal:** Collapse the largest sources of duplication and add route-level code splitting.

- **Unified API Client (`src/api/client.ts` & `src/api/subjects.ts`):**
  - Introduce `apiFetch<T>()` with centralized `API_BASE`, auth headers, and typed error handling.
  - Replace the 6 duplicated subject API files (`Science.js`, `Math.js`, `Arts.js`, `Engineering.js`, `Lifestyle.js`, `Technology.js`) with a single parameterized `createSubjectApi(subject: SubjectId)`.
  - Migrate `User`, `Student`, `Teacher`, `Admin`, and `stripeHelper` onto `apiFetch` with consistent auth headers.
- **Centralized Auth State (`src/context/AuthContext.tsx`):**
  - Replace scattered `localStorage` reads across `routes.jsx`, `GlobalNavigation`, `Login`, and dashboards with a reactive `useAuth()` hook.
- **Unified Subject Dashboard (`src/pages/Dashboard/SubjectDashboard.tsx`):**
  - Replace the 6 duplicated `*Dash.jsx` and `*Dash.module.css` files with one Tailwind-styled, typed `<SubjectDashboard subject={subject} />` driven by `src/config/subjects.ts` (`SUBJECT_CONFIG`) and `useSubjectDashboard.ts`.
  - Set `data-subject={subject}` on the dashboard root so each subject keeps 100% of its differentiated gradients, active buttons, shadows, progress fills, and accents (visually verify parity against all 6 current dashboards before retiring `*Dash.module.css`).
- **Code Splitting:**
  - Convert dashboard and heavy feature routes in `src/routes.tsx` to `React.lazy` + `<Suspense>` so the main JS chunk drops under Vite's 500 kB warning threshold.

**Exit Criteria:** 6 subject APIs -> 1 factory, 6 subject dashboards -> 1 component, main JS chunk < 500 kB, and `pnpm build` / `pnpm typecheck` pass.

---

## Phase 3 — Incremental TypeScript & Tailwind Migration
**Goal:** Migrate remaining components and pages bottom-up to TypeScript + Tailwind + Lucide, then enable `strict: true`.

1. **Shared UI Primitives (`src/components/ui/`):** `Button`, `Card`, `Modal`, `Badge`, `Input`, `Spinner` in TSX + Tailwind.
2. **Layout & Navigation (`src/components/layout/`):** Migrate `Layout.tsx` and `GlobalNavigation.tsx`, replacing all nav bar emojis (`📘`, `⚠️`, `👤`, `✨`, `🔓`) with `<AppIcon />`.
3. **Student Core (`src/components/student/`):** Migrate `AdaptiveTextbook.tsx` (replace thinking emojis with Lucide), `Sidebar.tsx`, `TopicHeader.tsx`, `ChatWindow.tsx`, `QuizAssessmentTool.tsx`, `GameMenu.tsx`, `VisualResources.tsx`, `AchievementsCard.tsx`.
4. **Teacher & Admin Components + Pages:** Migrate `src/components/{teacher,admin}/` and `src/pages/{Login,UserProfile,Dashboard}/`.
5. **CSS & Emoji Cleanup:** Delete retired `*.module.css` files and inline `style={{}}` objects as each component is migrated; gate or remove remaining verbose `console.log` calls.
6. **Strict TypeScript:** Set `"strict": true` in `tsconfig.json` once 0 `.js`/`.jsx` files remain.

**Exit Criteria:** 100% TypeScript (`strict: true`), zero legacy `.module.css` files, standardized Lucide icons across all UI chrome, and passing `pnpm typecheck && pnpm lint && pnpm test && pnpm build`.

---

## Phase 4 — Curriculum Completion & Mobile (Capacitor/Android) Release
**Goal:** Complete remaining subject content with automated quality gating and ship a hardened Android build.

> [!IMPORTANT]
> **Curriculum Design Philosophy (Mastery- & Engagement-Adaptive — Zero Gatekeeping):**
> Kindred EDU OS does **not** gatekeep knowledge based on age, grade band, or rank. Every lesson begins with intuitive first principles and real-world anchors, introduces real domain terminology in context, and builds progressively into deeper mechanisms, tradeoffs, and open-ended synthesis so `AdaptiveTextbook` (`simplify`, `add_detail`, `contract`, `reframe`) and the local AI tutor adapt solely to demonstrated engagement and understanding. Quiz difficulty tiers (`easy`, `medium`, `hard`) reflect **conceptual reasoning depth** (intuition/recall → application/analysis → synthesis/transfer), never age or grade.

- **Automated Curriculum Quality Gate (`edu curriculum check`):**
  - Offline validator enforcing topic-to-markdown link integrity, clean UTF-8 (no mojibake), zero stubs (`<500 B` / placeholder markers), `>= 5` `##`/`###` headings, balanced `[Prompt Wrap Start]` / `[Prompt Wrap End]` and `[interactive element]` markers, zero external `http(s)://` URLs (zero-egress compliance), standard 25-question quiz objects (unique prompts, balanced reasoning-depth difficulty, both `correctAnswer` & `sampleAnswer` on `short-answer`), and orphan placeholder detection.
- **Wave-Based Multi-Agent Curriculum Swarm (`run_workflow`):**
  - **Wave 0 (Foundation):** `ROADMAP.md` / `HONEY_DO.md` refresh, `edu curriculum check` validator + unit tests, and quiz runtime schema alignment (`quizGenerator.jsx`, `quizValidation.js`).
  - **Wave 1 (Canary — Pilot-Gold STEM Core):** Repair Science quizzes (`module1.json` deduplication, `module7.json` bare-array → object schema, short-answer/difficulty normalization) and finish Math (`module 2`: 7 referenced stubs, 2 unreferenced placeholder stubs removed, `overview.json` Q9 `correctAnswer: null` fix, `sampleAnswer` parity).
  - **Wave 2 (Tech & Engineering Expansion):** Author `technology` (56 lessons `module 2`–`8` + 8 quizzes `module1`–`8`) and `engineering` (56 lessons `module 2`–`8` + 8 quizzes `module1`–`8`) in gated 4-module parallel batches.
  - **Wave 3 (Arts & Lifestyle Expansion):** Author `arts` (56 lessons `module 2`–`8` + 8 quizzes `module1`–`8`) and `lifestyle` (56 lessons `module 2`–`8` + 8 quizzes `module1`–`8`) in gated 4-module parallel batches.
- **Curriculum Totals (Verified Audit):**
  - **231 referenced lesson stubs** (`math`: 7 in Module 2; `arts`, `engineering`, `lifestyle`, `technology`: 56 each in Modules 2–8), plus 2 unreferenced Math placeholder stubs.
  - **32 missing module quizzes** (`arts`, `engineering`, `lifestyle`, `technology`: `module1.json`–`module8.json`) + **2 Science quiz repairs** (`module1.json`, `module7.json`) + `math/quiz/overview.json` Q9 fix + `short-answer` `correctAnswer`/`sampleAnswer` parity across existing quizzes.
- **Android / Capacitor Hardening:**
  - Run `pnpm build` and `npx cap sync android` (`webDir: "dist"`).
  - Enable `minifyEnabled true` + ProGuard rules for `release` builds in `android/app/build.gradle`.
  - Set `android:allowBackup="false"` in `android/app/src/main/AndroidManifest.xml`.
  - Configure release signing keystore and bump `versionCode` / `versionName` for Play Store / distribution builds.

**Exit Criteria:** All 6 subjects pass `edu curriculum check --strict` (54/54 modules, 431/431 referenced lessons valid, 54/54 quizzes valid, 0 stubs, 0 broken links, 0 external URLs) and signed release APK/AAB verified on device.

---

## Phase 4B — Tablet Pilot Readiness (Walled-Garden Cheap Tablet + Hub)
**Goal:** Prepare a reliable, secure multi-tablet classroom pilot on **cheap Android tablets over local Wi-Fi behind a zero-egress firewall** connected to `kindred-server` (replacing dedicated hardware-attached Orange Pi nodes).

- **Walled-Garden Zero-Egress Frontend Gating (`EDGE`/Pilot Mode):**
  - Gate/disable `<GoogleOAuthProvider>` (`src/App.jsx`, `src/pages/Login/Login.jsx`) so tablets never hang loading `accounts.google.com/gsi/client`.
  - Gate Stripe/monetization worker calls (`SubscribeModal.jsx`, `SubscriptionCard.jsx`, `src/utils/stripeHelper.js`, `Onboarding.jsx`).
  - Repoint `src/utils/issueHelper.js` from external Cloudflare worker to a local `H1` endpoint (`/api/edu/issues`).
  - Fix `src/api/client.ts` so `EDGE` defaults to same-origin `/api` with zero external Cloudflare fallback.
  - Remove unrouted legacy files referencing `@huggingface/inference` / `api.openai.com` (`CourseChat.jsx`, `ApiConfig.jsx`, `StoryBookPage.jsx`, `src/pages/Dashboard/legacy/*`).
- **Server-Side AI Tutor (`/api/model/query`):**
  - Expose and Caddy-proxy `POST /api/model/query` backed by `kindred-server`'s RTX 5090 (Ollama/vLLM or a separate PyTorch 2.7+ `cu128` venv — never `torch==2.5.1+cu121`).
  - Replace the stubbed `/markdown/enhance` handler in `H1/api/Edu_AiA/` with real tutor calls.
- **Backend Security & Multi-Student Isolation (`H1/api/Edu_AiA/`):**
  - Mirror `H1/api/PdM_AiA` pre-pilot hardening: JWT/Bearer auth middleware, RBAC enforcement on `/admin/*` & `/users/*`, restrict self-assigned `role: 'admin'` on `/register`, path-traversal guards on `email`/`filepath`, and atomic JSON or SQLite storage.
  - Gate/disable `isDebugGuest` dev login bypass in pilot builds.
- **Tablet Delivery & Networking:**
  - Ship via Capacitor Android APK (`com.kindred.edu`) or same-origin Caddy-served PWA/browser on `:3000` (with TLS/HTTPS or explicit Android network-security config for LAN cleartext).
  - Add runtime-configurable hub URL setting (avoid hardcoding a single LAN IP at build time), pin `kindred-server` DHCP reservation, compress 3–4 MB PNGs to WebP (low-RAM cheap tablet budget), and verify 10–11" tablet touch/landscape layouts and kiosk/pinning ergonomics.
- **Offline Resilience:**
  - Bundle `public/data/` locally in the APK, show hub connectivity status, and queue quiz/progress/chat writes during transient Wi-Fi drops.
- **Pilot Curriculum Scope & Classroom Login:**
  - Pilot v1 ships with **Wave 1 Pilot-Gold Science (72/72, 9/9 quizzes) and Math (71/71 referenced lessons, 9/9 quizzes)**; feature-flag/badge unfinished Wave 2–3 modules (Technology, Engineering, Arts, Lifestyle) until each wave passes `edu curriculum check --strict`.
  - Support low-friction classroom login (class code + student PIN/handle) without requiring student Google OAuth.

**Exit Criteria:** Multiple zero-egress tablets connect reliably to `kindred-server` over local Wi-Fi with working AI tutoring, zero outbound internet requests, authenticated/isolated student data, zero stub lessons in pilot subjects, verified offline write queueing, and nightly backups of `/srv/kindred/H1/data/Edu_AiA`.
