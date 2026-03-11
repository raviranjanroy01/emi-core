# 🐛 EMI CORE – Complete Bug & Issue Report

**Total Issues Found: 38** across Critical, High, Medium, and Low severity levels.

---

## 🔴 CRITICAL ISSUES (6)

| # | Issue | Location | Impact |
|---|-------|----------|--------|
| 1 | **Missing Ollama Dependency** | requirements.txt | System crashes at runtime when trying to run ollama commands |
| 2 | **Silent LLM Failures** | perception/extractor.py (L64-71), dialogue/generator.py (L20-26) | No error recovery; user gets empty output with no indication of failure |
| 3 | **Empty Configuration Files** | config/emotion.yml, config/limits.yml, config/model.yml | Cannot adjust any system parameters without code changes |
| 4 | **Missing Return Statement** | core/engine.py (L101-105) | `update()` method returns `None` implicitly; unclear API contract |
| 5 | **Global State in Web Server** | emi_web/server.py (L16) | Race condition with concurrent requests; thread-unsafe snapshot storage |
| 6 | **Dead Code in Dialogue** | dialogue/__init__.py | Unused subprocess code duplicates functionality |

---

## 🟠 HIGH SEVERITY ISSUES (8)

| # | Issue | Location | Impact |
|---|-------|----------|--------|
| 7 | **Empty Core Modules** | core/constants.py, core/decay.py, core/gates.py | Missing constants, decay mechanics, and gate logic |
| 8 | **Unused Memory System** | memory/short_term.py, memory/long_term.py, memory/arbitrator.py | No persistent memory across sessions |
| 9 | **Incomplete Desktop UI** | emi_desktop/ui/widgets.py, emi_desktop/ui/theme.py | Limited customization; hardcoded styles |
| 10 | **Missing Response Validation** | emi_web/server.py (L35-40) | Server returns `None` values without checking |
| 11 | **Duplicate Code** | vavt_test/ | Old implementation creates maintenance burden; confuses developers |
| 12 | **Hardcoded Model Names** | app/main.py (L7), emi_web/server.py (L14), emi_desktop/adapter.py (L12) | Cannot switch models without editing code |
| 13 | **Hardcoded File Paths** | emi_desktop/ui/body_window.py (L21-26), emi_web/server.py (L12) | Breaks when running from different directories |
| 14 | **Commented-Out Duplicate Code** | app/runtime.py (L25) | Incomplete refactoring; code review confusion |

---

## 🟡 MEDIUM SEVERITY ISSUES (11)

| # | Issue | Location | Impact |
|---|-------|----------|--------|
| 15 | **No Input Validation** | perception/extractor.py (L45), dialogue/generator.py (L17), app/runtime.py (L35) | Crashes with empty strings, None, or malicious input |
| 16 | **Generic Exception Handling** | perception/extractor.py (L66) | Silently masks errors; impossible to debug |
| 17 | **Missing Subprocess Error Checks** | perception/extractor.py (L55), dialogue/generator.py (L20) | Non-zero return codes and stderr not checked |
| 18 | **Missing Type Hints** | Multiple files | Harder to maintain; IDE support reduced |
| 19 | **Unsafe String Encoding** | perception/extractor.py (L60), dialogue/generator.py (L25) | Silently drops Unicode characters |
| 20 | **JSON Parsing Fragile** | perception/extractor.py (L64-71) | Fails if LLM wraps JSON in markdown code blocks |
| 21 | **Missing Image Validation** | emi_desktop/ui/body_window.py (L60-65) | Shows blank avatar with no error if assets missing |
| 22 | **Null Pointer Risk** | emi_desktop/ui/body_window.py (L97-99) | `snapshot` could be `None` when polling emotion |
| 23 | **Race Condition in UI Polling** | emi_desktop/ui/body_window.py (L95) | Timer fires every 300ms but `process_input()` may take longer |
| 24 | **No Server Initialization Error Handling** | emi_web/server.py (L14) | Crashes on startup if Ollama not running |
| 25 | **Empty Sub-Module Requirements** | emi_web/requirements.txt, emi_desktop/requirements.txt | Cannot install dependencies for sub-modules |

---

## 🔵 LOW SEVERITY ISSUES (14)

