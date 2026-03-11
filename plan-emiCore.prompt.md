# Emi Core – Development Roadmap

Based on the project structure, here's a detailed **TODO list** organized by priority and development phase:

## Phase 1: Foundation & Core Engine (Priority: HIGH)
- [ ] **Emotional State System**
  - [ ] Implement 5D state vector (valence, arousal, tension, vulnerability, anger_level)
  - [ ] Define state decay/equilibrium mechanics
  - [ ] Create state serialization (save/load for persistence)
  - [ ] Write unit tests for state transitions

- [ ] **Signal Perception**
  - [ ] Build LLM signal extractor (polarity, intensity, relation detection)
  - [ ] Implement fallback signal classification (regex-based)
  - [ ] Test with diverse user inputs
  - [ ] Create signal validation layer

- [ ] **Emotional Engine**
  - [ ] Implement deterministic evolution rules
  - [ ] Define emotional thresholds (when arousal → COLD, etc.)
  - [ ] Create transition matrix (input signal → state deltas)
  - [ ] Add logging/visualization of state changes

## Phase 2: Response Control (Priority: HIGH)
- [ ] **Response Policy**
  - [ ] Define 5 response modes (NORMAL, SHORT, COLD, REFUSAL, SILENT)
  - [ ] Map emotional states → response modes
  - [ ] Implement state-based mode selection logic
  - [ ] Add mode override conditions

- [ ] **Prompt Engineering**
  - [ ] Build constraint-focused prompt builder
  - [ ] Define prohibition rules per mode
  - [ ] Create mode-specific token limits
  - [ ] Test prompt effectiveness with LLM

- [ ] **Output Filter**
  - [ ] Implement meta-language removal
  - [ ] Add emoji/formatting stripper
  - [ ] Create forbidden content blocklist
  - [ ] Enforce response length constraints
  - [ ] Write filter unit tests

## Phase 3: Integration & Runtime (Priority: MEDIUM)
- [ ] **Runtime Orchestration**
  - [ ] Wire perception → engine → policy → output pipeline
  - [ ] Implement session management
  - [ ] Add error handling & fallback responses
  - [ ] Create interaction logging system

- [ ] **State Persistence**
  - [ ] Implement JSON state serialization
  - [ ] Add file-based state storage
  - [ ] Create state migration tools
  - [ ] Add state reset/initialization

- [ ] **Diagnostics & Visualization**
  - [ ] Build state inspector (CLI output)
  - [ ] Create emotion trajectory graphs
  - [ ] Add interaction timeline viewer
  - [ ] Implement debug logging

## Phase 4: User Interfaces (Priority: MEDIUM)
- [ ] **CLI Interface** (`app/main.py`)
  - [ ] Build terminal UI with state visualization
  - [ ] Add command palette (reset, inspect, export)
  - [ ] Implement colorized emotional state display
  - [ ] Add interactive testing mode

- [ ] **Web Interface** (`emi_web/`)
  - [ ] Create FastAPI backend endpoints
  - [ ] Build responsive HTML chat UI
  - [ ] Implement WebSocket for real-time state updates
  - [ ] Add state inspector panel
  - [ ] Deploy locally & test

- [ ] **Desktop Interface** (`emi_desktop/`)
  - [ ] Build frameless avatar window
  - [ ] Implement chat callout bubble
  - [ ] Add emotional state visual indicators
  - [ ] Create system tray integration

## Phase 5: Testing & Validation (Priority: MEDIUM)
- [ ] **Unit Tests**
  - [ ] Test emotional state transitions (100+ scenarios)
  - [ ] Test signal extraction accuracy
  - [ ] Test output filter coverage
  - [ ] Test response policy decisions

- [ ] **Integration Tests**
  - [ ] Test full conversation flows
  - [ ] Validate state persistence across sessions
  - [ ] Test UI-backend communication

- [ ] **Edge Cases**
  - [ ] Extreme input sequences
  - [ ] Rapid state changes
  - [ ] Silent mode enforcement
  - [ ] Constraint violations

## Phase 6: LLM Integration (Priority: MEDIUM)
- [ ] **Model Configuration**
  - [ ] Set up Ollama local model support
  - [ ] Configure fallback API (OpenAI/Claude)
  - [ ] Implement model switching logic
  - [ ] Add token counting

- [ ] **Safety Constraints**
  - [ ] Test prompt injection resistance
  - [ ] Validate output filtering effectiveness
  - [ ] Implement jailbreak detection
  - [ ] Create emergency shutdown

## Phase 7: Documentation & Polish (Priority: LOW)
- [ ] **Code Documentation**
  - [ ] Add docstrings to all modules
  - [ ] Create architecture diagram
  - [ ] Write component interaction guide

- [ ] **User Documentation**
  - [ ] Create README with quick start
  - [ ] Write emotional state explanation
  - [ ] Add troubleshooting guide
  - [ ] Create demo video

- [ ] **Performance Optimization**
  - [ ] Profile CPU/memory usage
  - [ ] Optimize LLM latency
  - [ ] Cache signal patterns
  - [ ] Minimize UI lag

---

## Suggested Next Steps
1. **Start with Phase 1** – implement the core emotional state system first
2. **Test extensively** – each component should have unit tests before moving forward
3. **Use `.gitignore`** – ensure `ollama/` and `__pycache__/` stay ignored
4. **Iterate visually** – get the CLI interface working early for rapid feedback
