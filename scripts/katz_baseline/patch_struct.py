#!/usr/bin/env python3
r"""Minimal MATLAB->Octave compatibility patches for SynRBPbind's Struct.m.

Two changes, both dialect-only. Neither changes what the script computes.

1. regexp(..., ')[.]')  ->  regexp(..., '\)[.]')
   MATLAB's regexp tolerates an unmatched ')' as a literal character.
   Octave uses PCRE, which rejects it ("unmatched parentheses at position 0").
   Escaping it makes the pattern mean exactly what MATLAB already meant.
   2 sites (lines 92 and 139).

2. save('structure_matrix_tmp.mat','struct_mat')
   -> save('-v7','structure_matrix_tmp.mat','struct_mat')
   MATLAB's default save format is v7, which scipy.io.loadmat reads.
   Octave's default is its own text format, which scipy cannot read.
   DisSeqs_class.py reads this file with sio.loadmat, so it must be v7.
   1 site (line 200).
"""
import sys

path = sys.argv[1]
src = open(path, encoding="utf-8", errors="surrogateescape", newline="").read()

n1 = src.count("),')[.]')")
n2 = src.count("save( 'structure_matrix_tmp.mat','struct_mat');")
if n1 != 2:
    sys.exit(f"FAIL: expected 2 regexp sites, found {n1}")
if n2 != 1:
    sys.exit(f"FAIL: expected 1 save site, found {n2}")

src = src.replace("),')[.]')", "),'\\)[.]')")
src = src.replace(
    "save( 'structure_matrix_tmp.mat','struct_mat');",
    "save('-v7','structure_matrix_tmp.mat','struct_mat');",
)

open(path, "w", encoding="utf-8", errors="surrogateescape", newline="").write(src)
print(f"patched {path}: {n1} regexp site(s), {n2} save site(s)")
