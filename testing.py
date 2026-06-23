from itertools import combinations as combo_repl
import re

combo = ["{", "/", "a", "b", "c", "d", "e", "f", "g", "h", "i", "A", "B", "C", "D", "E", "F", "G", "1", "2", "3", "4", "-", "@", "$", "^", "*", "5", "6", "7"]

lst = ["".join(s) for s in combo_repl(combo, 8)][:80]

print(lst)

for s in lst:
    print(re.findall(r"^(?=.*\d).{8,}$", s))