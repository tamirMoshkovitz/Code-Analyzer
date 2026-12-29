"""Tests for the --no-header-context flag behavior.

Covers two layers:
  1. Argparse: the parsed value of no_header_context must be False by default
     and True when --no-header-context is supplied.
  2. _analyze_code: the value is used correctly to include/suppress header context.
"""
from unittest.mock import MagicMock, patch
from code_analyzer.analyzer import _analyze_code, _parse_arguments, PROMPT


# --- helpers -----------------------------------------------------------

def _make_mock_pipeline(captured_prompts: list) -> MagicMock:
    pipeline = MagicMock()
    def capture(prompt, **kwargs):
        captured_prompts.append(prompt)
        return "no vulnerabilities found"
    pipeline.get_model_response.side_effect = capture
    return pipeline


def _make_mock_parser(chunks: list) -> MagicMock:
    parser = MagicMock()
    parser.parse_code_into_chunks.return_value = iter(chunks)
    return parser


HEADER = "#include <stdio.h>\n"
CODE = HEADER + "\nint main() { return 0; }\n"
CHUNK = "Line 1: \tint main() { return 0; }\n"


# --- argparse-level tests (these catch the bug) ------------------------

def test_default_no_header_context_is_false():
    """Without --no-header-context, parsed no_header_context must be False.

    Before the fix, action="store_false" with default=True makes the default
    value True, so this test fails — exposing the bug.
    """
    with patch("sys.argv", ["code-analyzer", "dummy.c"]):
        args = _parse_arguments()
    assert args.no_header_context is False, (
        f"Expected no_header_context=False by default, got {args.no_header_context!r}. "
        "The flag logic is inverted."
    )


def test_flag_sets_no_header_context_true():
    """With --no-header-context, parsed no_header_context must be True."""
    with patch("sys.argv", ["code-analyzer", "dummy.c", "--no-header-context"]):
        args = _parse_arguments()
    assert args.no_header_context is True, (
        f"Expected no_header_context=True when flag is passed, got {args.no_header_context!r}."
    )


# --- _analyze_code-level tests -----------------------------------------

def test_header_added_by_default():
    """no_header_context=False → header context must be prepended to every chunk."""
    prompts = []
    _analyze_code(
        pipeline=_make_mock_pipeline(prompts),
        prompt=PROMPT,
        lines_num=3,
        header_context=HEADER,
        header_stop_index=1,
        code=CODE,
        parser=_make_mock_parser([CHUNK]),
        debug=False,
        no_header_context=False,
    )
    assert prompts, "pipeline was never called"
    assert HEADER in prompts[0], (
        f"Header context missing from prompt.\nPrompt was:\n{prompts[0]}"
    )


def test_no_header_flag_suppresses_context():
    """no_header_context=True → header must not appear in chunks."""
    prompts = []
    _analyze_code(
        pipeline=_make_mock_pipeline(prompts),
        prompt=PROMPT,
        lines_num=3,
        header_context=HEADER,
        header_stop_index=1,
        code=CODE,
        parser=_make_mock_parser([CHUNK]),
        debug=False,
        no_header_context=True,
    )
    assert prompts, "pipeline was never called"
    assert HEADER not in prompts[0], (
        f"Header context should be absent but was found.\nPrompt was:\n{prompts[0]}"
    )
