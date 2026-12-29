from code_analyzer.syntax_tree_chunk_parser import SyntaxTreeChunkParser


def test_several_small_functions_produce_one_chunk():
    code = "int add(int a, int b) { return a + b; }\nint sub(int a, int b) { return a - b; }\n"
    parser = SyntaxTreeChunkParser("c", max_chars=8000)
    chunks = list(parser.parse_code_into_chunks(code))
    assert len(chunks) == 1
    assert "Line 1:" in chunks[0]


def test_functions_over_limit_are_split_between_functions():
    functions = [f"int f{i}(int a) {{\n    return a + {i};\n}}\n" for i in range(3)]
    parser = SyntaxTreeChunkParser("c", max_chars=60)
    chunks = list(parser.parse_code_into_chunks("".join(functions)))
    assert len(chunks) == 3
    for i, chunk in enumerate(chunks):
        assert f"int f{i}(" in chunk
        assert f"return a + {i};" in chunk


def test_oversized_function_is_kept_whole():
    body = "".join(f"    int x{i} = {i};\n" for i in range(20))
    parser = SyntaxTreeChunkParser("c", max_chars=50)
    chunks = list(parser.parse_code_into_chunks(f"int big() {{\n{body}}}\n"))
    assert len(chunks) == 1
    assert all(f"int x{i} = {i};" in chunks[0] for i in range(20))


def test_empty_file_yields_no_chunks():
    parser = SyntaxTreeChunkParser("c", max_chars=8000)
    chunks = list(parser.parse_code_into_chunks(""))
    assert len(chunks) == 0
