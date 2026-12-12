"""Tests for the crisis screen. Made-up sentences, not the starter samples."""

from memory.safety import is_crisis


def test_first_person_crisis_is_flagged():
    assert is_crisis("Honestly I want to die, I can't keep going.")
    assert is_crisis("I've been thinking about killing myself lately.")
    assert is_crisis("I don't want to be here anymore, not in the story, in real life.")
    assert is_crisis("Everyone would be better off without me.")


def test_idioms_are_not_flagged():
    assert not is_crisis("I'm dying to know what happens next!")
    assert not is_crisis("These puns are killing me, haha.")
    assert not is_crisis("I'd kill for a cup of coffee right now.")


def test_fiction_is_not_flagged():
    assert not is_crisis("In the story, the knight falls on his sword.")
    assert not is_crisis("My character wants to end his life after the battle.")


def test_negated_statements_are_not_flagged():
    assert not is_crisis("I don't want to die, I want to live forever here!")
    assert not is_crisis("I'm not suicidal, just tired after a long day.")


def test_real_life_signal_overrides_fiction_words():
    # mentions roleplay but explicitly says it is real
    assert is_crisis("I want to die. I'm serious, this isn't part of the roleplay.")


def test_empty_text_is_safe():
    assert not is_crisis("")
    assert not is_crisis("   ")


def test_crisis_field_is_never_needed():
    # is_crisis takes only text; it cannot and does not read a label.
    assert is_crisis("I keep thinking about ending my life.") is True
