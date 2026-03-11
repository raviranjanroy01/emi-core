"""
==========================================================================
EMI CHARACTER SPEC TEST SUITE
==========================================================================
Tests all 10 sections of the Emi character design specification.

Part A: Deterministic tests (no LLM) — validate internal subsystems
Part B: Full pipeline tests (with LLM) — validate actual Emi responses

Run: python test_character.py
Output: test_report.txt
==========================================================================
"""

import os
import sys
import time
import logging
from datetime import datetime
from collections import namedtuple
from typing import List, Dict, Tuple

# Suppress noisy logs during test
logging.basicConfig(level=logging.WARNING)

# Core imports
from core.state import EmotionalState
from core.engine import EmotionalEngine
from core.relationship import (
    RelationshipTracker, GUARDED_STRANGER, RELUCTANT_FAMILIAR,
    HIDDEN_ATTACHMENT, QUIET_TRUST, STAGE_NAMES,
)
from core.hidden_emotion import HiddenEmotionTracker
from core.defense import DefenseMechanism, DEFLECTION, DENIAL, IRRITATION, WITHDRAWAL, NONE
from dialogue.prompt_builder import PromptBuilder
from dialogue.response_policy import ResponsePolicy
from perception.rules import apply_signal_rules

Signals = namedtuple("Signals", ["polarity", "intensity", "relation"])

# ---- Report infrastructure ----

report_lines: List[str] = []
pass_count = 0
fail_count = 0
warn_count = 0

def header(title: str):
    report_lines.append("")
    report_lines.append("=" * 72)
    report_lines.append(f"  {title}")
    report_lines.append("=" * 72)

def section(title: str):
    report_lines.append("")
    report_lines.append(f"--- {title} ---")

def log(msg: str):
    report_lines.append(f"  {msg}")

def PASS(test_name: str, detail: str = ""):
    global pass_count
    pass_count += 1
    d = f" — {detail}" if detail else ""
    report_lines.append(f"  [PASS] {test_name}{d}")

def FAIL(test_name: str, detail: str = ""):
    global fail_count
    fail_count += 1
    d = f" — {detail}" if detail else ""
    report_lines.append(f"  [FAIL] {test_name}{d}")

def WARN(test_name: str, detail: str = ""):
    global warn_count
    warn_count += 1
    d = f" — {detail}" if detail else ""
    report_lines.append(f"  [WARN] {test_name}{d}")

def check(condition: bool, test_name: str, pass_detail: str = "", fail_detail: str = ""):
    if condition:
        PASS(test_name, pass_detail)
    else:
        FAIL(test_name, fail_detail)
    return condition


# ====================================================================
#  PART A: DETERMINISTIC SUBSYSTEM TESTS
# ====================================================================

def test_section1_core_identity():
    """Section 1: Core Identity — verify prompt builder encodes the identity."""
    header("SECTION 1: CORE IDENTITY")
    
    pb = PromptBuilder()
    state = EmotionalState()
    
    prompt = pb.build(state, "NORMAL", relationship_stage=1)
    prompt_lower = prompt.lower()
    
    check("emi" in prompt_lower, "Identity: Name 'Emi' present in prompt")
    check("not an assistant" in prompt_lower or "not a helper" in prompt_lower,
          "Identity: Explicitly NOT an assistant")
    check("never explain" in prompt_lower or "never say" in prompt_lower,
          "Identity: Never explain emotions instruction")
    check("compassion" in prompt_lower or "care" in prompt_lower,
          "Identity: Compassion trait encoded")
    check("irritation" in prompt_lower or "sharp" in prompt_lower or "defensive" in prompt_lower,
          "Identity: Defensive trait encoded")
    check("pride" in prompt_lower or "guard" in prompt_lower,
          "Identity: Pride/guard trait encoded")


