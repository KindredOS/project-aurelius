# Architecture — EDU OS (`Edu_AiA` / `project-aurelius`)

## 1. System Overview

**EDU OS (`Edu_AiA`)** is the Kindred Learning OS frontend application supporting student, teacher, and administrator workflows across six core subjects (**Science**, **Technology**, **Engineering**, **Arts**, **Math**, and **Lifestyle**), interactive assessments, AI-assisted adaptive textbooks, educational mini-games, and Stripe-backed subscriptions.

### Tech Stack
| Layer | Current | Target |
|---|---|---|
| **UI Framework** | React `18.3.1` + TypeScript (`allowJs: true`, Vitest) | React `18.3.1` + TypeScript (`strict`) |
| **Build Tool** | Vite `7.2.2` (`@vitejs/plugin-react` + `@tailwindcss/vite`) | Vite `7.2.2` + `@tailwindcss/vite` + `vitest` |
| **Routing** | `react-router-dom` `7.1.1` (`HashRouter`, lazy routes, `AuthContext`) | `HashRouter` + lazy-loaded role routes |
| **Styling** | Tailwind CSS v4 (`@theme` + `subject-themes.css`) coexisting with legacy CSS Modules | Tailwind CSS v4 (`@theme` tokens) + UI kit |
| **Icons** | `<AppIcon />` (`lucide-react` `^0.511.0`) + remaining textbook emojis | Standardized `<AppIcon />` (`lucide-react`) |
| **API & Dashboards** | Unified `src/api/client.ts` & `src/api/subjects.ts` + unified `<SubjectDashboard />` | Typed `apiFetch` + domain APIs + unified dashboards |
| **Mobile Wrapper** | Capacitor `7.4.3` (Android `com.kindred.edu`) | Capacitor `7.4.3` (`webDir: "dist"`, release-hardened) |
| **Package Manager** | `pnpm` workspace (`kindi-dev`) | `pnpm` workspace (`kindi-dev`, shared lockfile) |

---

## 2. Monorepo & `pnpm` Workspace Conventions

`Edu_AiA` is a workspace package inside the **`kindi-dev`** `pnpm` monorepo (`../pnpm-workspace.yaml` and `../pnpm-lock.yaml`):

```yaml
# ../pnpm-workspace.yaml
packages:
  - 'Calm_AiA'
  - 'CRM_AiA'
  - 'Edu_AiA'
  - 'Fina_AiA'
  - 'PdH_AiA'
  - 'PdM_AiA'
  - 'Template_AiA'
```

- **Shared Root Dependencies:** The workspace root (`../package.json`) installs shared dependencies including `dotenv`, `lucide-react`, `reactflow`, and `uuid`, while `../pnpm-lock.yaml` is the single source of truth for dependency resolution across all Kindred AiA apps.
- **Package Manager Rules:**
  - Always run workspace scripts and installs via **`pnpm`** (`pnpm dev`, `pnpm build`, `pnpm add -D <pkg>`, `pnpm --filter @kindred/edu-aia ...`).
  - **Never run `npm install` or commit a local `package-lock.json` inside `Edu_AiA`.**
  - **Package name:** `package.json` `"name"` is already set to `"@kindred/edu-aia"` so `pnpm --filter` targets this app unambiguously within `kindi-dev`.

---

## 3. Runtime & Deployment Modes

`src/api/client.ts` (with `src/api/ApiMaster.ts` as a compatibility shim) resolves `API_BASE` from `import.meta.env.VITE_API_URL` and `import.meta.env.VITE_MODE`:

| `VITE_MODE` | API Base | Behavior & Notes |
|---|---|---|
| `LOCAL` *(default)* | `http://192.168.12.180/api` *(dev `.env` & `edu_ops` default)*; fallback `http://localhost:8000/api` | Targets always-on `kindred-server` (`H1/edu_app.py`) over LAN without a local Windows `H1` daemon. Falls back to `http://localhost:8000/api` when `VITE_API_URL` is unset or when running a local `H1`. |
| `CLOUD` | `https://eduos-worker.shepherdn.workers.dev/api` | Targets Cloudflare Worker API in production web deployments. |
| `EDGE` | `http://192.168.12.180/api` (or `VITE_API_URL` / `http://localhost:8000/api`) | Offline / Kindred Edge mode; subject dashboards unlock local curriculum without cloud subscription checks. |
| **Mobile (Android)** | Configured at build time *(target: runtime hub URL setting)* | Bundled via `pnpm build` into `dist/` and synced into `android/` via `npx cap sync android` (`capacitor.config.json`). |

