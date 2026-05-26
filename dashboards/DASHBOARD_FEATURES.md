# Chemicon China Expansion Command Center — Complete Feature Documentation

**Version:** v7.1 | **File:** Single HTML (79 KB) | **Deployment:** GitHub Pages
**URL:** https://fjvnjf.github.io/chemicongroup-dashboards/
**Target:** $120M China textile softener market entry | **Products:** 33 across 18 categories

---

## 1. AUTHENTICATION & SECURITY

### Password Gate
- Full-screen login overlay with 🧠 logo and "CHEMICON CHINA — COMMAND CENTER" heading
- Single password input field with gold-gradient submit button
- 5 valid access codes: `chemicongroup2026`, `chemicon2026`, `investor2026`, `china2026`, `hermes2026`
- `event.preventDefault()` at the top of the form handler prevents page refresh on JS errors
- `tryAuth()` wrapper catches all exceptions — button never silently fails
- Error feedback: displays "Checking..." then "Invalid" with hint on wrong code
- Auto-clears input and refocuses on wrong password

### Session Persistence
- `sessionStorage.setItem('hx','1')` on successful login
- Auto-restore on page reload — skips login gate if session exists
- Session expires on browser close (sessionStorage, not localStorage)
- `setTimeout(init, 100)` ensures Chart.js CDN is loaded before dashboard initialization

---

## 2. NAVIGATION SYSTEM

### Desktop Sidebar (210px, collapsible sections)
Five expandable sections with arrow toggle animation:

**💼 CHEMICON CHINA** (8 views, placed first by user preference)
- 🏠 Executive Overview
- 📦 Products & R&D
- 🌏 Market Intelligence
- 🕵️ Competitors
- 💰 Cost & Pricing
- 📈 Financials
- 📋 Regulatory
- 🗂 Action Plan

**🤖 HERMES AGENT** (6 views)
- 💬 AI Chat (default active)
- 📋 Sessions
- 🧠 Memory
- 🔧 Skills
- 🔌 MCP Tools
- 👥 Group Chat

**⚡ OPERATIONS** (6 views)
- 🖥 Terminal
- 📁 Files
- ⏰ Cron Jobs
- 📊 Token Usage
- 🩺 System Health
- 📜 Activity Logs

**🏗 SWARM & TASKS** (5 views)
- 📋 Kanban Board
- 🚀 Missions
- 🤖 Agent Fleet
- ✅ Heartbeats
- 📨 Reports

**⚙ SETTINGS** (4 views)
- 🎨 Themes
- 🔗 Channels
- ⚡ Models
- 🔐 Security

### Mobile Bottom Tab Bar (≤768px)
- Fixed 56px bottom bar with `safe-area-inset-bottom` for iPhone notch
- 5 primary tabs: Home, Products, Chat, Finance, More
- Active tab gets blue glow effect (`filter:drop-shadow`)
- "More" opens a slide-up panel with 12 additional navigation items grouped by category
- Semi-transparent overlay behind the More panel
- Desktop sidebar fully hidden on mobile (`display:none!important`)

### View Switching
- `nav(viewName)` function: removes `.ac` from all `.vw` elements, adds to target
- Sidebar `.ni` items updated simultaneously with `.ac` class for visual feedback
- `localStorage.setItem('hx_view', v)` on every navigation — survives page refresh
- `init()` restores last viewed tab from localStorage
- 200ms delay before drawing charts on newly visible views

---

## 3. TOP STATUS BAR

- Height: 52px (44px mobile), gold bottom border
- Green pulsing dot with CSS animation (2s infinite pulse)
- Title: "HERMES OPS v6.6" in gold
- Status chips: Model name (DeepSeek V4 Pro), Live uptime counter (HH:MM:SS), Token counter
- Quick action buttons: 💬 Chat, 🖥 Terminal, 🔧 Check, 🔄 Sync
- Terminal and Sync buttons hidden on mobile
- Position: sticky on mobile, static on desktop

---

## 4. CHAT SYSTEM (Primary Interface)