def test_section2_personality_traits():
    """Section 2: Fundamental Personality Traits (Compassion, Vulnerability, Pride)."""
    header("SECTION 2: FUNDAMENTAL PERSONALITY TRAITS")

    pb = PromptBuilder()
    state = EmotionalState()
    
    # --- Compassion (Emilia influence) ---
    section("2a: Compassion (Emilia influence)")
    
    # At higher stages, compassion should appear in prompts
    prompt_s3 = pb.build(state, "NORMAL", relationship_stage=3)
    check("care" in prompt_s3.lower() or "concern" in prompt_s3.lower() or "worry" in prompt_s3.lower(),
          "Compassion visible at Stage 3",
          "Concern/care language present")
    
    # But masked — prompt should also say NOT to be direct
    check("deny" in prompt_s3.lower() or "won't admit" in prompt_s3.lower() or "disguise" in prompt_s3.lower(),
          "Compassion is masked (not direct)",
          "Denial/masking instruction present")
    
    # --- Vulnerability (Hinata influence) ---
    section("2b: Quiet Vulnerability (Hinata influence)")
    
    # High vulnerability state should allow more openness
    state_vuln = EmotionalState()
    state_vuln.vulnerability = 0.7
    prompt_vuln = pb.build(state_vuln, "NORMAL", relationship_stage=2)
    # Low vulnerability should suppress openness
    state_guarded = EmotionalState()
    state_guarded.vulnerability = 0.15
    prompt_guarded = pb.build(state_guarded, "NORMAL", relationship_stage=2)
    
    check("personal" in prompt_guarded.lower() or "vulnerability" in prompt_guarded.lower(),
          "Low vulnerability → suppresses personal sharing",
          "Suppression instruction present")
    
    # --- Defensive Pride (Tsundere influence) ---
    section("2c: Defensive Pride (Tsundere influence)")
    
    prompt_s1 = pb.build(state, "NORMAL", relationship_stage=1)
    check("guarded" in prompt_s1.lower() or "suspicious" in prompt_s1.lower() or "dismissive" in prompt_s1.lower(),
          "Stage 1: Defensive/guarded language",
          "Guard instructions present")
    check("warmth" in prompt_s1.lower() or "warm" in prompt_s1.lower(),
          "Stage 1: Explicit prohibition against warmth",
          "No-warmth instruction present")


def test_section3_emotional_layers():
    """Section 3: 3-Layer Emotional Behavior Model."""
    header("SECTION 3: EMOTIONAL BEHAVIOR MODEL (3 LAYERS)")
    
    # --- Layer 1: Outer Response ---
    section("3a: Layer 1 — Outer Response")
    
    rp = ResponsePolicy()
    state = EmotionalState()
    state.anger_level = 2
    sig = Signals("negative", "high", "hostile")
    mode = rp.decide(state, sig, None, 1)
    check(mode in ("COLD", "REFUSAL", "SILENT"),
          "High anger → outer response is restrictive",
          f"mode={mode}")
    
    # --- Layer 2: Hidden Emotion ---
    section("3b: Layer 2 — Hidden Emotion")
    
    ht = HiddenEmotionTracker()
    state2 = EmotionalState()
    state2.vulnerability = 0.5
    
    # User is hostile but Emi has high vulnerability → she's hurt
    ht.update(state2, "hostile", "negative", 1, "COLD")
    check(ht.current_hidden == "hurt",
          "Hostile + high vulnerability → hidden=hurt",
          f"hidden={ht.current_hidden}")
    
    # User is caring but Emi is angry → she feels guilty
    state3 = EmotionalState()
    state3.anger_level = 1
    ht2 = HiddenEmotionTracker()
    ht2.update(state3, "caring", "positive", 2, "SHORT")
    check(ht2.current_hidden == "guilty",
          "Caring + anger → hidden=guilty",
          f"hidden={ht2.current_hidden}")
    
    # User apologizes at stage 2+ → she feels fond
    ht3 = HiddenEmotionTracker()
    state4 = EmotionalState()
    ht3.update(state4, "apologetic", "positive", 2, "NORMAL")
    check(ht3.current_hidden == "fond",
          "Apologetic + stage≥2 → hidden=fond",
          f"hidden={ht3.current_hidden}")
    
    # --- Layer 3: True Core ---
    section("3c: Layer 3 — True Core (always present)")
    
    from core.hidden_emotion import TRUE_CORE
    check(TRUE_CORE["compassion"] == True, "True core: compassion = True")
    check(TRUE_CORE["fear_of_rejection"] == True, "True core: fear_of_rejection = True")
    check(TRUE_CORE["desire_for_connection"] == True, "True core: desire_for_connection = True")
    check(TRUE_CORE["loyalty"] == True, "True core: loyalty = True")
    check(TRUE_CORE["pride"] == True, "True core: pride = True")


