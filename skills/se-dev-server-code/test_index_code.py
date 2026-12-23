#!/usr/bin/env python3
"""Unit tests for the declaration indexer. They need no prepared server code.

Run: uv run test_index_code.py
"""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from index_code import FileProcessor

# The line numbers asserted below are 1-based positions in this text.
SOURCE = """\
namespace Test;

public class Outer
{
	public record struct Bare(int X);

	private readonly record struct Passage(int X, [property: Tag("a")] int Y);

	public readonly record struct Body<T>(T X) : IThing where T : struct
	{
		public int Twice => 2;
	}

	public record Plain(int X);

	public record class Explicit(int X) : IThing
	{
		public int Zero => 0;
	}

	public struct Classic
	{
		public int Value;
	}

	public void Run()
	{
		BODY
	}
}

public interface IThing
{
}
"""

STRUCTS = {
    "Bare": (5, 5),
    "Passage": (7, 7),
    "Body": (9, 12),
    "Classic": (21, 24),
}
CLASSES = {"Outer": (3, 30), "Plain": (14, 14), "Explicit": (16, 19)}

VALID_BODY = "int a = 1;"
# Valid C# that the grammar cannot parse, so the file goes through the text scan.
UNPARSABLE_BODY = "Unsafe.As<int, byte>(ref a) = b;"


def spans(entries):
    return {
        e.declaring_type: (e.start_line, e.end_line)
        for e in entries
        if e.entry_type == "declaration"
    }


class RecordDeclarationTests(unittest.TestCase):
    def index(self, body):
        """Run both passes over SOURCE and return their results."""
        with TemporaryDirectory() as folder:
            path = Path(folder) / "Outer.cs"
            path.write_text(SOURCE.replace("BODY", body), encoding="utf-8")
            processor = FileProcessor(folder)
            tree = processor.parser.parse(path.read_bytes())
            self.assertEqual(tree.root_node.has_error, body == UNPARSABLE_BODY)
            declarations = processor.process_file(path, False)
            processor.declared_interfaces = declarations.declared_interfaces
            processor.declared_classes = declarations.declared_classes
            processor.declared_structs = declarations.declared_structs
            return declarations, processor.process_file(path, True)

    def check(self, body):
        declarations, usages = self.index(body)
        self.assertEqual(spans(declarations.struct_entries), STRUCTS)
        self.assertEqual(spans(declarations.class_entries), CLASSES)
        self.assertEqual(set(declarations.declared_structs), set(STRUCTS))
        self.assertEqual(set(declarations.declared_classes), set(CLASSES))

        # Only reference types have a base class; both kinds implement interfaces.
        self.assertEqual(
            {e.child_class for e in usages.class_hierarchy_entries}, set(CLASSES)
        )
        self.assertEqual(
            {
                (e.implementing_type, e.interfaces)
                for e in usages.interface_implementation_entries
            },
            {("Body", "Test.IThing"), ("Explicit", "Test.IThing")},
        )
        owners = {
            e.symbol_name: e.declaring_type for e in declarations.property_entries
        }
        self.assertEqual(owners, {"Twice": "Body", "Zero": "Explicit"})

    def test_syntax_tree(self):
        self.check(VALID_BODY)

    def test_parse_error_recovery(self):
        self.check(UNPARSABLE_BODY)

    def test_text_scan(self):
        """The scan alone, as used when the tree lost every declaration."""
        with TemporaryDirectory() as folder:
            scanned = FileProcessor(folder)._scan_declarations(SOURCE.splitlines())
        found = {
            d["name"]: (d["kind"], d["start_line"], d["end_line"], d["bases"])
            for d in scanned
        }
        expected = {n: ("struct", *span, []) for n, span in STRUCTS.items()}
        expected |= {n: ("class", *span, []) for n, span in CLASSES.items()}
        expected["Plain"] = ("record", *CLASSES["Plain"], [])
        expected["Body"] = ("struct", *STRUCTS["Body"], ["IThing"])
        expected["Explicit"] = ("class", *CLASSES["Explicit"], ["IThing"])
        expected["IThing"] = ("interface", 32, 34, [])
        self.assertEqual(found, expected)


if __name__ == "__main__":
    unittest.main()
