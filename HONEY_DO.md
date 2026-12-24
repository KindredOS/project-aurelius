# Honey-Do Checklist — EDU OS (`Edu_AiA`)

> **Workspace Note:** `Edu_AiA` lives inside the `kindi-dev` `pnpm` workspace (`../pnpm-workspace.yaml`, `../pnpm-lock.yaml`). Always use **`pnpm`** (`pnpm dev`, `pnpm build`, `pnpm add -D ...`) and never commit a local `package-lock.json` inside `Edu_AiA`.

---

## 1. Owner / External Actions (Manual — Outside Frontend Repo)

- [ ] **Rotate exposed HuggingFace tokens:** Revoke the two previously committed `hf_...` tokens in HuggingFace settings and provision scoped environment secrets (`VITE_HF_TOKEN` only if browser inference is still needed, otherwise proxy server-side).
- [ ] **Rotate Google OAuth client secret:** Rotate `GOOGLE_CLIENT_SECRET` in Google Cloud Console (and optionally run `git filter-repo` on `.env` commits before making the repository public/shared).
- [ ] **Verify backend authentication enforcement (`H1` / Cloudflare Workers):**
  - [ ] Require Bearer/session auth on `/edu/admin/*` (`Admin.js` currently sends unauthenticated requests).
  - [ ] Require Bearer/session auth on `/edu/users/*` (`User.js`).
  - [ ] Require caller identity verification on `kos-monetization` Stripe worker endpoints (`/create-checkout-session`, `/customer-portal`).
  - [ ] Restrict `role: 'admin'` self-assignment during `POST /edu/register` (`Onboarding.jsx` `"school"` flow).
- [ ] **Confirm `/edu/register` password hashing:** Verify whether the backend accepts pre-hashed `pbkdf2$sha256$...` passwords during registration so `Onboarding.jsx` can call `pbkdf2ClientHash` just like `Login.jsx`.
- [x] **Push local commits:** `main` synced to `origin/main` (including Wave 0, Wave 1, and comprehensive roadmap handoff).
- [ ] **Android release signing:** Provision release keystore and Play Store app listing metadata for `com.kindred.edu`.
- [ ] **Pin `kindred-server` DHCP reservation:** Bind `192.168.12.180` to MAC `98:b7:85:22:bf:5f` on the T-Mobile `TMO-G5AR` router so LAN endpoints stay stable across reboots.

---

## 2. Quick Wins (<1 Hour — Safe Cleanup)

- [x] **Rename workspace package:** Change `"name": "my-app"` in `package.json` to `"@kindred/edu-aia"` so `pnpm --filter` targets `Edu_AiA` cleanly.
- [x] **Update local launcher:** Updated `launch_learning.bat` to use `%~dp0`, `pnpm dev`, and probe always-on `kindred-server` (`/health/edu`) instead of starting a local Windows `H1` daemon.
- [x] **Delete 57 `.backup` files and duplicate copies in `src/`:**
  - [x] All `*.backup` / `*.alt.backup` / `*.mono.backup` / `*.nuke.backup` / `*.dep.backup` files.
  - [x] `src/api/Admin copy.js`, `src/api/Science.alt.js`, `src/components/student/AdaptiveTextbook.module copy.css`, `src/pages/UserProfile/UserProfile.alt.css`, `src/pages/Login/Login_edu.jsx`.
  - [x] `src/pages/Dashboard/mathmodule/dataseries/unorganizeddata/dataseries 8.EE.C set 1.1 copy.json`.
