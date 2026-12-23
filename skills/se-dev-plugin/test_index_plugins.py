#!/usr/bin/env python3
"""Unit test for the declaration indexer. It needs no downloaded plugin sources.

Run: uv run test_index_plugins.py
"""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from index_plugins import FileProcessor

# The line numbers asserted below are 1-based positions in this text.
SOURCE = """\
namespace Test;

public record struct Bare(int X);

public readonly record struct Body<T>(T X) : IThing, IDisposable where T : struct
{
    public int Twice => 2;
}

public record Plain(int X);

public record class Explicit : Plain, IThing
{
    public int Zero => 0;
}

public struct Classic
{
    public int Value;
}

public interface IThing
{
}
"""


def spans(entries):
    return {
        e.declaring_type: (e.start_line, e.end_line)
        for e in entries
        if e.entry_type == 'declaration'
    }


class RecordDeclarationTests(unittest.TestCase):
    def test_record_kinds(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / 'Types.cs'
            path.write_text(SOURCE, encoding='utf-8')
            processor = FileProcessor(folder)
            declarations = processor.process_file(path, False)
            processor.declared_interfaces = declarations.declared_interfaces
            processor.declared_classes = declarations.declared_classes
            processor.declared_structs = declarations.declared_structs
            usages = processor.process_file(path, True)

        structs = {'Bare': (3, 3), 'Body': (5, 8), 'Classic': (17, 20)}
        classes = {'Plain': (10, 10), 'Explicit': (12, 15)}
        self.assertEqual(spans(declarations.struct_entries), structs)
        self.assertEqual(spans(declarations.class_entries), classes)
        self.assertEqual(set(declarations.declared_structs), set(structs))
        self.assertEqual(set(declarations.declared_classes), set(classes))

        # Every base of a record struct is an interface, even an unknown one.
        self.assertEqual(
            {(e.child_class, e.parent_class) for e in usages.class_hierarchy_entries},
            {('Explicit', 'Plain')},
        )
        self.assertEqual(
            {
                (e.implementing_type, name.rpartition('.')[2])
                for e in usages.interface_implementation_entries
                for name in e.interfaces.split(',')
            },
            {('Body', 'IThing'), ('Body', 'IDisposable'), ('Explicit', 'IThing')},
        )


if __name__ == '__main__':
    unittest.main()