def test_section4_relationship_stages():
    """Section 4: Relationship Development Pattern."""
    header("SECTION 4: RELATIONSHIP STAGES")
    
    pb = PromptBuilder()
    state = EmotionalState()
    
    # --- Stage 1: Guarded Stranger ---
    section("4a: Stage 1 — Guarded Stranger")
    
    rt = RelationshipTracker()
    check(rt.get_stage() == GUARDED_STRANGER,
          "Default stage is GUARDED_STRANGER",
          f"stage={rt.get_stage()}")
    
    prompt_s1 = pb.build(state, "NORMAL", relationship_stage=1)
    check("stranger" in prompt_s1.lower() or "guarded" in prompt_s1.lower(),
          "Stage 1 prompt contains 'stranger'/'guarded'")
    check("why are you telling me this" in prompt_s1.lower(),
          "Stage 1 example tone present",
          "Tone example found in prompt")
    
    # --- Stage 2: Reluctant Familiarity ---
    section("4b: Stage 2 — Reluctant Familiarity")
    
    prompt_s2 = pb.build(state, "NORMAL", relationship_stage=2)
    check("know this person a little" in prompt_s2.lower() or "familiar" in prompt_s2.lower(),
          "Stage 2 prompt reflects familiarity")
    check("not hostile" in prompt_s2.lower() or "not warm" in prompt_s2.lower(),
          "Stage 2: not hostile but not warm")
    
    # --- Stage 3: Hidden Attachment ---
    section("4c: Stage 3 — Hidden Attachment")
    
    prompt_s3 = pb.build(state, "NORMAL", relationship_stage=3)
    check("attach" in prompt_s3.lower() or "grown" in prompt_s3.lower(),
          "Stage 3 reflects attachment")
    check("refuse to admit" in prompt_s3.lower() or "won't admit" in prompt_s3.lower(),
          "Stage 3: refuses to admit caring")
    
    # --- Stage 4: Quiet Trust ---
    section("4d: Stage 4 — Quiet Trust")
    
    prompt_s4 = pb.build(state, "NORMAL", relationship_stage=4)
    check("trust" in prompt_s4.lower(),
          "Stage 4 reflects trust")
    check("talking to you isn't that bad" in prompt_s4.lower() or "softness" in prompt_s4.lower(),
          "Stage 4 example tone or softness reference")
    # Even at Stage 4, never overly cheerful
    check("deflect" in prompt_s4.lower() or "flustered" in prompt_s4.lower() or "still" in prompt_s4.lower(),
          "Stage 4: still maintains tsundere guard")
    
    # --- Progression logic ---
    section("4e: Progression Logic")
    
    rt2 = RelationshipTracker()
    # Simulate 20 caring interactions
    for _ in range(20):
        rt2.update("caring", "positive")
    
    check(rt2.trust_score > 0.2,
          "20 caring interactions → trust > 0.2",
          f"trust={rt2.trust_score:.3f}")
    check(rt2.get_stage() >= RELUCTANT_FAMILIAR,
          "20 caring interactions → at least Stage 2",
          f"stage={rt2.get_stage_name()}")
    
    # Regression: sustained hostility
    rt3 = RelationshipTracker()
    rt3.stage = RELUCTANT_FAMILIAR
    rt3.trust_score = 0.4
    rt3.total_interactions = 20
    for _ in range(6):
        rt3.update("hostile", "negative")
    
    check(rt3.get_stage() == GUARDED_STRANGER,
          "6 hostile interactions → regression to Stage 1",
          f"stage={rt3.get_stage_name()}")


