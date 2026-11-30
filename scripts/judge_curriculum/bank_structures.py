"""Original Coala problem-bank additions for linear, text, and range structures."""

from . import bank_structures_range, bank_structures_stack, bank_structures_text


def build():
    return [
        *bank_structures_stack.build(),
        *bank_structures_text.build(),
        *bank_structures_range.build(),
    ]
