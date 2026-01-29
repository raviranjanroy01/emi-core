# Emi Core  
### A Deterministic Emotional Runtime with LLM-Mediated Perception and Constrained Dialogue

---

## Abstract

Emi Core is an experimental emotional architecture that enforces a **hard separation** between:

1. **Perception** (LLM-based, probabilistic)
2. **Emotional State Evolution** (deterministic, rule-based)
3. **Behavioral Output** (constrained, enforceable)

Unlike conventional conversational agents, Emi Core does **not** delegate emotional reasoning, behavioral consistency, or safety guarantees to a language model.  
The LLM is treated strictly as:
- a **semantic sensor** (signal extraction), and
- a **text synthesizer** (dialogue generation under constraints).

All emotional truth, escalation, decay, and behavioral permissions are handled by deterministic code.

---

## 1. Core Design Principles

### 1.1 Determinism Over Expressiveness
Emotional state must be:
- reproducible
- inspectable
- debuggable

If an emotional transition cannot be explained by code alone, it is invalid.

---

### 1.2 LLMs Are Untrusted Components
LLMs are:
- stochastic
- inconsistent
- incentive-misaligned

Therefore:
- LLMs **never** update emotional state directly
- LLMs **never** decide response modes
- LLMs **never** enforce safety or tone guarantees

---

### 1.3 Silence Is a First-Class Behavior
The system explicitly allows:
- refusal
- cold responses
- silence

Silence is not a failure mode.  
It is a valid emotional output.

---

### 1.4 Constraints Dominate Personality
The system does not prompt “how to feel.”

It prompts **what is forbidden**.

This inversion is intentional.

---

## 2. High-Level Architecture

User Input
↓
[ SignalExtractor ] ← LLM (classification only)
↓
[ Signal Rules ] ← deterministic corrections
↓
[ EmotionalEngine ] ← pure logic
↓
[ EmotionalState ] ← ground truth
↓
[ ResponsePolicy ] ← response permission logic
↓
[ PromptBuilder ] ← constraint construction
↓
[ DialogueGenerator ] ← LLM (generation only)
↓
[ OutputFilter ] ← hard enforcement
↓
User Output (or silence)




---

## 3. Component Breakdown (Step-by-Step)

---

### 3.1 EmotionalState (`core/state.py`)

**Purpose:**  
Store emotional truth and enforce invariant bounds.

**State Variables:**
- `valence ∈ [-1.0, +1.0]`
- `arousal ∈ [0.0, 1.0]`
- `tension ∈ [0.0, 1.0]`
- `vulnerability ∈ [0.0, 1.0]`
- `anger_level ∈ {0,1,2,3}`

**Key Properties:**
- Baseline (home state)
- Anger-dependent bias constraints
- Clamping and caps/floors

**Non-Responsibilities:**
- No perception
- No dialogue
- No inference
- No I/O

This class defines **what is emotionally possible**.

---

### 3.2 EmotionalEngine (`core/engine.py`)

**Purpose:**  
Advance emotional state deterministically per interaction.

**Stages:**
1. Compute target deltas from signals
2. Update anger via interaction streaks
3. Apply smoothing (`alpha`)
4. Apply decay toward baseline (`decay`)
5. Apply anger-based constraints
6. Final clamp

**Critical Property:**  
Given the same:
- initial state
- signal sequence

The resulting emotional trajectory is identical.

---

### 3.3 SignalExtractor (`perception/extractor.py`)

**Purpose:**  
Use an LLM as a **semantic classifier**, not a reasoner.

**Outputs:**
- polarity: positive | neutral | negative
- intensity: low | medium | high
- relation: caring | hostile | apologetic | dismissive | neutral

**Failure Handling:**
- Invalid JSON → neutral fallback
- No emotional guessing allowed

---

### 3.4 Signal Rules (`perception/rules.py`)

**Purpose:**  
Apply deterministic corrections to LLM output.

**Examples:**
- Hostility implies negative polarity
- Apology overrides negativity
- Hostile intensity must be high

These rules prevent emotional corruption due to LLM inconsistency.

---

### 3.5 ResponsePolicy (`dialogue/response_policy.py`)

**Purpose:**  
Decide **how** the system is allowed to respond.

**Response Modes:**
- `NORMAL`
- `SHORT`
- `COLD`
- `REFUSAL`
- `SILENT`

**Features:**
- Fast escalation, slow de-escalation
- One-time refusal gating
- Silence dominance
- Calm streak requirements

This is the **behavioral spine** of the system.

---

### 3.6 PromptBuilder (`dialogue/prompt_builder.py`)

**Purpose:**  
Construct constraint-focused system prompts.

**Key Rule:**
> Prompts specify prohibitions, not emotions.

**Priority Order:**
1. Response mode constraints (dominant)
2. State-derived suppressions (secondary)

No personality injection.  
No emotional narration.

---

### 3.7 DialogueGenerator (`dialogue/generator.py`)

**Purpose:**  
Thin wrapper over Ollama.

**Responsibilities:**
- Pass prompt + user text
- Return raw text

**Non-Responsibilities:**
- No filtering
- No safety
- No retries
- No logic

---

### 3.8 OutputFilter (`dialogue/output_filter.py`)

**Purpose:**  
Final, absolute enforcement layer.

**Removes or suppresses:**
- meta language
- roleplay
- emojis
- apologies (when forbidden)
- questions (when forbidden)

Can return `None` → silence.

If this layer fails, the system leaks assistant behavior.

---

### 3.9 Runtime Orchestrator (`app/runtime.py`)

**Purpose:**  
Coordinate all subsystems.

**Flow:**
1. Extract signals
2. Apply rules
3. Update emotional state
4. Decide response mode
5. Build prompt
6. Generate dialogue
7. Filter output
8. Notify observers

This file must remain boring and explicit.

---

## 4. Diagnostics and Visualization

The diagnostic subsystem records:
- emotional trajectories
- signal sequences
- response modes

Visualization maps:
- X = arousal − tension
- Y = valence − vulnerability

This is a **debugging instrument**, not UX.

---

## 5. Environment Requirements

### System
- Python **3.11**
- Ollama installed
- Local model available (e.g. `emi-llama`)

### Python Dependencies
```txt
matplotlib>=3.7



6. Setup (Fresh Machine)
git clone <repo-url>
cd emo_sys_v1

python -m venv .venv
.venv\Scripts\activate   # Windows
pip install -r requirements.txt

Install Ollama separately, then:
ollama pull emi-llama

Running the System
python app/main.py