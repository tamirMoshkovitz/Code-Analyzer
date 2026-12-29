from unittest.mock import MagicMock, patch
from code_analyzer.hf_model_pipeline import HFModelPipeline
from code_analyzer.analyzer import PROMPT


def _make_pipeline(generator_mock=None, **kwargs):
    """Instantiate HFModelPipeline with all Hugging Face calls mocked out."""
    if generator_mock is None:
        generator_mock = MagicMock(return_value=[{"generated_text": "No vulnerabilities found."}])
    with patch("code_analyzer.hf_model_pipeline.AutoTokenizer"), \
         patch("code_analyzer.hf_model_pipeline.AutoModelForCausalLM"), \
         patch("code_analyzer.hf_model_pipeline.pipeline", return_value=generator_mock):
        instance = HFModelPipeline("fake/path", **kwargs)
    return instance, generator_mock


def test_pipeline_receives_chat_messages():
    instance, gen = _make_pipeline()
    instance.get_model_response("analyze this code")
    args, _ = gen.call_args
    assert isinstance(args[0], list), "generator must receive a list of message dicts, not a raw string"
    assert args[0][0] == {"role": "user", "content": "analyze this code"}


def test_sampling_is_off_by_default():
    instance, gen = _make_pipeline()
    instance.get_model_response("analyze this code")
    _, kwargs = gen.call_args
    assert kwargs["do_sample"] is False
    assert "temperature" not in kwargs
    assert "top_p" not in kwargs
    assert "top_k" not in kwargs


def test_get_model_response_returns_string_normal_mode():
    instance, gen = _make_pipeline()
    gen.return_value = [{"generated_text": "No vulnerabilities found."}]
    result = instance.get_model_response("analyze this code")
    assert isinstance(result, str)
    assert result == "No vulnerabilities found."


def test_get_model_response_returns_string_full_text_mode():
    instance, gen = _make_pipeline()
    gen.return_value = [{"generated_text": [
        {"role": "user", "content": "analyze this code"},
        {"role": "assistant", "content": "No vulnerabilities found."},
    ]}]
    result = instance.get_model_response("analyze this code", return_full_text=True)
    assert isinstance(result, str)
    assert "No vulnerabilities found." in result


def test_prompt_has_no_gemma_markers():
    assert "<start_of_turn>" not in PROMPT
    assert "<end_of_turn>" not in PROMPT