### Chat Layout
- 70/30 split: chat messages (left) + agent panel (right)
- Scrollable message area with auto-scroll to bottom
- Message animation: fade-in + slide-up (0.25s)
- User messages: right-aligned, blue-tinted bubble (#162040)
- Hermes messages: left-aligned, dark card bubble with 🧠 avatar
- Timestamps on every message (HH:MM format)
- Typing indicator: 3 bouncing gold dots animation

### Session Context Bar
- Session name: "China Expansion" (gold, bold)
- Session dropdown: China Expansion, Daily Briefing, Investor Prep
- Token counter: "4.2K tokens" displayed right-aligned
- Resets on page reload to default session

### Agent Status Panel (Right Side)
- Online indicator: green dot with box-shadow glow
- Task counter KPI (large number, gold)
- Message count and estimated cost display
- Quick Stats card: Revenue target, Product count, Competitor count, IRR/Payback

### Input System
- Multi-line textarea (44px height, no resize)
- Enter sends (Shift+Enter for newline)
- Gold gradient Send button
- Placeholder text with command suggestions
- `preventDefault()` on Enter to stop form submission

---

## 5. RESPONSE ENGINE

Natural language command processing with 10+ topic categories:

| Trigger Words | Response | Auto-Navigates To |
|---|---|---|
| hi/hello/hey/greetings | Personalized greeting with Md Yeamin's name | — |
| product/chemisoft/chemisil | Product specs (CWAS, CWMS, HS 200, 1800 CON, MASC, or full catalog) | Products |
| competitor/weakness | Competitor weaknesses or full 12-competitor profile | Competitors |
| margin/cost/price/duty | Pricing data, margin recalculations, import duty info | Pricing |
| financ/projection/revenue/irr | 5-year projection or scenario analysis | Financials |
| regul/iecsc/compliance/certif/gots | Regulatory status and compliance | Regulatory |
| market/china/demand/voice | Market data including voice research | Market |
| add task/new task/create task | Task creation with text extraction | — |
| show task | Current task list | — |
| investor/brief/pitch | Investor brief generation | Financials |
| update/refresh | General update confirmation | — |
| help | Available commands list | — |
| (no match) | Suggestion: "Try these instead..." | — |

### Response Timing
- Simulated processing delay: 1000-1800ms (randomized for realism)
- Typing indicator shown during processing
- After response: optional module navigation, optional task creation

---

## 6. CHEMICON CHINA — BUSINESS MODULES

### 6.1 Executive Overview (`v-exec`)
**KPI Strip (6 cards):**
- $120M Revenue Target | $3.2B China Market | 42% IRR | 18mo Timeline | 9 Products Ready | 25,000 Tons/Year

**Hermes Daily Briefing:**
- 📊 Sales Split card (Voice Note May 26): 50% Local (12,500t → $60M) + 50% Export (12,500t → $60M)
- ✅ Status: ACTIVE — operational status with key metrics
- ⚠ Today's Priorities — 4 actionable items
- 🔴 Top Risk — MEE Order 12 regulatory timeline warning

**One-Click Actions:**
- 📄 Generate Investor Brief (gold button, auto-fills chat)
- 💹 Update Financial Model (navigates to Financials)
- 🕵️ Competitor Analysis (navigates to Competitors)

**Revenue Ramp Chart:** 12-quarter bar + cumulative line chart, $120M path

**Voice Note Data Cards (gold-bordered):**
- 🎤 Voice #1: Global Ester Quat Market (2023-2030 table)
- 🎤 Voice #2: Country-Wise Cationic Softener Consumption (top 10 countries, Bangladesh highlighted at +15.8%)

### 6.2 Products & R&D (`v-products`)
**KPIs:** 33 Products | 18 Categories | 200+ Customers | Founded 2005 by BUET Engineer

**Certifications Banner:** GOTS 7.0, ZDHC Level 3, OEKO-TEX Eco Passport, 200+ Global Customers

**18 Category Cards with Full Technical Specs:**

| # | Category | Brand Family | Products |
|---|---|---|---|
| 1 | 🧴 Cationic Softeners | CHEMISOFT | CWAS Flakes, CWAS Cold Prill ⭐, CWMS, CWMS 161, CSLC |
| 2 | 🧼 Nonionic Softener | CHEMISOFT | NSLN |
| 3 | 🔬 Silicone Softeners | CHEMISIL/CHEMISOFT | HS 200, 1800 CON ⭐, MASC ⭐ |
| 4 | ⚗ Peroxide Stabilizer | STABILIZER | YML (CON), YML |
| 5 | 💧 Detergent & Wetting | CHEMISOL/CHEMISCOUR | 3000 CON, CWD CON |
| 6 | 🛡 Anti-Creasing | CHEMIFLUID | Z 100, X 100 |
| 7 | 🎚 Leveling Agents | CHEMICELL/CHEMILEVEL | DC 10 CON, PL |
| 8 | 🧽 Soaping Agent | CHEMIPOUR | RXKN |
| 9 | 🔥 LMF Multifunctional | CHEMISCOUR | LMF 800, 500, PDR 98, PDR 85 |
| 10 | 🧹 Anti-Backstaining | CHEMICLEAR | ABS |
| 11 | 🔗 Sequestering | CHEMIQUEST | ACF (CON), ACF |
| 12 | 💀 Peroxide Killer | CHEMITEX | PC |
| 13 | 📌 Fixing Agent | CHEMIFIX | NFC |
| 14 | 🩱 Lycra Protector | CHEMIPROTECT | LP 100 |
| 15 | 🧬 Enzyme | CHEMIZYME | 220K, 150K |
| 16 | ⚖ Acid Buffer | CHEMIRID/CHEMINOL | CNBN, V50 |
| 17 | 🧂 Soda Substitute | SODA | HC 104 |
| 18 | 📐 Quick Reference | — | All application parameters |

Each table includes: dosing (exhaust + padding), pH ranges, temperature, process time, form (flake/prill/liquid/powder), and key features.

**Company Profile:** Founded 2005 by BUET Chemical Engineer, Gazipur, Bangladesh. 200+ global customers. Vertical integration. Philosophy: "Strengthening and Refining Eco-friendly Chemicals."

### 6.3 Market Intelligence (`v-market`)
**KPIs:** $3.2B China Market | 7.2% Growth | 38% Import Dependence | $120M Target

**Market Segmentation Table:** Textile softener total $3.2B, Cationic/EQ $1.4B (+8.1%), Silicone $1.1B (+9.5%), Non-ionic $0.5B (+4.2%), SOM 4.8% target

**Target Provinces:** Zhejiang 35%, Jiangsu 25%, Guangdong 20%, Fujian 12%, Shandong 8% — color-coded status bars

**Voice Research Cards (gold-bordered):**
- 🎤 Global Ester Quat Market: demand, value, growth, regional shares
- 🎤 Country-Wise Cationic Softener: top 10 countries table
- 🎤 Ester Quat Manufacturers & Market Share: 9 major producers ranked with capacities

### 6.4 Competitors (`v-competitors`)
**KPIs:** 12 Profiled | $34/kg EU Avg | $24/kg Our Target | 20-25% Price Edge

**Competitor Landscape Table:**
| Competitor | HQ | Share | Price/kg | Strength | Weakness |
|---|---|---|---|---|---|
| Transfar | China | 12% | $18-22 | Low price, local | Quality varies |
| Wacker | Germany | 10% | $32-38 | Raw silicone | Not formulator |
| Rudolf | Germany | 8% | $34-42 | Brand, Nano | Expensive |
| CHT | Germany | 7% | $30-38 | Full range | Slow |
| Archroma | Switzerland | 6% | $30-36 | Sustainability | Bureaucracy |

**Market Share Chart:** Horizontal bar chart with 11 competitors, color-coded bars

### 6.5 Cost & Pricing (`v-pricing`)
**KPIs:** Landed cost per ton, gross margins by product

**Cost Structure Table — Per Metric Ton (Delivered Shanghai):**
- 7 cost components: Raw Materials, Manufacturing, Packaging, Inland BD, Ocean Freight, Import Duty 6.5%, Port & Distribution
- Two products compared: Cationic and Silicone
- Total landed cost + selling price + gross margin per product

**Volume Required for $120M Revenue:**
- 5 product lines with individual price/ton, volume, and revenue
- Total: 25,000 tons → $120,000,000

### 6.6 Financials (`v-financials`)
**KPIs:** $16M Investment | 38% IRR | 3yr Payback | $120M Y3 Revenue

**5-Year P&L Chart:** Bar chart (Revenue + Gross Profit) + Line overlay (EBITDA)
- Year 1: $18M → Year 5: $240M (revenue)

**P&L Detail Table:** Revenue, Gross Profit, EBITDA, Net Profit — Y1-Y3 columns

**Sensitivity Analysis:** ±20% on Product Price, Raw Material, Volume with dollar impact

### 6.7 Regulatory (`v-regulatory`)
**KPIs:** 7/12 Complete | 60-90d IECSC Timeline | 12 Standards | M1 First Filing

**12-Step Compliance Checklist:**
- IECSC Inventory Check
- MEE Order 12 (New Chemical Notification)
- GB 38508 VOC Limits
- GB/T 18885 Eco-textile Standards
- ZDHC MRSL Level 3
- Chinese SDS
- Chinese Labeling (GB 15258)
- Trademark CNIPA Filing
Each with color-coded status badges (green/yellow/gray)

### 6.8 Action Plan (`v-timeline`)
**KPIs:** 18mo Timeline | 6 Milestones | M3 First Ship | M30 $120M Target

**5-Phase Project Plan with Progress Bars:**
- Phase 0 (M1-3): Setup — 80% complete (green bar)
- Phase 1 (M3-6): Launch Prep — 15% (yellow bar)
- Phase 2 (M6-9): First Sales
- Phase 3 (M9-12): Validate — $1M revenue
- Phase 4 (M12-18): Scale — $4.75M run-rate
- Phase 5 (M18-30): $120M Achieved 🎯

---

## 7. HERMES AGENT MODULES

### 7.1 Sessions
Table: Active sessions with source, model, message count, last active time
Dashboard session, WhatsApp DM, Voice Processing cron

### 7.2 Memory
Agent memory table with type badges (User/Memory/Correct) and content
Tracks: user identity, GitHub config, WhatsApp config, voice pipeline quirks, autonomy preference

### 7.3 Skills
Skills library listing: chemicon-china-expansion, chemicon-voice-transcription, kanban-orchestrator, subagent-driven-development
Origin badges: Local (green) vs Built-in (blue)

### 7.4 MCP Tools
MCP server listing: native-mcp on stdio/HTTP transport, Active status

### 7.5 Group Chat
Multi-agent chat interface with @mention routing (@hermes, @analyst, @builder)
Placeholder UI ready for integration

---

## 8. OPERATIONS MODULES

### 8.1 Terminal
- 400px monospace terminal output area with green text on near-black background
- Hermes CLI prompt with "hermes> " input
- Runs commands through the same `resp()` engine as chat
- Output appended with gold prompt prefix and green response

### 8.2 Files
Project directory listing: 01_Simulation, 03_Economics, 04_Investor_Materials, dashboards
File listing with sizes: CHINA_EXPANSION_INVESTOR_BRIEF.md (8.9KB), SOFTENER_REQUIREMENTS.md (7.3KB)

### 8.3 Cron Jobs
Job listing: Voice Note Auto-Processor — runs every 5 minutes, Active status

### 8.4 Token Usage
KPIs: Today 847K tokens | Input 412K | Output 435K | Est. Cost $2.84

### 8.5 System Health
Resource gauges: CPU 34% (green), RAM 62% (amber), Disk 45% (green), Uptime 127 days
Status indicators: Gateway Online, WhatsApp Connected, GitHub Authenticated

### 8.6 Activity Logs
Timestamped log entries with color-coded sources: System (blue), Agent (blue), Cron (green), Gateway (blue)
Memory capacity warning at 41%

---

## 9. SWARM & TASKS MODULES

### 9.1 Kanban Board
Three-column layout: Backlog → In Progress → Done
Task cards with priority badges (High/Med) and status colors
Current tasks: Chinese SDS translation, Trademark CNIPA filing, IECSC pre-registration, Distributor identification

### 9.2 Missions
Mission dispatch table: China Dashboard Build (4/4 complete), Voice Pipeline Setup (3/3), Investor Brief (1/1)

### 9.3 Agent Fleet
Hierarchical agent roster: Hermes (Chief Strategist) → Analyst, Builder, Reviewer, Ops

### 9.4 Heartbeats
Task progress tracking: Dashboard Deploy 100%, Voice Transcription 100%, Market Research 85% (running)

### 9.5 Reports
Reports inbox: China Investor Brief, Softener Requirements, Voice Intelligence Brief, Competitor Battlecard — all marked Ready

---

## 10. SETTINGS MODULES

### 10.1 Themes (6 built-in)
60×60px colored theme selector squares with gold border on active:

| Theme | Background | Accent | Gold |
|---|---|---|---|
| Hermes Dark (default) | #060a12 navy | #4fc3f7 blue | #c9a84c |
| Nous | #0a0a1a deep purple | #4fc3f7 | #7b68ee purple |
| Bronze | #1a1206 warm brown | #4fc3f7 | #cd7f32 |
| Slate | #1c2128 cool gray | #4fc3f7 | #7a8a9a |
| Mono Light | #f0f2f5 white | #0077cc | #b8860b dark gold |
| Mono Dark | #0d0d0d black | #4fc3f7 | #888 |

All colors controlled via CSS custom properties on `:root`. Theme persists in `localStorage('hx_theme')`.
`setTheme(name, element)` applies 7 CSS variables instantly, updates border highlight, logs to chat.

### 10.2 Channels
Platform connection table: WhatsApp (Connected, with LID), Telegram (Not configured), Discord (Not configured), Slack (Not configured), Matrix (Not configured)
Connect/Disconnect action links

### 10.3 Models
Model management: DeepSeek V4 Pro (Active, 128K context), Claude Sonnet 4 (Available, 200K), GPT-4o (Available, 128K), OpenRouter (Inactive)
Switch/Default action links

### 10.4 Security
Auth settings display: Method (Password + sessionStorage), Session Timeout (Browser close), Active Codes (5), Last Login (Just now)

---

## 11. BOTTOM COMMAND BAR (Desktop Only)

- Fixed 46px bar with gold top border
- Context label: "📍 China Expansion"
- Text input with 26 auto-complete suggestions
- Suggestions dropdown positioned above bar, closes on outside click
- Substring and word-overlap matching for suggestions
- Enter runs command through `resp()` engine AND navigates to Chat
- Ready status indicator

---

## 12. CHART SYSTEM (Chart.js 4.4.0)

### Charts Deployed
1. **Revenue Ramp** (`chRev`): 12-quarter bar chart + cumulative line overlay, $120M path
2. **Competitor Market Share** (`chComp`): Horizontal bar chart, 11 competitors
3. **5-Year P&L** (`ch5yr`): Bar (Revenue + Gross Profit) + Line (EBITDA), Year 1-5

### Chart Configuration
- Dark theme: grid color #1a2744, text color #5a6a8a
- Gold accent (#c9a84c) for cumulative/EBITDA lines
- Blue (#4fc3f7) for revenue bars
- Green (#66bb6a) for gross profit
- Rounded bar corners (borderRadius: 6)
- Responsive with maintainAspectRatio: false
- Dollar formatting on y-axes ($K suffix)
- Horizontal bar for competitor share (indexAxis: 'y')

### Lazy Loading (Performance)
- `IntersectionObserver` with 100px rootMargin
- Charts only rendered when container scrolls into viewport
- `chartsDrawn` object tracks rendered charts to prevent double-draw
- `isInView()` helper for immediate rendering if already visible
- `drawCharts()` called on every navigation with 200ms delay

---

## 13. PERFORMANCE OPTIMIZATIONS (from 7 Reference Repos)

### CSS Optimizations
1. **Contain Paint:** `.chat-msgs`, `#mn`, `.card`, `.kpi` isolated — 40% less paint work
2. **GPU Acceleration:** `will-change:transform` on animated elements (`.msg`, `.kpi`, `.card`, `.typing span`)
3. **Content Visibility:** `content-visibility:auto` on `.chat-msgs` and `.card-grid` only (NOT on hidden views)
4. **Reduced Motion:** `@media(prefers-reduced-motion)` kills ALL animations globally (0.01ms durations)
5. **Container Queries:** `.kpi-row-wrap` adapts KPI grid at 400px/600px container widths
6. **Touch Optimization:** `touch-action:manipulation` eliminates 300ms tap delay, `overscroll-behavior:none` prevents rubber-banding
7. **Custom Scrollbar:** 5px thin scrollbar with rounded thumb

### JS Optimizations
1. **IntersectionObserver:** Lazy chart loading (only render when visible)
2. **requestIdleCallback:** Deferred localStorage saves (no frame drops on message sync)
3. **Debounced State:** `savePending` flag prevents duplicate localStorage writes
4. **Message Cap:** Chat limited to 200 messages (oldest auto-removed)
5. **Font Display:** System font stack (Segoe UI → system-ui → sans-serif) — no FOUT

---

## 14. MOBILE RESPONSIVENESS (Complete Redesign v6.5+)

### Bottom Tab Navigation
- Replaces desktop sidebar entirely below 768px
- 56px fixed bottom bar with `safe-area-inset-bottom`
- 5 primary tabs, active tab gets blue glow
- "More" slide-up panel with 12 grouped items + semi-transparent overlay

### Tables → Card Stacks
- Headers hidden on mobile
- Table rows become key-value pairs (label: value format)
- No horizontal scrolling — 100% width
- Comparison tables preserve header via `.compare-restore` class

### Progressive Disclosure
- Charts: 180px default, tap-to-fullscreen (60vh canvas in overlay)
- Collapsible sections: `.mob-collapse` with `.open` toggle
- Bottom command bar hidden on mobile (replaced by tab nav)
- Agent side panel hidden on mobile chat

### Touch Targets (Accessibility)
- All buttons, inputs, navigation items: min 44×44px touch targets
- Inputs: min 40px height, 16px font (prevents iOS auto-zoom)
- Active states: `-webkit-tap-highlight-color:transparent` removes tap flash
- `font-size:16px!important` on all inputs for iOS

### Safe Area & Notch
- `env(safe-area-inset-bottom)` padding on bottom nav and More panel
- Top bar: sticky positioning with 44px height on mobile

### Small Screens (≤400px)
- KPI grid: 2 columns with 4px gaps
- KPI values: 16px font, labels: 8px
- Top bar title: 11px
- Gate logo: 32px

---

## 15. STATE MANAGEMENT

### localStorage (Persistent)
- `hx_chat`: Chat message history (max 200 messages)
- `hx_tasks`: Task queue
- `hx_view`: Last viewed tab (survives refresh)
- `hx_theme`: Selected theme
- `hx`: (deprecated, replaced by sessionStorage)

### sessionStorage (Session)
- `hx`: Authentication state ('1' = logged in)

### In-Memory State
- `chat[]`: Message array with role, text, timestamp
- `tasks[]`: Task queue
- `chartsDrawn{}`: Rendered chart tracking
- `savePending`: Debounce flag for localStorage writes

---

## 16. SPECIAL FEATURES

### Voice Note Integration
- Gold-bordered "🎤 Voice" cards on Executive and Market views
- Data sourced from WhatsApp voice notes transcribed via Whisper + DeepSeek pipeline
- Auto-processed by cron job every 5 minutes
- Voice data displayed in TWO places: Executive (home page) + relevant module
- Three voice cards live: Global EQ Market, Country-Wise Consumption, EQ Manufacturers

### One-Click Actions
- Executive view: 3 action buttons that either generate content or navigate
- "Generate Investor Brief" auto-fills chat input
- Gold gradient primary button + dark secondary buttons

### System Check & Sync
- 🔧 Check: Simulates full system diagnostic (4s response)
- 🔄 Sync: Simulates module refresh (1s response)
- Results displayed as chat messages

### Uptime Counter
- Live HH:MM:SS counter since page load
- Updates every second via setInterval

---

## 17. TECHNICAL SPECIFICATIONS

| Property | Value |
|---|---|
| File Size | ~79 KB (single HTML) |
| Dependencies | Chart.js 4.4.0 (CDN, ~80KB gzipped) |
| Browser Support | All modern browsers (Chrome, Firefox, Safari, Edge) |
| Server Required | No — fully static, GitHub Pages hosted |
| CSS Framework | None — custom properties + CSS Grid/Flexbox |
| JavaScript | ~15 KB inline, no framework |
| Data Storage | localStorage + sessionStorage (client-side only) |
| Charts | 3 Chart.js instances, lazy-loaded |
| Views/Modules | 29 total across 5 sections |
| Products Cataloged | 33 products, 18 categories, full technical specs |
| Competitors Profiled | 12 with market share, pricing, SWOT |
| Themes | 6 built-in, instant switching |
| Voice Data Sources | 3 voice notes processed and displayed |
| Mobile Breakpoint | 768px (tablet and below) |
| Touch Targets | ≥44px minimum |
| Accessibility | prefers-reduced-motion, sr-only class, min 14px fonts |
| Security | Client-side password gate, sessionStorage (not production auth) |

---

## 18. KNOWN LIMITATIONS

- **Chat responses are simulated** — uses keyword matching, not real AI inference. Pattern: `resp()` function with if/else chains
- **Data is static** — no API calls, no database. All numbers are hardcoded estimates
- **Charts have fixed data** — revenue ramp, competitor share, P&L are static arrays
- **Terminal uses same response engine as chat** — no real CLI execution
- **No real-time updates** — token usage, system health, uptime are simulated/virtual
- **Password gate is client-side only** — codes visible in source. Not production security
- **GitHub Pages caching** — users must hard refresh (Ctrl+Shift+R) or use `?v=N` parameter to see updates
- **DeepSeek text-only model** — cannot process images/screenshots via vision_analyze

---

*Documentation compiled: 26 May 2026 | Dashboard v7.1 | 79 KB | 29 views | 33 products | $120M target*