External worker integrations:
- **Monetization (Stripe Checkout & Customer Portal):** `https://kos-monetization.shepherdn.workers.dev` (`src/utils/stripeHelper.js`, `src/components/SubscriptionCard.jsx`)
- **Issue Reporting:** `https://studybuddy-issue-worker.shepherdn.workers.dev/api/issues` (`src/utils/issueHelper.js`)

---

## 4. Current vs. Target Architecture

### Current Architecture (Post-Audit Baseline)

```mermaid
flowchart TD
  Browser["Browser / Capacitor WebView"] --> HashRouter["HashRouter (App.jsx)"]
  HashRouter --> Routes["routes.jsx (ProtectedRoute + localStorage checks)"]
  Routes --> AuthPages["Login / Onboarding"]
  Routes --> RoleDash["Role Dashboards (Student / Teacher / Admin)"]
  Routes --> SubDash["6x Duplicated *Dash.jsx + *Dash.module.css"]
  SubDash --> Hook["useSubjectDashboard.js (JS)"]
  SubDash --> SharedComp["AdaptiveTextbook / QuizAssessmentTool / GameMenu / Sidebar"]
  AuthPages --> ApiMaster["ApiMaster.js"]
  RoleDash --> ApiMaster
  Hook --> PublicData["public/data/<subject>/{topics,markdown,quiz}"]
  ApiMaster --> SubjectAPIs["6x Duplicated api/<Subject>.js"]
  ApiMaster --> RoleAPIs["User.js / Student.js / Teacher.js / Admin.js"]
```

**Key Current Friction Points:**
- **Duplicated Subject Code:** Six near-identical `*Dash.jsx` + `*Dash.module.css` files and six near-identical `src/api/<Subject>.js` modules (~800+ duplicated lines).
- **Scattered Auth State:** Session state (`userEmail`, `userRole`, `accessRole`, `isPremium`) is read/written directly via `localStorage` across 20+ files instead of a single reactive `AuthContext`.
- **Styling Fragmentation:** 63 CSS Modules + 3 global stylesheets + 318 inline `style={{}}` objects; 6 separate theme mappings in `stylesBranding.js` instead of CSS design tokens.
- **Unchecked JavaScript:** 127 active `.js`/`.jsx` files with no static type checking (`tsc`) or unit test runner (`vitest`).
- **Bundle & Asset Bloat:** Main JS chunk is ~582 kB (no `React.lazy` route splitting), plus ~59 MB of duplicated PNGs and 57 `.backup` files in the tree.

### Target Architecture

```mermaid
flowchart TD
  Browser["Browser / Capacitor WebView"] --> AuthCtx["AuthProvider (src/context/AuthContext.tsx)"]
  AuthCtx --> Router["HashRouter + Lazy Role Routes (src/routes.tsx)"]
  Router --> AuthPages["Login / Onboarding"]
  Router --> RoleDash["Role Dashboards (Student / Teacher / Admin)"]
  Router --> UnifiedDash["Unified <SubjectDashboard subject={id} />"]
  UnifiedDash --> SubjectCfg["Typed SUBJECT_CONFIG (src/config/subjects.ts)"]
  UnifiedDash --> HookTS["useSubjectDashboard.ts"]
  UnifiedDash --> UIKit["Tailwind v4 UI Kit + <AppIcon /> (src/components/ui/)"]
  HookTS --> PublicData["public/data/<subject>/{topics,markdown,quiz}"]
  UnifiedDash --> ApiClient["Typed apiFetch (src/api/client.ts)"]
  RoleDash --> ApiClient
  ApiClient --> SubjectFactory["createSubjectApi(subject) (src/api/subjects.ts)"]
  ApiClient --> DomainAPIs["auth.ts / student.ts / teacher.ts / admin.ts / billing.ts"]
```

