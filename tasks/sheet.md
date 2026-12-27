Write a Python 3 module sheet.py (standard library only) with a class Sheet: set(cell, raw), get(cell), copy(src, dst), insert_row(n).
S1 Cells are named A1 to ZZ9999, case-insensitive. raw is a number, a text, None or "". None and "" clear the cell; get of an empty cell is None. A text starting with "=" is a formula, any other text is returned unchanged.
S2 Formulas: + - * / ^, parentheses, decimals, spaces, unary minus. ^ is right-associative and binds tighter than a unary minus on its left: -2^2 is -4, 2^-1 is 0.5, 2^3^2 is 512.
S3 References read other cells and always show current values. An empty cell counts as 0 in arithmetic, a text gives "#VALUE!".
S4 SUM, MIN, MAX, COUNT take any number of expressions and ranges such as A1:B3 (corners in any order). In ranges, texts and empty cells are ignored. MIN and MAX of no numbers are 0. Function names are case-insensitive.
S5 = <> < <= > >= have the lowest precedence and give True or False. IF(cond, a, b) evaluates only the chosen branch: errors and cycles in the other branch do not matter.
S6 Errors are returned as texts: "#DIV/0!", "#VALUE!", "#CYCLE!", "#ERROR!" (bad syntax or unknown function), "#REF!". Any formula or range using a cell with an error gives that error (the leftmost one).
S7 Every cell on a cycle or depending on one is "#CYCLE!". Breaking the cycle repairs all of them.
S8 copy(src, dst) copies the raw content. Relative references move by the same offset, parts marked with $ stay (A$1, $A1, $A$1). A reference that leaves the sheet becomes #REF!, and the copied formula gives "#REF!".
S9 insert_row(n) inserts an empty row before row n. Cells at row n or below move down, and all references in all formulas (also with $) keep pointing to the same cells. A range with the new row inside it grows.
S10 A chain of 3000 formulas (A2 "=A1+1", A3 "=A2+1", ...) works, and get takes under 2 seconds. So does a chain of 60 formulas of the form "=A1+A1", "=A2+A2", ...