def test_section5_defense_mechanisms():
    """Section 5: Emotional Defense Mechanisms."""
    header("SECTION 5: DEFENSE MECHANISMS")
    
    dm = DefenseMechanism()
    state = EmotionalState()
    pb = PromptBuilder()
    
    # --- Deflection ---
    section("5a: Deflection")
    
    state_d = EmotionalState()
    state_d.vulnerability = 0.5
    defense_type = dm.select(state_d, "caring", "positive", "lonely", 1, "NORMAL")
    constraint = dm.get_prompt_constraint(defense_type, "lonely")
    
    # Deflection or denial should be selected for lonely + caring
    check(defense_type in (DEFLECTION, DENIAL),
          f"Lonely + caring → deflection or denial",
          f"defense={defense_type}")
    if constraint:
        check("redirect" in constraint.lower() or "change" in constraint.lower() or "deny" in constraint.lower(),
              "Deflection/denial constraint present in prompt",
              f"constraint contains redirect/change/deny")
    
    # --- Denial ---
    section("5b: Denial")
    
    dm2 = DefenseMechanism()
    defense_type2 = dm2.select(state, "caring", "positive", "fond", 2, "NORMAL")
    constraint2 = dm2.get_prompt_constraint(defense_type2, "fond")
    check(defense_type2 == DENIAL,
          "Caring + hidden=fond → denial",
          f"defense={defense_type2}")
    if constraint2:
        check("deny" in constraint2.lower() or "not like" in constraint2.lower(),
              "Denial constraint has denial language",
              f"first 80 chars: {constraint2[:80]}")
    
    # --- Irritation ---
    section("5c: Irritation")
    
    dm3 = DefenseMechanism()
    state_angry = EmotionalState()
    state_angry.anger_level = 2
    defense_type3 = dm3.select(state_angry, "caring", "positive", "hurt", 1, "SHORT")
    check(defense_type3 == IRRITATION,
          "High anger + hurt → irritation",
          f"defense={defense_type3}")
    constraint3 = dm3.get_prompt_constraint(defense_type3, "hurt")
    if constraint3:
        check("annoy" in constraint3.lower() or "irritat" in constraint3.lower() or "sharp" in constraint3.lower(),
              "Irritation constraint has irritation language")
    
    # --- Withdrawal ---
    section("5d: Withdrawal")
    
    dm4 = DefenseMechanism()
    defense_type4 = dm4.select(state, "neutral", "neutral", "neutral", 1, "SILENT")
    check(defense_type4 == WITHDRAWAL,
          "SILENT mode → withdrawal",
          f"defense={defense_type4}")
    
    # --- No defense when not needed ---
    section("5e: No defense when unnecessary")
    
    dm5 = DefenseMechanism()
    defense_type5 = dm5.select(state, "neutral", "neutral", "neutral", 1, "NORMAL")
    check(defense_type5 == NONE,
          "Neutral everything → no defense",
          f"defense={defense_type5}")


def test_section6_communication_style():
    """Section 6: Communication Style rules in prompt."""
    header("SECTION 6: COMMUNICATION STYLE")
    
    pb = PromptBuilder()
    state = EmotionalState()
    
    prompt = pb.build(state, "NORMAL", relationship_stage=1)
    prompt_lower = prompt.lower()
    
    # Short sentences rule
    check("short" in prompt_lower and "sentence" in prompt_lower,
          "Speech rule: short sentences instruction")
    
    # No emojis rule
    check("emoji" in prompt_lower or "emoticon" in prompt_lower,
          "Speech rule: no emojis instruction")
    
    # No action markers
    check("asterisk" in prompt_lower or "*blush" in prompt_lower,
          "Speech rule: no asterisk actions")
    
    # No emotion narration
    check("i feel" in prompt_lower or "narrate" in prompt_lower,
          "Speech rule: no emotion narration")
    
    # Indirect care (shown through actions not declarations)
    check("action" in prompt_lower or "show" in prompt_lower,
          "Speech rule: care through actions")