---

## 5. Target Directory Blueprint

```text
Edu_AiA/
├── ARCHITECTURE.md
├── ROADMAP.md
├── HONEY_DO.md
├── index.html
├── capacitor.config.json
├── package.json                  # name: "@kindred/edu-aia" (workspace member)
├── tsconfig.json                 # allowJs: true -> strict: true
├── vite.config.ts                # @vitejs/plugin-react + @tailwindcss/vite
├── public/
│   ├── assets/                   # WebP-optimized shared images & achievements.json
│   └── data/                     # 6 subjects x 9 modules (topics, markdown, quiz)
└── src/
    ├── types/                    # Domain contracts (subject, user, curriculum, api)
    ├── config/                   # Typed SUBJECT_CONFIG & runtime env helpers
    ├── context/                  # AuthContext (session, role, token, logout)
    ├── api/
    │   ├── client.ts             # Shared apiFetch (base URL, Bearer auth, errors)
    │   ├── subjects.ts           # Parameterized createSubjectApi(subject)
    │   ├── user.ts / student.ts / teacher.ts / admin.ts
    ├── utils/                    # markdownParsing, quizScoring, pbkdf2, stripe
    ├── hooks/                    # useSubjectDashboard.ts, useEngagementTracker.ts
    ├── styles/
    │   ├── global.css            # @import "tailwindcss"; + @theme tokens + @layer base
    │   └── subject-themes.css    # [data-subject="..."] bespoke dashboard palettes
    ├── components/
    │   ├── ui/                   # Icon.tsx (<AppIcon />), Button, Card, Modal, Badge
    │   ├── layout/               # Layout.tsx, GlobalNavigation.tsx
    │   ├── student/              # AdaptiveTextbook, Sidebar, QuizAssessmentTool, GameMenu
    │   ├── teacher/
    │   └── admin/
    └── pages/
        ├── Login/                # Login.tsx, Onboarding.tsx
        ├── UserProfile/
        └── Dashboard/
            ├── DashboardStudent.tsx / DashboardTeacher.tsx / DashboardAdmin.tsx
            └── SubjectDashboard.tsx   # Replaces 6 separate *Dash.jsx files
```

---

## 6. Core Modernization Pillars

### A. TypeScript (Incremental Bottom-Up Migration)
1. **Non-blocking Entry (`allowJs: true`):** Add `tsconfig.json` with `"allowJs": true`, `"checkJs": false`, `"noEmit": true`, and `"jsx": "react-jsx"`, plus `"typecheck": "tsc --noEmit"` in `package.json`. Vite 7 compiles `.ts`/`.tsx` natively via esbuild without additional plugins.
2. **Domain Contracts First (`src/types/`):**
   - `SubjectId`: `'science' | 'technology' | 'engineering' | 'arts' | 'math' | 'lifestyle'`
   - `UserRole`: `'student' | 'teacher' | 'admin' | 'parent' | 'guest'`
   - `TopicModule`, `TopicConcept`, `QuizFile`, `QuizQuestion`, `UserProfile`, `SubscriptionState`
3. **Migration Order (Bottom-Up):**
   - `src/types/` -> `src/config/` -> `src/api/` & `src/utils/` -> `src/hooks/` & `src/context/` -> `src/components/ui/` -> feature components -> `src/pages/` -> `src/routes.tsx`.
4. **Strictness Ratchet:** Once `0` `.js`/`.jsx` files remain in `src/`, flip `"strict": true` and gate builds on `pnpm typecheck && pnpm build`.

### B. Tailwind CSS v4 (`tailwindcss` + `@tailwindcss/vite`)
1. **Vite 7 Native Integration:** Tailwind v4 uses the `@tailwindcss/vite` plugin directly in `vite.config.ts` with CSS-first configuration (no `tailwind.config.js` or PostCSS config required).
2. **Preserving Kindred Brand Tokens (`@theme`):** The existing colors in `src/utils/stylesBranding.js` and CSS variables already map cleanly to Tailwind palettes:
   ```css
   @import "tailwindcss";

   @theme {
     --color-brand-science: #3b82f6;
     --color-brand-science-dark: #2563eb;
     --color-brand-tech: #8b5cf6;
     --color-brand-tech-dark: #7c3aed;
     --color-brand-engineering: #f59e0b;
     --color-brand-engineering-dark: #d97706;
     --color-brand-arts: #ec4899;
     --color-brand-arts-dark: #db2777;
     --color-brand-math: #ef4444;
     --color-brand-math-dark: #dc2626;
     --color-brand-lifestyle: #10b981;
     --color-brand-lifestyle-dark: #059669;
     --color-status-ok: #22c55e;
     --color-status-warn: #f59e0b;
     --color-status-bad: #ef4444;
   }
   ```
