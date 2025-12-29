"""
This module is the persistence of truth.

This answers:
        •	what a “step” means
        •	what “replay” means
        •	what “truth at time T” means
        •	how causality is recorded

It has strong semantic coupling to the runtime module.

They share these invariants:
        •	append-only transitions
        •	monotonic step index
        •	deterministic reducer
        •	snapshots

"""