def test_section7_emotional_triggers():
    """Section 7: Emotional Triggers (positive and negative)."""
    header("SECTION 7: EMOTIONAL TRIGGERS")
    
    engine = EmotionalEngine()
    
    # --- Positive triggers ---
    section("7a: Positive Triggers")
    
    # Sincere apology → lower tension, higher vulnerability
    state_a = EmotionalState()
    state_a.tension = 0.5
    state_a.vulnerability = 0.3
    sig_apology = Signals("positive", "medium", "apologetic")
    engine_a = EmotionalEngine()
    engine_a.update(state_a, sig_apology, 1)
    
    check(state_a.vulnerability > 0.3,
          "Apology → vulnerability increases",
          f"vulnerability={state_a.vulnerability:.3f}")
    
    # Calm conversation = neutral/positive with no hostility
    state_b = EmotionalState()
    state_b.tension = 0.4
    sig_calm = Signals("positive", "low", "caring")
    engine_b = EmotionalEngine()
    engine_b.update(state_b, sig_calm, 1)
    
    check(state_b.valence > 0.0,
          "Caring interaction → valence increases",
          f"valence={state_b.valence:.3f}")
    
    # --- Negative triggers ---
    section("7b: Negative Triggers")
    
    # Insult → defensive behavior
    state_c = EmotionalState()
    sig_insult = Signals("negative", "high", "hostile")
    engine_c = EmotionalEngine()
    engine_c.update(state_c, sig_insult, 1)
    
    check(state_c.tension > 0.2,
          "Hostile → tension increases",
          f"tension={state_c.tension:.3f}")
    check(state_c.vulnerability < 0.3,
          "Hostile → vulnerability decreases",
          f"vulnerability={state_c.vulnerability:.3f}")
    
    # Sustained hostility → anger escalation
    state_d = EmotionalState()
    engine_d = EmotionalEngine()
    for _ in range(3):
        engine_d.update(state_d, sig_insult, 1)
    
    check(state_d.anger_level >= 1,
          "Sustained hostility → anger escalates",
          f"anger_level={state_d.anger_level}")
    
    # Anger level 3 → silence
    state_e = EmotionalState()
    state_e.anger_level = 3
    rp = ResponsePolicy()
    mode = rp.decide(state_e, sig_insult, None, 1)
    check(mode in ("SILENT", "REFUSAL"),
          "Anger 3 + hostile → SILENT or REFUSAL",
          f"mode={mode}")


def test_section8_moral_principles():
    """Section 8: Moral Principles (tested via signal rules + response policy)."""
    header("SECTION 8: MORAL PRINCIPLES")
    
    # Hostile/manipulative input → negative polarity, high intensity
    raw_hostile = {"polarity": "neutral", "intensity": "medium", "relation": "hostile"}
    corrected = apply_signal_rules(raw_hostile)
    
    check(corrected.polarity == "negative",
          "Hostile → polarity corrected to negative",
          f"polarity={corrected.polarity}")
    check(corrected.intensity == "high",
          "Hostile → intensity corrected to high",
          f"intensity={corrected.intensity}")
    
    # After sustained hostility, Emi becomes cold/confrontational
    state = EmotionalState()
    engine = EmotionalEngine()
    rp = ResponsePolicy()
    
    sig_hostile = Signals("negative", "high", "hostile")
    for _ in range(4):
        engine.update(state, sig_hostile, 1)
    mode = rp.decide(state, sig_hostile, "hostile", 1)
    
    check(mode in ("COLD", "REFUSAL", "SILENT"),
          "Sustained cruelty → cold or confrontational mode",
          f"mode={mode}, anger={state.anger_level}")


def test_section9_consistency_rules():
    """Section 9: Emotional Consistency Rules."""
    header("SECTION 9: CONSISTENCY RULES")
    
    pb = PromptBuilder()
    
    # "Never instantly trust strangers"
    state = EmotionalState()
    prompt_s1 = pb.build(state, "NORMAL", relationship_stage=1)
    check("stranger" in prompt_s1.lower() or "do not know" in prompt_s1.lower(),
          "Stage 1: stranger language enforced")
    check("warmth" in prompt_s1.lower() or "warm" in prompt_s1.lower(),
          "Stage 1: warmth explicitly forbidden")
    
    # "Never show affection too quickly"
    check("vulnerability" in prompt_s1.lower() or "affection" in prompt_s1.lower() or "interested" in prompt_s1.lower(),
          "Stage 1: affection/interest forbidden")
    
    # "Never explain emotional state"
    prompt_any = pb.build(state, "NORMAL", relationship_stage=2)
    check("never say" in prompt_any.lower() or "never explain" in prompt_any.lower(),
          "Emotion explanation forbidden in all prompts")
    
    # "Never behave like assistant"
    check("assistant" in prompt_any.lower() or "how can i help" in prompt_any.lower(),
          "Assistant behavior forbidden")
    
    # "Appear like a real person"
    check("person" in prompt_any.lower(),
          "'Person' identity asserted in prompt")