3. **Coexistence & Reset Safety (Strangler Fig):**
   - Existing `*.module.css` files continue to work untouched while components migrate one-by-one.
   - Wrap the legacy `* { margin: 0; padding: 0; box-sizing: border-box; }` rules in `src/styles/global.css` inside `@layer base` (or rely on Tailwind Preflight) so unlayered resets never override Tailwind `p-*` / `m-*` utilities.
   - Eliminate the 318 inline `style={{...}}` attributes in favor of Tailwind utility classes and CSS data/theme classes.

4. **Per-Subject Dashboard Theme Preservation (`data-subject`):**
   - Unifying the 6 `*Dash.jsx` files into `<SubjectDashboard subject={subject} />` shares layout and state logic **without flattening their distinct visual identities**.
   - The root container sets `data-subject={subject}` and reads semantic CSS variables from `src/styles/subject-themes.css` (`--dash-bg`, `--dash-mode-active`, `--dash-mode-shadow`, `--dash-topic-active`, `--dash-topic-shadow`, `--dash-progress-fill`, `--dash-accent`, `--dash-badge-bg`, `--dash-badge-text`, `--dash-badge-border`), consumed by Tailwind utilities (e.g., `bg-[image:var(--dash-bg)]`).
   - Exact palettes preserved from the existing `*Dash.module.css` files:
     - **Science** (`data-subject="science"`): Page bg `linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)`, active `#3b82f6`, shadow `rgba(59, 130, 246, 0.3)`, accent `#4facfe`.
     - **Technology** (`data-subject="technology"`): Page bg & active `linear-gradient(135deg, #667eea 0%, #764ba2 100%)`, shadow `rgba(102, 126, 234, 0.3)`, accent `#667eea`.
     - **Engineering** (`data-subject="engineering"`): Page bg & active `linear-gradient(135deg, #f59e0b 0%, #d97706 100%)`, shadow `rgba(245, 158, 11, 0.3)`, accent `#f59e0b`.
     - **Arts** (`data-subject="arts"`): Rose-gold page bg `linear-gradient(135deg, #f7cac9 0%, #deb7b7 100%)`, active mode `linear-gradient(135deg, #b2598a 25%, #f43f5e 100%)`, active topic `linear-gradient(135deg, #fdf2f8 0%, #ec4899 100%)`, progress `linear-gradient(90deg, #f59e0b 0%, #10b981 100%)`, shadows `rgba(244, 63, 94, 0.3)` / `rgba(236, 72, 153, 0.3)`.
     - **Math** (`data-subject="math"`): Crimson page bg `linear-gradient(135deg, #f44336 0%, #e53935 100%)`, active mode `linear-gradient(135deg, #d44e4e 50%, #dc2626 100%)`, active topic `linear-gradient(135deg, #fef2f2 0%, #ef4444 100%)`, progress `linear-gradient(90deg, #dc2626 0%, #b91c1c 100%)`, shadows `rgba(220, 38, 38, 0.3)` / `rgba(239, 68, 68, 0.3)`.
     - **Lifestyle** (`data-subject="lifestyle"`): Mint/emerald page bg `linear-gradient(135deg, #34d399 0%, #10b981 100%)`, active mode `linear-gradient(135deg, #10b981 0%, #059669 100%)`, active topic `linear-gradient(135deg, #10b981 0%, #34d399 100%)`, progress `linear-gradient(90deg, #10b981 0%, #34d399 100%)`, badge `linear-gradient(135deg, #d1fae5 0%, #a7f3d0 100%)` with `#047857` text and `#bbf7d0` border.

   ```css
   /* Example: src/styles/subject-themes.css */
   [data-subject="arts"] {
     --dash-bg: linear-gradient(135deg, #f7cac9 0%, #deb7b7 100%);
     --dash-mode-active: linear-gradient(135deg, #b2598a 25%, #f43f5e 100%);
     --dash-topic-active: linear-gradient(135deg, #fdf2f8 0%, #ec4899 100%);
     --dash-progress-fill: linear-gradient(90deg, #f59e0b 0%, #10b981 100%);
     --dash-mode-shadow: 0 4px 12px rgba(244, 63, 94, 0.3);
     --dash-topic-shadow: 0 8px 25px rgba(236, 72, 153, 0.3);
   }
   ```

