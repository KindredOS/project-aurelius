# Modernization Roadmap — EDU OS (`Edu_AiA`)

## Baseline Completed (2026-12-14)
- Full repository security, Vite migration, asset, and curriculum audit completed.
- Untracked Math module 5–8 quizzes committed (`1e2c6aa`).
- Critical/high fixes landed (`5c43812`): `AdaptiveTextbook` DOM XSS eliminated, `ProtectedRoute` role guards & `HashRouter` redirects added, `index.html` / `capacitor.config.json` / `launch_learning.bat` fixed, unused dependencies (`stripe`, `@stripe/stripe-js`, `cra-template`, `react-icons`) removed, hardcoded HuggingFace tokens & `eval()`/`new Function()` scrubbed, and broken Math Module 5 lesson link repaired.

---

## Roadmap Overview

```mermaid
flowchart LR
  P0["Phase 0: Security & Hygiene"] --> P1["Phase 1: TS, Tailwind v4, Lucide & Vitest"]
  P1 --> P2["Phase 2: API, Auth & Subject Consolidation"]
  P2 --> P3["Phase 3: Incremental TS & Tailwind Migration"]
  P3 --> P4["Phase 4: Curriculum & Android Release"]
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
**Goal:** Complete remaining subject content and ship a hardened Android build.

- **Curriculum Parity:**
  - Fill the **233 stub markdown lessons** (`arts`: 56, `engineering`: 56, `lifestyle`: 56, `technology`: 56, `math`: 9).
  - Author the **32 missing module quizzes** (`arts`, `engineering`, `lifestyle`, `technology`: 8 module quizzes each).
- **Android / Capacitor Hardening:**
  - Run `pnpm build` and `npx cap sync android` (`webDir: "dist"`).
  - Enable `minifyEnabled true` + ProGuard rules for `release` builds in `android/app/build.gradle`.
  - Set `android:allowBackup="false"` in `android/app/src/main/AndroidManifest.xml`.
  - Configure release signing keystore and bump `versionCode` / `versionName` for Play Store / distribution builds.

**Exit Criteria:** All 6 subjects at 72/72 lessons and 9/9 quizzes (0 stubs, 0 broken links) and signed release APK/AAB verified on device.