| # | Issue | Location | Impact |
|---|-------|----------|--------|
| 26 | **Unbounded Memory Growth** | diagnostics/recorder.py (L8) | Long-running sessions consume all available memory |
| 27 | **Unused Imports** | dialogue/__init__.py | Code cleanup needed |
| 28 | **Incomplete Docstrings** | dialogue/output_filter.py (L7), emi_desktop/adapter.py (L10) | Maintenance difficulty |
| 29 | **Magic Numbers** | core/state.py (L22-50), core/engine.py (L5-6) | Hardcoded parameters unexplained |
| 30 | **Regex Bug in Output Filter** | dialogue/output_filter.py (L32-37) | `\?.*` regex removes everything after first `?`, causes data loss |
| 31 | **Inconsistent Null Safety** | emi_desktop/ui/emotion_map.py (L13-14) | Some checks missing in `get()` calls |
| 32 | **Prompt Injection Risk** | dialogue/generator.py (L18-19) | Unquoted `user_text` in prompt string |
| 33 | **No Web Security** | emi_web/server.py | Missing CORS, CSP headers, rate limiting |
| 34 | **No Logging Framework** | System-wide | Uses `print()` instead of proper logging |
| 35 | **Incomplete Visualization Code** | visualization/visualiser.py (L95-100) | Syntax error in text formatting |

---

## 🏗️ ARCHITECTURAL ISSUES (3)

| # | Issue | Impact |
|---|-------|--------|
| 36 | **Weak Separation of Concerns** | No dependency injection; hard to test components |
| 37 | **No Interface Definitions** | Easy to break contracts; no clear extension points |
| 38 | **Manual Model Setup Required** | Users must manually `ollama pull emi-llama` |

---

## 📊 TRIAGE SUMMARY

```
🔴 CRITICAL:  6 issues  → Fix immediately (blocking system operation)
🟠 HIGH:      8 issues  → Fix before release (major feature gaps)
🟡 MEDIUM:   11 issues  → Fix soon (correctness & stability)
🔵 LOW:      13 issues  → Fix for polish (refactoring & docs)
```

---

## ⚠️ TOP 5 MOST URGENT FIXES

1. **Add Ollama dependency handling** – System is non-functional without it
2. **Implement proper error logging** – Silent failures are undebuggable
3. **Fix global state in web server** – Thread safety issue
4. **Validate all user inputs** – Prevents crashes and security issues
5. **Populate configuration files** – System cannot currently be configured

---

## DETAILED ANALYSIS

### Critical Issue #1: Missing Ollama Dependency
**Problem:** The system depends on Ollama CLI being installed and in PATH, but it's not listed in requirements.txt
**Affected Code:**
- dialogue/generator.py: `subprocess.run(["ollama", "run", self.model]...)`
- perception/extractor.py: `subprocess.run(["ollama", "run", self.model]...)`
**Solution:** 
- Add dependency documentation
- Implement Python Ollama client wrapper
- Add startup check for Ollama availability

### Critical Issue #2: Silent LLM Failures
**Problem:** subprocess.run() can fail silently without proper error recovery
**Failure Modes:**
- Ollama service not running → empty stdout
- Model doesn't exist → error in stderr (not checked)
- Network issues → timeout (no timeout set)
- Encoding errors → corrupted output with errors="ignore"
**Solution:**
- Check result.returncode
- Log stderr output
- Implement timeout parameter
- Add proper exception handling

### Critical Issue #3: Empty Configuration Files
**Files:** config/emotion.yml, config/limits.yml, config/model.yml
**Problem:** System cannot be configured without editing Python code
**Impact:** All parameters are hardcoded defaults with no way to customize
**Solution:**
- Populate YAML files with all configurable parameters
- Implement config loader in core module
- Add environment variable overrides

### Critical Issue #4: Missing Return Statement
**Location:** core/engine.py, update() method
**Problem:** 
```python
def update(self, state, signals):
    # ... operations ...
    # No return statement!
```
**Impact:** Returns None implicitly; unclear if this is intentional
**Solution:** Explicitly return updated state or None with clear contract