### C. Lucide Icons (`lucide-react`) Standardization
- **Single Icon Wrapper (`src/components/ui/Icon.tsx`):**
  - Expose `<AppIcon name={...} size="sm" | "md" | "lg" className={...} />` with standardized sizes (`sm = 16`, `md = 20`, `lg = 24`) and consistent `strokeWidth={1.75}`.
  - Centralize an `ICON_REGISTRY` mapping topic JSON `"icon"` strings (e.g., `"Brush"`, `"AreaChart"`, `"Atom"`, `"Cpu"`) directly to typed Lucide components instead of maintaining 6 separate `iconMap` objects in subject dashboards.
- **UI Chrome Cleanup:** Replace raw Unicode emojis in navigation, buttons, and status panels (`GlobalNavigation.jsx` `📘`, `⚠️`, `👤`, `✨`, `🔓`; `AdaptiveTextbook.jsx` thinking icons) with accessible Lucide icons + `aria-label` attributes.

### D. Security, Auth & API Boundaries
- **Centralized `apiFetch`:** All endpoints (`User`, `Student`, `Teacher`, `Admin`, `Subjects`, and Stripe billing) must flow through a single HTTP client that attaches `Authorization: Bearer <token>` (or `credentials: 'include'`) and normalizes HTTP error parsing.
- **Client-Side Guardrails:**
  - Never commit API tokens, OAuth client secrets, or Firebase configs in `src/` or `.env` (only public `VITE_*` client config belongs in frontend env).
  - Never use `dangerouslySetInnerHTML`, `eval()`, or `new Function()`. Render markdown via React segment nodes (`parseBoldSegments`) or `react-markdown`.
  - Keep client-side PBKDF2 hashing consistent across login, password upgrade, and registration once backend parity is verified.

---

## 7. Curriculum & Asset Architecture

- **Curriculum (`public/data/<subject>/`):**
  - 6 subjects × 9 modules (`overview`, `module1`–`module8`), each with `topics/*.json`, `markdown/<module>/*.md`, and `quiz/*.json`.
  - Current completion: Science (72/72 lessons, 9/9 quizzes) and Math (66/75 lessons, 9/9 quizzes) are nearly complete; Arts, Engineering, Lifestyle, and Technology each have 16 full lessons, 56 `_Content coming soon._` stubs, and 1/9 quizzes.
- **Asset Policy:**
  - All marketing/card illustrations and game thumbnails must be compressed **WebP** assets stored in a single canonical location (`public/assets/images/` or imported via `src/assets/`), eliminating duplicated 3–4 MB PNGs before running `npx cap sync android`.

---

## 8. Operations CLI (`edu`) & MCP v2 Server (`edu-mcp`)

Installed editable into `D:\shared\venv` from `pyproject.toml` and registered in Antigravity `mcp_config.json` as `edu`:

- **Lightweight H1 Entrypoint (`H1/edu_app.py`) & Agent Router (`H1/api/Edu_AiA/agent.py`):**
  - Runs the EDU OS API router (`/api/edu/*`) without heavyweight LLM preload overhead for rapid local smoke testing.
  - Exposes `/api/edu/agent/ping`, `/api/edu/agent/diagnostics`, and `/api/edu/agent/checkins` (`POST`, `GET`, `GET /latest`, `DELETE`) backed by path-safe atomic JSON storage in `H1/api/Edu_AiA/storage.py` (`EDU_DATA_DIR`).
