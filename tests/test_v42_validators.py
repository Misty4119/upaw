import unittest
from upaw.validators import _pointer
from upaw.core import WorkflowError


class PointerTests(unittest.TestCase):
    def test_rfc_6901_escape_and_object_keys(self):
        self.assertEqual(_pointer({"a/b": {"~key": ["zero", "one"]}}, "/a~1b/~0key/1"), "one")
        self.assertEqual(_pointer({"01": "valid-object-key"}, "/01"), "valid-object-key")

    def test_python_only_array_indices_rejected(self):
        for pointer in ("/-1", "/01", "/+1", "/ 1", "/١", "/-"):
            with self.subTest(pointer=pointer), self.assertRaises(WorkflowError):
                _pointer([0, 1, 2], pointer)

    def test_invalid_escapes_rejected(self):
        for pointer in ("/a~2b", "/key~"):
            with self.subTest(pointer=pointer), self.assertRaises(WorkflowError):
                _pointer({"a~2b": True, "key~": True}, pointer)


if __name__ == "__main__":
    unittest.main()
