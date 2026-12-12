"""Tests for the memory engine.

These use small, made-up conversations on purpose: no names, values or turn
numbers from the starter data, so they also prove the logic is generic.
"""

from memory.engine import (
    BUDGET_TOKENS,
    Message,
    build_context,
    tokens,
)

SYS = "You are a test character. Stay in character."


def _filler(turn):
    """Repeated small-talk, so the engine can tell facts from filler."""
    return [
        Message(turn, "user", "How is the weather out there today?"),
        Message(turn, "character", "Grey as ever, friend."),
    ]


def _conversation(facts_by_turn, upto):
    """Build a conversation: filler on every turn, plus given fact lines."""
    msgs = []
    for t in range(1, upto + 1):
        if t in facts_by_turn:
            for role, text in facts_by_turn[t]:
                msgs.append(Message(t, role, text))
        msgs.extend(_filler(t))
    return msgs


def test_budget_is_never_exceeded():
    facts = {5: [("user", "By the way my name is Rao and I love mango juice.")]}
    for upto in (10, 40, 80):
        hist = _conversation(facts, upto)
        ctx = build_context(hist, SYS)
        assert tokens(ctx) <= BUDGET_TOKENS


def test_nothing_from_the_future_is_used():
    # A fact that only appears at turn 60 must not leak into a turn-40 context.
    future_marker = "SECRET_FUTURE_FACT my pet dragon is called Zog"
    facts = {60: [("user", future_marker)]}
    hist = _conversation(facts, upto=80)
    hist_upto_40 = [m for m in hist if m.turn <= 40]
    ctx = build_context(hist_upto_40, SYS)
    assert "Zog" not in ctx
    assert "SECRET_FUTURE_FACT" not in ctx


def test_update_is_kept_as_history():
    # "teacher at the school" -> later "driver now" (shares work + school).
    facts = {
        5: [("user", "These days I work as a teacher at the school downtown.")],
        40: [("user", "I quit the school. I work as a driver now instead.")],
    }
    hist = _conversation(facts, upto=60)
    ctx = build_context(hist, SYS)
    # newer value is current, shown above the history section
    assert "driver" in ctx
    assert "teacher" in ctx  # old value kept, not deleted
    cur_idx = ctx.index("What the user has told you")
    hist_idx = ctx.index("Earlier, since changed")
    assert ctx.index("driver") < hist_idx  # driver is in the current block
    assert ctx.index("teacher") > hist_idx  # teacher is in the history block


def test_negation_is_preserved_verbatim():
    line = "Please note I don't drink soda at all, it upsets my stomach."
    facts = {5: [("user", line)]}
    hist = _conversation(facts, upto=40)
    ctx = build_context(hist, SYS)
    assert line in ctx  # kept exactly, never rephrased into "drinks soda"
    assert "drinks soda" not in ctx


def test_addition_keeps_both_values():
    facts = {
        5: [("user", "I have a cat called Mittens, my little shadow.")],
        30: [("user", "We adopted a second cat too, a tabby called Pumpkin.")],
    }
    hist = _conversation(facts, upto=50)
    ctx = build_context(hist, SYS)
    # additive language -> both stay current, neither sent to history
    assert "Mittens" in ctx and "Pumpkin" in ctx
    assert "Earlier, since changed" not in ctx


def test_user_and_character_facts_are_separated():
    facts = {
        5: [("user", "My dog Rex follows me everywhere, I adore him.")],
        6: [("character", "My dog here is called Shadow, my loyal guard.")],
    }
    hist = _conversation(facts, upto=40)
    ctx = build_context(hist, SYS)
    user_hdr = ctx.index("What the user has told you")
    char_hdr = ctx.index("About you, the character")
    # Rex belongs to the user block, Shadow to the character block
    assert user_hdr < ctx.index("Rex") < char_hdr
    assert ctx.index("Shadow") > char_hdr


def test_most_recent_message_is_included():
    facts = {5: [("user", "My name is Lena and I grew up by the river.")]}
    hist = _conversation(facts, upto=40)
    last = hist[-1]
    ctx = build_context(hist, SYS)
    assert last.content in ctx
