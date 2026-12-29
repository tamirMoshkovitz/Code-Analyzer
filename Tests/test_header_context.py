from code_analyzer.analyzer import _extract_header_context


def test_no_header_lines():
    lines = ["int main() {\n", "    return 0;\n", "}\n"]
    header, stop_index = _extract_header_context(lines)
    assert header == ""
    assert stop_index == 0


def test_header_only():
    lines = ["#include <stdio.h>\n", "#include <string.h>\n", "using namespace std;\n"]
    header, stop_index = _extract_header_context(lines)
    assert header == "#include <stdio.h>\n#include <string.h>\nusing namespace std;\n"
    assert stop_index == 3


def test_blank_line_terminates_header():
    lines = ["#include <stdio.h>\n", "\n", "int main() {\n"]
    header, stop_index = _extract_header_context(lines)
    assert header == "#include <stdio.h>\n\n"
    assert stop_index == 2