- [ ] **Remove stray root & template leftovers:**
  - [x] `.env.production.bak`, `FileStructure.txt`, `src/gitcmdupload.txt`, `EduOS_192_raw.png`, `EduOS_512_raw.png`.
  - [ ] Unused CRA starter files (`src/App.css` *(removed)*, `src/logo.svg` *(removed)*, `src/reportWebVitals.js` if telemetry isn't wired).
- [ ] **Archive or remove unrouted legacy directories:**
  - [ ] Confirm whether anything outside `routes.jsx` needs `src/pages/Dashboard/legacy/`, `src/pages/Dashboard/Exercise/`, `src/pages/Dashboard/mathmodule/`, `src/config/ApiConfig.jsx`, `src/pages/Dashboard/StoryBookPage.jsx`, or `src/components/layout/CourseChat.jsx`; delete if obsolete.
- [ ] **Deduplicate & compress image assets:**
  - [x] Remove the 18 duplicated PNGs (59.01 MB) shared between `public/assets/images/` and `src/pages/Dashboard/mathmodule/assets/`.
  - [ ] Convert remaining 3–4 MB PNGs (`public/assets/Eduos_*_generic.png`, `src/components/student/*/games/thumbnails/*.png`, `src/assets/images/Loginalt.png`) to WebP and update references.
- [x] **Clean up Android git tracking:**
  - [x] Untrack `android/.idea/` and `android/app/release/` (`git rm -r --cached ...`) and ignore them in `android/.gitignore`.

---

## 3. Modernization — TypeScript

- [x] Install `typescript`, `@types/react`, `@types/react-dom` via `pnpm add -D -w` or `pnpm --filter @kindred/edu-aia add -D`.
- [x] Create `tsconfig.json` with `"allowJs": true`, `"noEmit": true`, `"jsx": "react-jsx"`, and `"skipLibCheck": true`.
- [x] Add `"typecheck": "tsc --noEmit"` to `package.json` scripts.
- [x] Create `src/types/` (`subject.ts`, `user.ts`, `curriculum.ts`, `api.ts`).
- [ ] Migrate core layer to `.ts`: `src/config/`, `src/api/`, `src/utils/`.
- [ ] Migrate `src/context/AuthContext.tsx` and `src/hooks/` (`useSubjectDashboard.ts`, `useEngagementTracker.ts`).
- [ ] Migrate `src/components/` (`ui/` -> `layout/` -> `student/` -> `teacher/` -> `admin/`).
- [ ] Migrate `src/pages/` and `src/routes.tsx` + `src/App.tsx` + `src/index.tsx`.
- [ ] Switch `"strict": true` in `tsconfig.json` once 0 `.js`/`.jsx` files remain.

---

## 4. Modernization — Tailwind CSS v4

- [x] Install `tailwindcss` and `@tailwindcss/vite` via `pnpm`.
- [x] Rename `vite.config.js` -> `vite.config.ts` and register `tailwindcss()` plugin.
- [x] Update `src/styles/global.css` with `@import "tailwindcss";`, `@theme` tokens matching `stylesBranding.js`, and `@layer base` around legacy resets.
- [x] Create `src/styles/subject-themes.css` defining `[data-subject="..."]` theme variable palettes for all 6 subjects (`science`, `technology`, `engineering`, `arts`, `math`, `lifestyle`) to preserve every dashboard's exact gradients, active states, shadows, progress fills, and accents.
- [ ] Build Tailwind UI primitives in `src/components/ui/` (`Button.tsx`, `Card.tsx`, `Modal.tsx`, `Badge.tsx`, `Input.tsx`).
- [x] Collapse the 6 `*Dash.jsx` + `*Dash.module.css` files into one Tailwind-styled `<SubjectDashboard />` using `data-subject={subject}` and visually verify theme parity on all 6 dashboards before deleting `*Dash.module.css`.
- [ ] Migrate remaining components off `*.module.css` and inline `style={{...}}` (318 occurrences) module-by-module.
- [ ] Delete retired `*.module.css` files and `src/utils/stylesBranding.js` once `@theme` replaces them.

---

## 5. Modernization — Lucide Icons

- [x] Create `src/components/ui/Icon.tsx` (`<AppIcon />` + `ICON_REGISTRY` with standardized `sm`/`md`/`lg` sizes and `strokeWidth={1.75}`).
- [x] Replace raw UI chrome emojis in `GlobalNavigation.jsx` (`📘`, `⚠️`, `👤`, `✨`, `🔓`) with Lucide icons and proper `aria-label`s.
- [ ] Replace thinking/prompt UI emojis in `AdaptiveTextbook.jsx` and any modals/buttons with `<AppIcon />`.
- [x] Replace per-dashboard `iconMap` boilerplate with `ICON_REGISTRY` lookup by topic JSON `"icon"` field.

---

## 6. Architecture, Quality & Performance

- [x] **Unified API & Auth:**
  - [x] Create `src/api/client.ts` (`apiFetch` attaching Bearer/session auth).
  - [x] Consolidate `Arts.js`, `Engineering.js`, `Lifestyle.js`, `Math.js`, `Science.js`, `Technology.js` into `src/api/subjects.ts` (`createSubjectApi`).
  - [x] Create `AuthContext.tsx` to replace scattered `localStorage` reads/writes.
- [ ] **Bundle & Performance:**
  - [x] Add `React.lazy` + `<Suspense>` in `routes.tsx` so main chunk drops below 500 kB.
  - [ ] Gate or remove verbose `console.log` statements (232 occurrences in active `src/`).
- [ ] **Testing & Linting:**
  - [ ] Install `vitest`, `@testing-library/react`, `@testing-library/jest-dom` *(done)*, and ESLint 9 flat config via `pnpm`.
  - [ ] Replace default CRA `src/App.test.js` with tests for `ProtectedRoute`, `markdownParsing` *(done)*, `safeEvaluateMath`, and `useSubjectDashboard` *(added `Icon.test.tsx`)*.
- [x] **Automated Backend Smoke & Agent Check-Ins (`edu` CLI & `edu-mcp`):**
  - [x] Add `H1/api/Edu_AiA/{storage.py, agent.py}` and lightweight `H1/edu_app.py` (`GET /api/edu/agent/diagnostics`, `POST/GET/DELETE /api/edu/agent/checkins`).
  - [x] Build `edu_ops/` (`edu` Typer CLI + `edu-mcp` MCP v2 server) in `Edu_AiA/pyproject.toml`, install editable into `D:\shared\venv`, and register `"edu"` in Antigravity `mcp_config.json`.
  - [x] Add `H1/tests/test_edu_backend.py` and `Edu_AiA/tests/test_edu_ops.py` pytest suites.

---

## 7. Curriculum & Mobile Release

- **Wave 0 — Curriculum Validator & Quiz Runtime Alignment:**
  - [x] Add offline validator (`edu_ops/curriculum.py` + `edu curriculum check`) and pytest suite (`tests/test_curriculum_validator.py`).
  - [x] Fix `short-answer` display fallback in `src/utils/quizGenerator.jsx` (`sampleAnswer || correctAnswer`) and align `src/utils/quizValidation.js` with `correctAnswer`.
- **Wave 1 — Pilot-Gold STEM Core (Science + Math):**
  - [x] Repair `public/data/science/quiz/module1.json` (deduplicate to 25 unique Qs covering all 8 concepts) and `module7.json` (convert bare array to standard quiz object).
  - [x] Normalize Science quizzes (`overview.json`, `module2.json`–`module6.json`, `module8.json`): replace `"correctAnswer": "sample answer"` placeholders, ensure both `correctAnswer` and `sampleAnswer`, and add reasoning-depth `difficulty` tags.
  - [x] Author 7 referenced Math stubs in `public/data/math/markdown/module 2/` (`introduction_to_patterns.md`, `understanding_linear_functions.md`, `function_notation_and_models.md`, `inequalities_in_context.md`, `multiple_representations.md`, `interpreting_real_world.md`, `steam_and_skills.md`).
  - [x] Remove 2 unreferenced Math placeholder stubs (`module 2/hands_on_activities.md`, `module 3/exponents_and_powers.md`), fix `public/data/math/quiz/overview.json` Q9 (`correctAnswer: null`), and populate `sampleAnswer` on Math short-answer Qs.
- **Wave 2 — Technology & Engineering Expansion (batched `run_workflow`):**
  - [ ] `public/data/technology/` (56 stubs in `module 2`–`8` + 8 quizzes `module1.json`–`module8.json` + `overview.json` difficulty tags).
  - [ ] `public/data/engineering/` (56 stubs in `module 2`–`8` + 8 quizzes `module1.json`–`module8.json` + `overview.json` short-answer & difficulty normalization).
- **Wave 3 — Arts & Lifestyle Expansion (batched `run_workflow`):**
  - [ ] `public/data/arts/` (56 stubs in `module 2`–`8` + 8 quizzes `module1.json`–`module8.json` + `overview.json` short-answer & difficulty normalization).
  - [ ] `public/data/lifestyle/` (56 stubs in `module 2`–`8` + 8 quizzes `module1.json`–`module8.json` + `overview.json` difficulty tags).
- **Capacitor Android Release:**
  - [ ] Run `pnpm build` and `npx cap sync android`.
  - [ ] Set `minifyEnabled true` in `android/app/build.gradle` (`release` buildType).
  - [ ] Set `android:allowBackup="false"` in `android/app/src/main/AndroidManifest.xml`.
  - [ ] Verify signed APK/AAB on physical Android device.

---

## 8. Always-On LAN Server (`kindred-server`)

- [x] Wire day-to-day dev/ops tooling (`edu_ops/config.py`, gitignored `.env`, `launch_learning.bat`) to `http://192.168.12.180/api` (no local Windows `H1` daemon needed).
- [ ] Migrate `:3000` on `kindred-server` from legacy `kindred-serve` (`build/`) to same-origin Caddy serving Vite `dist/` from `/var/www/kindred-edu` (requires interactive `sudo` TTY; see `KINDRED_SERVER.md` §4 Option B).
- [ ] Optional: Add `EDU_CORS_ORIGINS` env var support to `H1/edu_app.py` (mirroring `H1/pdm_app.py`).

---

## 9. Tablet Pilot Readiness (Walled-Garden Zero-Egress)

- [ ] **Walled-garden zero-egress frontend gating (`EDGE`/pilot mode):**
  - [ ] Gate/disable `<GoogleOAuthProvider>` in `src/App.jsx` and `src/pages/Login/Login.jsx` so zero-egress tablets never load `accounts.google.com/gsi/client`.
  - [ ] Fix `src/api/client.ts` so `EDGE` defaults to same-origin `/api` with zero Cloudflare fallback.
  - [ ] Gate Stripe/monetization worker calls (`SubscribeModal.jsx`, `SubscriptionCard.jsx`, `src/utils/stripeHelper.js`, `Onboarding.jsx`).
  - [ ] Repoint `src/utils/issueHelper.js` to a local `H1` endpoint (`/api/edu/issues`).
  - [ ] Remove unrouted legacy files referencing `@huggingface/inference` / `api.openai.com` (`CourseChat.jsx`, `ApiConfig.jsx`, `StoryBookPage.jsx`, `src/pages/Dashboard/legacy/*`).
- [ ] **AI tutor backend (`kindred-server` RTX 5090):**
  - [ ] Mount and Caddy-proxy `POST /api/model/query` using Ollama/vLLM or a separate PyTorch 2.7+ (`cu128`) venv.
  - [ ] Replace stubbed `/markdown/enhance` handler in `H1/api/Edu_AiA/` with real tutor inference.
- [ ] **Pre-pilot security hardening (`H1/api/Edu_AiA/`):**
  - [ ] Mirror `H1/api/PdM_AiA` JWT/Bearer auth, RBAC, scrypt hashing, and SQLite/atomic persistence work.
  - [ ] Add path-traversal validation for `email` and `filepath` in subject routers (`science.py`, etc.).
  - [ ] Disable `isDebugGuest` dev login bypass in pilot/production builds.
- [ ] **Tablet packaging & networking:**
  - [ ] Complete `:3000`/HTTPS same-origin Caddy migration on `kindred-server`.
  - [ ] Add runtime hub URL configuration (settings screen or QR onboarding) in `Edu_AiA` instead of hardcoding a LAN IP.
  - [ ] Configure Android TLS / cleartext network-security policy, `minifyEnabled true`, and `android:allowBackup="false"`.
  - [ ] Verify 10–11" tablet touch/landscape ergonomics (plus kiosk/screen pinning) and compress remaining 3–4 MB PNGs to WebP (low-RAM cheap tablets).
- [ ] **Offline resilience:**
  - [ ] Queue quiz, progress, and chat writes locally during Wi-Fi drops and replay on reconnect.
  - [ ] Surface a clear hub connectivity status badge in the UI.
- [ ] **Pilot curriculum scope:**
  - [x] Complete Wave 1 Pilot-Gold Science + Math (`edu curriculum check --subject science --subject math --strict`).
  - [ ] Feature-flag or clearly badge unfinished Arts, Engineering, Lifestyle, and Technology modules until Waves 2–3 pass strict validation.
- [ ] **Classroom ops:**
  - [ ] Verify `contentSafety` staff-flag endpoint wiring and Teacher/Admin dashboard visibility.
  - [ ] Add simple classroom student login (class code + student PIN/handle) that does not require student Google OAuth.
  - [ ] Set up nightly backups of `/srv/kindred/H1/data/Edu_AiA` on `kindred-server`.
