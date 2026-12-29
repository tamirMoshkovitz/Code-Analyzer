from code_analyzer.syntax_tree_chunk_parser import SyntaxTreeChunkParser


def test_several_small_functions_produce_one_chunk():
    code = "int add(int a, int b) { return a + b; }\nint sub(int a, int b) { return a - b; }\n"
    parser = SyntaxTreeChunkParser("c", max_chars=8000)
    chunks = list(parser.parse_code_into_chunks(code))
    assert len(chunks) == 1
    assert "Line 1:" in chunks[0]


def test_oversized_function_still_yields_a_chunk():
    # A function whose source exceeds max_chars=50, so the parser must still emit it rather than drop it
    body = "\n".join(f"    // comment line {i}" for i in range(20))
    code = f"int big() {{\n{body}\n    return 0;\n}}\n"
    parser = SyntaxTreeChunkParser("c", max_chars=50)
    chunks = list(parser.parse_code_into_chunks(code))
    assert len(chunks) >= 1


def test_empty_file_yields_no_chunks():
    parser = SyntaxTreeChunkParser("c", max_chars=8000)
    chunks = list(parser.parse_code_into_chunks(""))
    assert len(chunks) == 0
