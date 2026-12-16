import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))
import director  # noqa: E402


def test_extract_json_plain():
    assert director._extract_json('{"a": 1}') == {"a": 1}


def test_extract_json_strips_code_fence_and_prose():
    text = 'Here you go:\n```json\n{"scenes": [{"id": 1}]}\n```\nEnjoy.'
    assert director._extract_json(text) == {"scenes": [{"id": 1}]}


def test_extract_json_tolerates_trailing_commas():
    assert director._extract_json('{"a": [1, 2,], "b": 3,}') == {"a": [1, 2], "b": 3}


def test_extract_json_without_object_raises_director_error():
    with pytest.raises(director.DirectorError):
        director._extract_json("Sorry, I can't help with that.")


def test_number_code_pads_line_numbers():
    numbered = director._number_code("a = 1\nb = 2\n").split("\n")
    assert numbered == ["  1 | a = 1", "  2 | b = 2"]


def test_estimate_ms_counts_at_least_one_word_for_empty_text():
    assert director._estimate_ms("") == director._estimate_ms(None) == 963


def test_estimate_ms_grows_with_word_count():
    assert director._estimate_ms("word " * 165) == 60_600


def test_fit_stretches_scenes_to_target_and_keeps_minimum():
    scenes = [{"narration": "short"}, {"narration": "also short"}]
    director._fit(scenes, target_sec=60)
    assert sum(s["durationMs"] for s in scenes) == pytest.approx(60_000, abs=2)
    assert all(s["durationMs"] >= 1500 for s in scenes)


def test_fit_never_compresses_below_85_percent_of_natural_length():
    narration = "word " * 165  # ~60.6 s of speech per scene
    scenes = [{"narration": narration}, {"narration": narration}]
    director._fit(scenes, target_sec=10)
    natural = director._estimate_ms(narration)
    assert all(s["durationMs"] == int(natural * 0.85) for s in scenes)