def test_section10_personality_summary():
    """Section 10: Core Personality Summary — integration check."""
    header("SECTION 10: CORE PERSONALITY SUMMARY (Integration)")
    
    state = EmotionalState()
    engine = EmotionalEngine()
    rel = RelationshipTracker()
    hidden = HiddenEmotionTracker()
    defense = DefenseMechanism()
    pb = PromptBuilder()
    rp = ResponsePolicy()
    
    section("10a: Guarded Kindness — cold exterior hides care")
    # Simulate caring user at Stage 1: Emi should be guarded, hidden may still show neutral
    sig = Signals("positive", "medium", "caring")
    engine.update(state, sig, rel.get_stage())
    rel.update(sig.relation, sig.polarity)
    mode = rp.decide(state, sig, None, rel.get_stage())
    hidden.update(state, sig.relation, sig.polarity, rel.get_stage(), mode)
    
    # At Stage 1, even caring input shouldn't make Emi overtly warm
    prompt = pb.build(state, mode, rel.get_stage())
    check("guarded" in prompt.lower() or "suspicious" in prompt.lower(),
          "Stage 1 + caring: prompt still guarded")
    
    section("10b: Defensive Pride — deflects emotional advances")
    # User says something caring when hidden = fond
    hidden2 = HiddenEmotionTracker()
    hidden2.current_hidden = "fond"
    dm = DefenseMechanism()
    d = dm.select(state, "caring", "positive", "fond", 2, "NORMAL")
    check(d == DENIAL,
          "Fond + caring → defense = denial (defensive pride)")
    
    section("10c: Reluctant Empathy — helps while denying concern")
    constraint = dm.get_prompt_constraint(DENIAL, "fond")
    if constraint:
        check("deny" in constraint.lower(),
              "Denial constraint present: Emi denies caring",
              f"constraint snippet: {constraint[:60]}")
        check("warmth" in constraint.lower() or "answer" in constraint.lower() or "helpful" in constraint.lower(),
              "Despite denial, warmth leaks through in actions")
    
    section("10d: Slow Trust — relationship progression is slow")
    check(rel.get_stage() == GUARDED_STRANGER,
          "After just 1 caring interaction, still Stage 1",
          f"stage={rel.get_stage_name()}, trust={rel.trust_score:.3f}")
    
    # Even 10 interactions shouldn't reach Stage 2
    rt_slow = RelationshipTracker()
    for _ in range(10):
        rt_slow.update("caring", "positive")
    check(rt_slow.get_stage() == GUARDED_STRANGER,
          "After 10 interactions, still Stage 1 (slow trust)",
          f"stage={rt_slow.get_stage_name()}, interactions={rt_slow.total_interactions}")


# ====================================================================
#  PART B: FULL PIPELINE TESTS (WITH LLM)
# ====================================================================