### Critical Issue #5: Global State in Web Server
**Location:** emi_web/server.py
**Problem:**
```python
latest_snapshot = None  # Global state
@app.post("/chat")
def chat(payload: ChatIn):
    global latest_snapshot  # Race condition!
    latest_snapshot = result.get("snapshot")
```
**Impact:** Concurrent requests will overwrite each other's state
**Solution:** Use FastAPI Request context or database

### Critical Issue #6: Dead Code in Dialogue
**Location:** dialogue/__init__.py
**Problem:** Contains unused subprocess code duplicating generator.py
**Impact:** Confusing; suggests incomplete refactoring
**Solution:** Remove duplicate code

---

### High Issue #7: Empty Core Modules
**Files:**
- core/constants.py (Empty) - Should define emotion thresholds, modes, etc.
- core/decay.py (Empty) - Should implement emotional decay mechanics
- core/gates.py (Empty) - Should implement emotional gates/constraints

**Solution:** Implement these modules per architectural design

---

### High Issue #8: Unused Memory System
**Files:**
- memory/short_term.py
- memory/long_term.py
- memory/arbitrator.py
**Problem:** Memory system not integrated despite being core to architecture
**Solution:** Integrate memory system into runtime pipeline

---

### High Issue #12: Hardcoded Model Names
**Problem:** "emi-llama" hardcoded in multiple places
```python
# app/main.py
runtime = EmiRuntime(model_name="emi-llama")

# emi_web/server.py
emi = EmiRuntime(model_name="emi-llama")

# emi_desktop/adapter.py
self.model_name = model_name or "emi-llama"
```
**Solution:** Use environment variables or config
```python
import os
model_name = os.getenv("EMI_MODEL", "emi-llama")
```

---

### High Issue #13: Hardcoded File Paths
**Problem:** Relative paths break when running from different directories
```python
# emi_desktop/ui/body_window.py
pixmap = QPixmap("emi_desktop/assets/emi_idle.png")

# emi_web/server.py
app.mount("/static", StaticFiles(directory="emi_web/static"), name="static")
```
**Solution:** Use __file__ and pathlib
```python
from pathlib import Path
asset_dir = Path(__file__).parent.parent / "assets"
```

---

### Medium Issue #15: No Input Validation
**Problem:** Functions accept user input without validation
```python
def extract(self, text: str) -> dict:
    # No validation - could be None, empty, or malicious
    prompt = f"Analyze: {text}"
```
**Solution:** Add validation decorator or method
```python
def extract(self, text: str) -> dict:
    if not isinstance(text, str) or not text.strip():
        raise ValueError("text must be non-empty string")
```

---

### Medium Issue #16: Generic Exception Handling
**Problem:**
```python
try:
    return json.loads(result.stdout.strip())
except Exception:
    return FALLBACK_SIGNAL  # Silent failure!
```
**Solution:** Catch specific exceptions and log
```python
try:
    return json.loads(result.stdout.strip())
except json.JSONDecodeError as e:
    logger.error(f"Failed to parse LLM output: {e}")
    return FALLBACK_SIGNAL
except (UnicodeDecodeError, AttributeError) as e:
    logger.error(f"Unexpected error: {e}")
    raise
```

---

### Medium Issue #30: Regex Bug in Output Filter
**Problem:**
```python
if response_mode in ("SHORT", "COLD", "REFUSAL"):
    text = re.sub(r"\?.*", "", text)  # Removes everything after first ?!
```
**Example:** "What? Also consider this." → "What"
**Solution:** More specific regex
```python
text = re.sub(r"\?.*?(?:\s|\.|\?|!|$)", "", text)  # Only remove trailing question
```

---

## RECOMMENDED PRIORITY ORDER FOR FIXES

### Week 1 (Critical Path)
1. Fix Ollama dependency / error handling
2. Implement error logging
3. Fix web server global state
4. Add input validation

### Week 2 (Core Functionality)
5. Populate config files
6. Implement core/*.py modules
7. Fix missing return statements
8. Remove duplicate code

### Week 3 (Stability)
9. Fix hardcoded values (models, paths)
10. Implement type hints
11. Fix subprocess error checking
12. Add null safety checks

### Week 4 (Polish)
13. Fix regex and string handling issues
14. Add security headers
15. Implement logging framework
16. Complete documentation
