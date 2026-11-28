#!/usr/bin/env python3

import unittest

from unsafe_fn_extractor_lexer import extract_unsafe_fn


def extract(source):
    lines = source.splitlines(keepends=True)
    return extract_unsafe_fn(lines)


def ranges(source):
    return [
        (fn.start_line_no, fn.end_line_no)
        for fn in extract(source)
    ]


class TestUnsafeFnLexer(unittest.TestCase):

    def test_normal_unsafe_function(self):
        source = """\
unsafe fn test() {
}
"""
        self.assertEqual(ranges(source), [(1, 2)])

    def test_unsafe_extern_function(self):
        source = """\
unsafe extern fn test() {
}
"""
        self.assertEqual(ranges(source), [(1, 2)])

    def test_unsafe_extern_c_function(self):
        source = """\
unsafe extern "C" fn test() {
}
"""
        self.assertEqual(ranges(source), [(1, 2)])

    def test_pub_unsafe_extern_system_function(self):
        source = """\
pub unsafe extern "system" fn test() {
}
"""
        self.assertEqual(ranges(source), [(1, 2)])

    def test_macro_function_template(self):
        source = """\
macro_rules! make_fn {
    ($name:ident) => {
        pub unsafe fn $name() {
        }
    };
}
"""
        self.assertEqual(ranges(source), [(3, 4)])

    def test_nested_unsafe_function(self):
        source = """\
unsafe fn outer() {
    unsafe fn inner() {
    }
}
"""
        self.assertEqual(
            ranges(source),
            [(1, 4), (2, 3)]
        )

    def test_line_comment_is_ignored(self):
        source = """\
// unsafe fn fake() {
unsafe fn real() {
}
"""
        self.assertEqual(ranges(source), [(2, 3)])

    def test_block_comment_is_ignored(self):
        source = """\
/*
unsafe fn fake() {
}
*/
unsafe fn real() {
}
"""
        self.assertEqual(ranges(source), [(5, 6)])

    def test_string_literal_is_ignored(self):
        source = '''\
let value = "unsafe fn fake() {";
unsafe fn real() {
}
'''
        self.assertEqual(ranges(source), [(2, 3)])

    def test_raw_identifier(self):
        source = """\
pub unsafe fn r#try() {
}
"""
        self.assertEqual(ranges(source), [(1, 2)])

    def test_function_pointer_type_is_ignored(self):
        source = """\
type Callback = unsafe fn() -> ();
"""
        self.assertEqual(ranges(source), [])

    def test_function_declaration_without_body_is_ignored(self):
        source = """\
unsafe fn declared();
"""
        self.assertEqual(ranges(source), [])

    def test_multiline_function_signature(self):
        source = """\
unsafe fn test(
    value: usize,
) -> usize {
    value
}
"""
        self.assertEqual(ranges(source), [(1, 5)])


if __name__ == "__main__":
    unittest.main(verbosity=2)