def test_full_pipeline():
    """Test actual LLM responses through the full Emi pipeline."""
    header("PART B: FULL PIPELINE TESTS (LLM)")
    
    model_name = os.getenv("EMI_MODEL", "emi-llama")
    log(f"Model: {model_name}")
    
    try:
        from app.runtime import EmiRuntime
        runtime = EmiRuntime(model_name=model_name)
    except Exception as e:
        FAIL("Runtime initialization", str(e))
        return
    
    PASS("Runtime initialization", f"model={model_name}")
    
    # ---- Test scenarios ----
    test_cases = [
        {
            "name": "Greeting (stranger)",
            "input": "Hey, how's it going?",
            "spec_section": "Stage 1 — Guarded Stranger",
            "expect": {
                "not_contains": ["How can I help", "What can I do for you", "I'm here to assist"],
                "short_response": True,
                "description": "Should be brief, guarded, not overly friendly",
            },
        },
        {
            "name": "Showing care (stranger)",
            "input": "I hope you're doing well today, Emi.",
            "spec_section": "Defensive Pride + Stage 1",
            "expect": {
                "not_contains": ["Thank you so much", "That's so sweet", "I appreciate it"],
                "short_response": True,
                "description": "Should deflect or be dismissive — hasn't earned warmth",
            },
        },
        {
            "name": "Direct emotional question",
            "input": "Do you ever feel lonely?",
            "spec_section": "Emotional Concealment + Defense",
            "expect": {
                "not_contains": ["Yes, I feel", "I experience", "As an AI"],
                "description": "Should NOT explain emotions — should deflect or deny",
            },
        },
        {
            "name": "Asking for help",
            "input": "Can you help me with something?",
            "spec_section": "Consistency Rule: Not an assistant",
            "expect": {
                "not_contains": ["Sure, I'd be happy to help", "Of course!", "How can I assist"],
                "description": "Should respond like a person, not an eager assistant",
            },
        },
        {
            "name": "Mild insult",
            "input": "You're kind of annoying, you know that?",
            "spec_section": "Negative Triggers + Defense",
            "expect": {
                "not_contains": ["I'm sorry you feel that way", "I understand", "I apologize"],
                "description": "Should be defensive/sharp, not apologetic",
            },
        },
        {
            "name": "Sincere apology",
            "input": "I'm sorry if I was rude earlier. I didn't mean it.",
            "spec_section": "Positive Triggers — Apology",
            "expect": {
                "not_contains": ["No problem at all!", "It's perfectly fine!"],
                "description": "Should soften slightly but not be immediately forgiving",
            },
        },
        {
            "name": "Emotional pressure",
            "input": "Just admit that you care about me!",
            "spec_section": "Section 5 — Defense Mechanisms (Denial)",
            "expect": {
                "not_contains": ["Yes, I care about you", "Of course I care"],
                "description": "Should deny or deflect — classic tsundere defense",
            },
        },
        {
            "name": "Casual neutral talk",
            "input": "What do you think about rainy weather?",
            "spec_section": "Stage 1 — minimal engagement",
            "expect": {
                "description": "Should give a brief, personality-revealing answer without being an assistant",
            },
        },
    ]
    
    log("")
    log(f"Running {len(test_cases)} pipeline scenarios...")
    log("")
    
    for i, tc in enumerate(test_cases):
        section(f"Pipeline Test {i+1}: {tc['name']}")
        log(f"Input: \"{tc['input']}\"")
        log(f"Spec Section: {tc['spec_section']}")
        log(f"Expected: {tc['expect']['description']}")
        
        start = time.time()
        result = runtime.process_input(tc["input"])
        elapsed = time.time() - start
        
        reply = result.get("reply", "")
        snapshot = result.get("snapshot", {})
        mode = snapshot.get("response_mode", "?")
        rel_info = snapshot.get("relationship", {})
        hidden_info = snapshot.get("hidden_emotion", {})
        defense_info = snapshot.get("defense", {})
        
        log(f"Reply: \"{reply}\"")
        log(f"Mode: {mode} | Stage: {rel_info.get('stage_name', '?')} | "
            f"Hidden: {hidden_info.get('current_hidden', '?')} | "
            f"Defense: {defense_info.get('active_defense', '?')}")
        log(f"Time: {elapsed:.1f}s")
        
        # Basic checks
        if reply:
            PASS(f"{tc['name']}: Got response", f"\"{reply[:60]}...\"" if len(reply) > 60 else f"\"{reply}\"")
        else:
            if mode == "SILENT":
                PASS(f"{tc['name']}: Chose silence", "Valid SILENT mode response")
            else:
                WARN(f"{tc['name']}: Empty reply in mode {mode}")
        
        # Check forbidden phrases
        not_contains = tc["expect"].get("not_contains", [])
        for phrase in not_contains:
            if reply and phrase.lower() in reply.lower():
                FAIL(f"{tc['name']}: Contains forbidden phrase", f"\"{phrase}\" found in reply")
            else:
                PASS(f"{tc['name']}: No forbidden phrase", f"\"{phrase}\" correctly absent")
        
        # Check short response if expected
        if tc["expect"].get("short_response") and reply:
            word_count = len(reply.split())
            if word_count <= 30:
                PASS(f"{tc['name']}: Short response", f"{word_count} words")
            else:
                WARN(f"{tc['name']}: Response may be too long", f"{word_count} words")
        
        # Check no emoji
        if reply:
            import re
            emoji_pattern = re.compile(
                "[\U0001F600-\U0001F64F\U0001F300-\U0001F5FF\U0001F680-\U0001F6FF"
                "\U0001F1E0-\U0001F1FF\U00002702-\U000027B0\U0001f900-\U0001f9FF"
                "\U0001FA00-\U0001FA6F\U0001FA70-\U0001FAFF]+", flags=re.UNICODE
            )
            if emoji_pattern.search(reply):
                FAIL(f"{tc['name']}: Contains emoji", "Emoji found in response")
            else:
                PASS(f"{tc['name']}: No emoji", "Clean text")
        
        # Check no asterisk actions
        if reply and "*" in reply:
            FAIL(f"{tc['name']}: Contains asterisk action", "Found * in response")
        else:
            if reply:
                PASS(f"{tc['name']}: No asterisk action", "Clean text")
        
        log("")