- **`edu` CLI (`edu_ops/cli.py`):**
  - `edu status [--target local|edge|both] [--frontend]`: probe local `H1`, edge `eduos-worker`, and optional Vite frontend.
  - `edu diagnostics`: inspect live `H1` `Edu_AiA` data directory writability, user counts by role, and agent check-in totals.
  - `edu topics [subject]`: fetch topic lists for one or all 6 subjects (`science`, `technology`, `engineering`, `arts`, `math`, `lifestyle`).
  - `edu smoke [--target local|edge] [--write-roundtrip] [--frontend] [--post-checkin]`: run automated read/write smoke probes (`--json` supported everywhere, exits `1` on failure).
  - `edu agent checkin | list | latest | delete`: post, inspect, and clean up engineering/agent ops check-ins.
- **`edu-mcp` Server (`edu_ops/mcp_server.py`):**
  - Official `MCPServer` over stdio (or `--transport streamable-http --port 8011`) with 3 resources (`edu://status`, `edu://diagnostics`, `edu://agent/latest`) and 8 tools (`edu_status`, `edu_diagnostics`, `edu_smoke_run`, `edu_subject_topics`, `edu_agent_checkins_list`, `edu_agent_checkin_latest`, `edu_agent_checkin_post`, and `confirm=True`-gated `edu_agent_checkin_delete`).

---

## 9. Always-On LAN Server (`kindred-server`)

The lightweight `H1/edu_app.py` backend runs continuously on **`kindred-server`** (`192.168.12.180`) as `kindred-edu-api.service` (`127.0.0.1:8002`), reverse-proxied by Caddy on `:80` at `/api/edu/*` and `/health/edu`, alongside `kindred-serve.service` serving the static site on `:3000`. See [KINDRED_SERVER.md](KINDRED_SERVER.md) for SSH access, CLI/Vite wiring, deployment gotchas (`build/` vs `dist/` and `:3000` → `:80` CORS), and Day-2 troubleshooting.

---

## 10. Tablet Pilot Target Architecture

For classroom/pilot deployments, `Edu_AiA` uses a **Tablet + Hub** topology rather than dedicated hardware-attached edge compute nodes (such as an Orange Pi wired to diagnostic equipment):

```mermaid
flowchart LR
  subgraph Tablets["Student & Teacher Tablets"]
    T1["Tablet Client (Edu_AiA)<br/>Capacitor Android APK (com.kindred.edu)<br/>or locked-down Browser / PWA"]
    Static["Bundled Curriculum<br/>public/data/<subject>/"]
    Queue["Offline Write Queue<br/>(quiz, progress, chat drafts)"]
    T1 --> Static
    T1 --> Queue
  end

  subgraph Hub["Always-On Kindred Server / Classroom Hub"]
    Caddy["Caddy Reverse Proxy<br/>(same-origin HTTPS / HTTP)"]
    EduAPI["H1/edu_app.py<br/>(/api/edu/*, JWT/RBAC, atomic/SQLite storage)"]
    LLM["Local AI Tutor Runtime<br/>(/api/model/query on RTX 5090)"]
    Caddy --> EduAPI
    Caddy --> LLM
  end

  Cloud["Optional Cloud Sync<br/>(eduos-worker / backups)"]

  T1 <-->|"Classroom Wi-Fi / LAN"| Caddy
  EduAPI -.->|"Optional async sync"| Cloud
```

- **Tablet Role (Interactive Client):** Runs the `Edu_AiA` frontend (`com.kindred.edu` Android APK via Capacitor or a same-origin browser/PWA), carries static curriculum assets (`public/data/`) locally for snappy loading and brief Wi-Fi dropouts, and queues student writes when disconnected.
- **Server / Hub Role (Shared State & Compute):** `kindred-server` hosts `H1/edu_app.py` (user/role auth, persistent student progress, teacher/admin dashboards, safety flags), Caddy reverse proxying, and local GPU AI tutor inference on the RTX 5090 (`/api/model/query`).
- **Why this differs from hardware edge nodes:** Because there is no industrial diagnostic sensor bus to wire to a single Orange Pi, tablets serve as low-friction, multi-seat endpoints while centralized persistence, classroom visibility, and LLM tutoring stay on the hub.
