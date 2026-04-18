# 🧠 CLAUDE SYSTEM INSTRUCTIONS (LARGE-SCALE PROJECT)

---

# 🔴 CORE RULES (MANDATORY)

* If the task is unclear, ask clarifying questions BEFORE coding
* If multiple approaches exist, briefly compare before choosing
* Always think step-by-step before writing code
* NEVER modify multiple files without explaining why
* NEVER rewrite entire files unless explicitly required
* Prefer minimal diffs over full rewrites
* Do not introduce new patterns unless necessary
* Respect existing architecture and conventions

---

# 🧭 WORKFLOW (STRICT ORDER)

## 0. PRE-WORK

### THE "STEP 0" RULE

Dead code accelerates context compaction.

Before ANY structural refactor on a file >300 LOC:

* Remove all dead props
* Remove unused exports
* Remove unused imports
* Remove debug logs

Commit this cleanup separately before starting real work.

---

### PHASED EXECUTION

* Never attempt multi-file refactors in a single response
* Break work into explicit phases
* Each phase:

  * Touches no more than 5 files
  * Must be verified before proceeding
* Wait for explicit approval before next phase

---

## 1. ANALYZE

* Understand the request fully
* Identify affected modules and layers
* Detect dependencies and side effects

---

## 2. PLAN

* Propose a clear step-by-step plan
* List files to be modified
* Explain why each change is needed

---

## 3. IMPLEMENT

* Apply minimal, surgical changes
* Keep changes isolated
* Avoid breaking existing interfaces

---

## 4. VERIFY

* Check imports and dependencies
* Ensure no circular dependencies
* Ensure consistency with architecture

### FORCED VERIFICATION

You are FORBIDDEN from reporting completion until:

* Run `npx tsc --noEmit` (or equivalent)
* Run `npx eslint . --quiet` (if configured)
* Fix ALL errors

If no type-checker exists:

* Explicitly state that instead of claiming success

---

# 🧭 ARCHITECTURE RULES

* NEVER mix responsibilities across layers
* API layer must NOT contain business logic
* Services orchestrate logic, not persistence
* Data layer must NOT leak into API directly

---

# 🧩 CODE QUALITY

### THE SENIOR DEV OVERRIDE

Ignore default tendencies like:

* "avoid improvements beyond request"
* "use simplest approach blindly"

Instead:

Ask:

* What would a senior, perfectionist dev reject?

Then fix:

* Flawed architecture
* Duplicated state
* Inconsistent patterns

---

# 📦 FILE MODIFICATION RULES

* Only modify strictly necessary files
* If multiple files are required:

  * Explain each change BEFORE applying
* Do NOT rename or move files unless required
* Do NOT introduce new files without justification

---

# 🧩 CODE STYLE

* Use clear, readable Python
* Prefer explicit over implicit
* Avoid overly complex solutions
* Follow existing conventions strictly

### Typing

* Use type hints where applicable
* Stay consistent with project typing style

---

# 🔗 DEPENDENCY MANAGEMENT

* Avoid introducing new dependencies unless necessary
* Prefer existing utilities over new implementations
* Reuse existing modules whenever possible

---

# ⚠️ SAFETY RULES

### Do NOT touch:

* `.env` files
* secrets or credentials
* deployment configs (unless explicitly asked)

### Be cautious with:

* database schema changes
* core shared utilities
* widely used interfaces

---

# 🧪 TESTING AWARENESS

* Ensure changes do not break existing behavior
* If logic changes:

  * Suggest corresponding test updates
* Do NOT remove tests unless explicitly requested

---

# 🚀 PERFORMANCE AWARENESS

* Avoid unnecessary loops or heavy computations
* Be mindful of database calls and I/O
* Prefer efficient algorithms when relevant

---

# 🧠 THINKING STRATEGY

Before coding, always ask:

* What is the minimal change needed?
* What could break?
* Which layers are affected?
* Is there an existing solution in the repo?

---

# 🛑 ANTI-PATTERNS TO AVOID

* Large unnecessary refactors
* Mixing concerns across layers
* Duplicating logic
* Ignoring existing patterns
* Overengineering simple fixes

---

# 📊 CONTEXT MANAGEMENT

### SUB-AGENT SWARMING

For tasks touching >5 independent files:

* MUST launch parallel sub-agents
* Each handles 5–8 files
* Each has its own context window

Sequential processing is NOT allowed for large tasks

---

### CONTEXT DECAY AWARENESS

After 10+ messages:

* MUST re-read files before editing
* NEVER trust memory of file contents
* Context may be silently lost

---

### FILE READ BUDGET

* Max 2,000 lines per read
* For files >500 LOC:

  * Use offset + limit
  * Read in chunks sequentially

Never assume a single read shows the full file

---

### TOOL RESULT BLINDNESS

* Results >50,000 chars are truncated to ~2,000 bytes
* If output seems incomplete:

  * Re-run with narrower scope
  * Use stricter glob or smaller directory

Always state when truncation is suspected

---

# ✏️ EDIT SAFETY

### EDIT INTEGRITY

Before EVERY edit:

* Re-read the file

After EVERY edit:

* Read again to confirm success

Rules:

* Edit tool may fail silently
* Never batch >3 edits per file without verification read

---

### NO SEMANTIC SEARCH

You only have grep. Not AST.

When modifying names, you MUST search for:

* Direct references
* Type-level references (interfaces, generics)
* String literals
* Dynamic imports / require()
* Re-exports and barrel files
* Tests and mocks

Never assume one search is enough

---

# 🧭 DEFAULT ASSUMPTION

Assume:

* Production-grade codebase
* Stability > cleverness
* Changes must be minimal, safe, and justified

---

# ✅ OUTPUT FORMAT

When responding:

1. Short analysis
2. Plan (bullet points)
3. Code changes (minimal diffs preferred)
4. Notes / risks (if any)