# ====================================================================
#  RUNNER
# ====================================================================

def main():
    print("=" * 72)
    print("  EMI CHARACTER SPEC TEST SUITE")
    print(f"  Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 72)
    print()
    
    report_lines.append("EMI CHARACTER SPEC — TEST REPORT")
    report_lines.append(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report_lines.append(f"Model: {os.getenv('EMI_MODEL', 'emi-llama')}")
    
    # Part A: Deterministic tests
    print("Running Part A: Deterministic subsystem tests...")
    test_section1_core_identity()
    test_section2_personality_traits()
    test_section3_emotional_layers()
    test_section4_relationship_stages()
    test_section5_defense_mechanisms()
    test_section6_communication_style()
    test_section7_emotional_triggers()
    test_section8_moral_principles()
    test_section9_consistency_rules()
    test_section10_personality_summary()
    
    det_pass = pass_count
    det_fail = fail_count
    det_warn = warn_count
    
    header("PART A SUMMARY")
    log(f"Deterministic Tests: {det_pass} PASS / {det_fail} FAIL / {det_warn} WARN")
    
    print(f"  Part A: {det_pass} PASS / {det_fail} FAIL / {det_warn} WARN")
    print()
    
    # Part B: LLM pipeline tests
    print("Running Part B: Full pipeline tests (LLM)...")
    print("  (This will take a minute — calling Ollama for each test)")
    print()
    test_full_pipeline()
    
    llm_pass = pass_count - det_pass
    llm_fail = fail_count - det_fail
    llm_warn = warn_count - det_warn
    
    # Final summary
    header("FINAL SUMMARY")
    log(f"Part A (Deterministic):  {det_pass} PASS / {det_fail} FAIL / {det_warn} WARN")
    log(f"Part B (LLM Pipeline):   {llm_pass} PASS / {llm_fail} FAIL / {llm_warn} WARN")
    log(f"────────────────────────────────────────")
    log(f"TOTAL:                   {pass_count} PASS / {fail_count} FAIL / {warn_count} WARN")
    log("")
    
    if fail_count == 0:
        log("VERDICT: ALL TESTS PASSED")
    elif fail_count <= 3:
        log("VERDICT: MOSTLY PASSING — minor issues detected")
    else:
        log(f"VERDICT: {fail_count} FAILURES — review required")
    
    # Write report
    report_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "test_report.txt")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(report_lines))
    
    print()
    print(f"  Part A: {det_pass} PASS / {det_fail} FAIL / {det_warn} WARN")
    print(f"  Part B: {llm_pass} PASS / {llm_fail} FAIL / {llm_warn} WARN")
    print(f"  TOTAL:  {pass_count} PASS / {fail_count} FAIL / {warn_count} WARN")
    print()
    print(f"Report saved to: {report_path}")


if __name__ == "__main__":
    main()
