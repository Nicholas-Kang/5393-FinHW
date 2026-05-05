"""
EE 5393 HW#3 — Conditional Permutations for Figure 1 Circuit (CORRECTED)
=========================================================================

CIRCUIT (Figure 1) — alternating AND/OR gates with feedback:
  g1: AND(x1, f6) -> f1      (f6 feeds back from the output of g6)
  g2: OR (f1, x2) -> f2
  g3: AND(f2, x3) -> f3
  g4: OR (f3, x1) -> f4
  g5: AND(f4, x2) -> f5
  g6: OR (f5, x3) -> f6

Since f6 feeds back into g1, for each input (x1,x2,x3) we solve for the
unique fixed point f6 ∈ {0,1} that makes the circuit self-consistent.
This gives f1..f6 as well-defined functions of (x1,x2,x3):

  f1 = x1·(x2 + x3)      = AND(x1, OR(x2, x3))
  f2 = x2 + x1·x3        = OR (x2, AND(x1, x3))
  f3 = x3·(x1 + x2)      = AND(x3, OR(x1, x2))
  f4 = x1 + x2·x3        = OR (x1, AND(x2, x3))
  f5 = x2·(x1 + x3)      = AND(x2, OR(x1, x3))
  f6 = x3 + x1·x2        = OR (x3, AND(x1, x2))

EXPANSION RULES:
  All sequences yield A when the function = 1, identity when = 0.
  Convention: any non-identity permutation = logical 1.

  AND(xa, OR(xb,xc)) targeting T,  using T = comm(Q,R)  [AND_FACTOR]:
    {xa : Q,   *  }
    {xb : *,   Qa }   ─┐ OR(xb,xc) targeting R:
    {xc : *,   Ra }    │ NAND(xb',xc') targeting R
    {xb : *,   Qa'}   ─┤ using R^{-1}=Qa,Ra with comm(Qa,Ra)=R^{-1}
    {xc : R,   Ra^{-1}·R}  ─┘
    {xa : Q',  *  }
    {xb : *,   Qb }   ─┐ OR(xb,xc) targeting R^{-1}
    {xc : *,   Rb }    │
    {xb : *,   Qb'}   ─┤
    {xc : R',  Rb^{-1}·R'} ─┘

  OR(xa, AND(xb,xc)) targeting T,  using T^{-1} = comm(Q,R)  [NAND_FACTOR]:
    {xa : *,   Q  }
    {xb : Q'', *  }   ─┐ NAND(xb,xc) targeting R:
    {xc : R'', *  }    │ using R^{-1}=Q'',R'' with comm(Q'',R'')=R^{-1}
    {xb : Q''',*  }   ─┤
    {xc : R''^{-1}·R, R} ─┘
    {xa : *,   Q' }
    {xb : Q2'',*  }   ─┐ {NAND(xb,xc): R^{-1}T, T} block
    {xc : R2'',*  }    │ using comm(Q2'',R2'')=R
    {xb : Q2''',* }   ─┤
    {xc : R2''^{-1}·(R^{-1}T), R^{-1}T} ─┘

Named permutations (cycle notation — e.g. (1 4 3 5 2) means 1→4→3→5→2→1):
  A = (1 4 3 5 2),  B = (1 4 5 2 3),  C = (1 3 4 2 5)
  D = (1 2 4 5 3),  E = (1 4 2 3 5)
"""

# Permutation arithmetic (cycle notation, 5 elements)
#  

def from_cycle(lst):
    """Cycle notation: from_cycle([1,4,3,5,2]) encodes 1→4→3→5→2→1."""
    p = {i: i for i in range(1, 6)}
    n = len(lst)
    for k in range(n):
        p[lst[k]] = lst[(k + 1) % n]
    return p

def compose(p, q):   return {i: q[p[i]] for i in p}   # apply p first, then q
def inverse(p):      return {v: k for k, v in p.items()}
def identity():      return {i: i for i in range(1, 6)}
def to_tuple(p):     return tuple(p[i] for i in range(1, 6))
def is_identity(p):  return all(p[i] == i for i in p)
def comm(X, Y):      return compose(compose(compose(X, Y), inverse(X)), inverse(Y))

I = identity()

#  
#  Named permutations (homework PDF p. 2)
#  

A = from_cycle([1, 4, 3, 5, 2])
B = from_cycle([1, 4, 5, 2, 3])
C = from_cycle([1, 3, 4, 2, 5])
D = from_cycle([1, 2, 4, 5, 3])
E = from_cycle([1, 4, 2, 3, 5])

NAMED = {
    'A': A,  "A'": inverse(A),
    'B': B,  "B'": inverse(B),
    'C': C,  "C'": inverse(C),
    'D': D,  "D'": inverse(D),
    'E': E,  "E'": inverse(E),
    '*': I,
}

def label(p):
    t = to_tuple(p)
    for name, q in NAMED.items():
        if to_tuple(q) == t:
            return name
    return str(list(t))

#  
# Factorization tables
#  

# AND_FACTOR[T] = (Q,R) such that T = comm(Q,R) = Q·R·Q'·R'
AND_FACTOR = {
    'A':  (C, B),   "A'": (B, C),
    'B':  (C, D),   "B'": (D, C),
    'C':  (D, E),   "C'": (E, D),
    'D':  (E, B),   "D'": (B, E),
    'E':  (D, A),   "E'": (A, D),
}

# NAND_FACTOR[T] = (Q,R) such that T^{-1} = comm(Q,R)
NAND_FACTOR = {
    'A':  (B, C),   "A'": (C, B),
    'B':  (D, C),   "B'": (C, D),
    'C':  (E, D),   "C'": (D, E),
    'D':  (B, E),   "D'": (E, B),
    'E':  (A, D),   "E'": (D, A),
}

#  
#  Step and sequence runner
#  

class Step:
    """Conditional permutation step {var : p1, p0}."""
    def __init__(self, var, p1, p0=None):
        self.var = var
        self.p1  = p1
        self.p0  = p0 if p0 is not None else I

    def apply(self, state, inputs):
        val  = inputs[self.var] if self.var else 1
        return compose(state, self.p1 if val else self.p0)

    def __repr__(self):
        return f"{{{self.var}: {label(self.p1)}, {label(self.p0)}}}"

def run(seq, inputs):
    state = I
    for step in seq:
        state = step.apply(state, inputs)
    return state

def and_raw(xa, xb, T_name):
    """
    4-step AND(xa, xb) targeting T.  Yields T when xa=xb=1, I otherwise.
    T = comm(Q,R)  [AND_FACTOR].
    Steps: {xa:Q,*}{xb:R,*}{xa:Q',*}{xb:R',*}
    """
    T = NAMED[T_name]
    Q, R = AND_FACTOR[T_name]
    return [Step(xa, Q, I), Step(xb, R, I),
            Step(xa, inverse(Q), I), Step(xb, inverse(R), I)]

def nand_raw(xa, xb, T_name):
    """
    4-step NAND(xa, xb) targeting T.  Yields T when NAND=1, I when NAND=0.
    T^{-1} = comm(Q,R)  [NAND_FACTOR].
    Steps: {xa:Q,*}{xb:R,*}{xa:Q',*}{xb:R'T, T}
    """
    T = NAMED[T_name]
    Q, R = NAND_FACTOR[T_name]
    Ri   = inverse(R)
    last_p1 = compose(Ri, T)   # R^{-1}·T
    return [Step(xa, Q, I), Step(xb, R, I),
            Step(xa, inverse(Q), I), Step(xb, last_p1, T)]

def or_raw(xa, xb, T_name):
    """
    4-step OR(xa, xb) targeting T.  Yields T when OR=1, I when OR=0.
    OR = NAND(xa', xb'), so use NAND_FACTOR with negated inputs.
    T^{-1} = comm(Q,R):
      {xa:*,Q}{xb:*,R}{xa:*,Q'}{xb:T, R^{-1}T}
    """
    T = NAMED[T_name]
    Q, R = NAND_FACTOR[T_name]
    Ri      = inverse(R)
    last_p1 = T               # when xb=1  (xb'=0)
    last_p0 = compose(Ri, T)  # when xb=0  (xb'=1): R^{-1}T
    return [Step(xa, I, Q), Step(xb, I, R),
            Step(xa, I, inverse(Q)), Step(xb, last_p1, last_p0)]

def nand_modified(xa, xb, M, T_name):
    """
    4-step block yielding M when NAND(xa,xb)=1, T when NAND(xa,xb)=0.
    (Used as the last sub-block in OR(var, AND(...)) expansion.)

    Derivation: we need comm(Q'',R'') = R where R is from NAND_FACTOR[T_name].
    So look up AND_FACTOR[R_name] to get (Q'',R'').
    Steps: {xa:Q'',*}{xb:R'',*}{xa:Q''^{-1},*}{xb:R''^{-1}·M, M}
    """
    T  = NAMED[T_name]
    Q_outer, R_outer = NAND_FACTOR[T_name]   # T^{-1} = comm(Q_outer, R_outer)
    # Need comm(Q'',R'') = R_outer
    R_outer_name = next(k for k, v in NAMED.items() if to_tuple(v) == to_tuple(R_outer))
    Q2, R2 = AND_FACTOR[R_outer_name]        # R_outer = comm(Q2,R2)
    R2i = inverse(R2)
    return [Step(xa, Q2, I), Step(xb, R2, I),
            Step(xa, inverse(Q2), I), Step(xb, compose(R2i, M), M)]


def seq_and_of_or(xa, xb, xc, T_name='A'):
    """
    10-step sequence for AND(xa, OR(xb,xc)) targeting T.
    Yields T when function=1, I when function=0.

    T = comm(Q,R)  [AND_FACTOR[T_name]]:
      {xa : Q,  *}         (1 step)
      OR(xb,xc) → R        (4 steps: or_raw targeting R)
      {xa : Q', *}         (1 step)
      OR(xb,xc) → R^{-1}   (4 steps: or_raw targeting R_inverse)
    """
    T = NAMED[T_name]
    Q, R = AND_FACTOR[T_name]
    Qi   = inverse(Q)
    Ri   = inverse(R)
    Ri_name = next(k for k, v in NAMED.items() if to_tuple(v) == to_tuple(Ri))

    return ([Step(xa, Q, I)]
            + or_raw(xb, xc, next(k for k,v in NAMED.items() if to_tuple(v)==to_tuple(R)))
            + [Step(xa, Qi, I)]
            + or_raw(xb, xc, Ri_name))

def seq_or_of_and(xa, xb, xc, T_name='A'):
    """
    10-step sequence for OR(xa, AND(xb,xc)) targeting T.
    Yields T when function=1, I when function=0.

    OR(xa,AND(xb,xc)) = NAND(xa', NAND(xb,xc)).
    T^{-1} = comm(Q,R)  [NAND_FACTOR[T_name]]:
      {xa : *,  Q}         (1 step — negated xa)
      NAND(xb,xc) → R      (4 steps: nand_raw targeting R)
      {xa : *,  Q'}        (1 step — negated xa)
      {NAND(xb,xc): R^{-1}T, T}  (4 steps: nand_modified)
    """
    T = NAMED[T_name]
    Q, R = NAND_FACTOR[T_name]
    Qi   = inverse(Q)
    Ri   = inverse(R)
    R_name = next(k for k, v in NAMED.items() if to_tuple(v) == to_tuple(R))
    M = compose(Ri, T)   # R^{-1}·T  (target for NAND=1 case in last block)

    return ([Step(xa, I, Q)]
            + nand_raw(xb, xc, R_name)
            + [Step(xa, I, Qi)]
            + nand_modified(xb, xc, M, T_name))



def eval_circuit(x1, x2, x3):
    """Solve the fixed-point equation and return (f1..f6)."""
    for f6 in range(2):
        f1 = x1 & f6
        f2 = f1 | x2
        f3 = f2 & x3
        f4 = f3 | x1
        f5 = f4 & x2
        f6c = f5 | x3
        if f6c == f6:
            return f1, f2, f3, f4, f5, f6
    raise ValueError("No fixed point found")

SEQUENCES = {
    'f1': seq_and_of_or('x1', 'x2', 'x3'),   # AND(x1, OR(x2,x3))
    'f2': seq_or_of_and('x2', 'x1', 'x3'),   # OR(x2, AND(x1,x3))
    'f3': seq_and_of_or('x3', 'x1', 'x2'),   # AND(x3, OR(x1,x2))
    'f4': seq_or_of_and('x1', 'x2', 'x3'),   # OR(x1, AND(x2,x3))
    'f5': seq_and_of_or('x2', 'x1', 'x3'),   # AND(x2, OR(x1,x3))
    'f6': seq_or_of_and('x3', 'x1', 'x2'),   # OR(x3, AND(x1,x2))
}

BOOLEAN_FN = {
    'f1': lambda x1,x2,x3: x1 & (x2 | x3),
    'f2': lambda x1,x2,x3: x2 | (x1 & x3),
    'f3': lambda x1,x2,x3: x3 & (x1 | x2),
    'f4': lambda x1,x2,x3: x1 | (x2 & x3),
    'f5': lambda x1,x2,x3: x2 & (x1 | x3),
    'f6': lambda x1,x2,x3: x3 | (x1 & x2),
}

#   Main — verify and print  

def all_inputs():
    for x1 in range(2):
        for x2 in range(2):
            for x3 in range(2):
                yield x1, x2, x3

def verify(seq, fn, name):
    errors = []
    for x1, x2, x3 in all_inputs():
        inp = {'x1': x1, 'x2': x2, 'x3': x3}
        expected = fn(x1, x2, x3)
        result   = run(seq, inp)
        got      = 0 if is_identity(result) else 1
        if got != expected:
            errors.append(f"    ✗ ({x1},{x2},{x3}): expected {expected}, got {got}, perm={to_tuple(result)}")
    if errors:
        print(f"  {name}: FAILED")
        for e in errors: print(e)
        return False
    print(f"  {name}: ✓  ({len(seq)} steps)")
    return True

def main():
    print("=" * 64)
    print("EE 5393 HW#3 — Conditional Permutations (Corrected Circuit)")
    print("=" * 64)
    print()

    # Truth table
    print("Circuit truth table (with fixed-point feedback f6→g1):")
    print(f"{'x1':>4} {'x2':>4} {'x3':>4} | {'f1':>4} {'f2':>4} {'f3':>4} {'f4':>4} {'f5':>4} {'f6':>4}")
    print("-" * 52)
    for x1, x2, x3 in all_inputs():
        fs = eval_circuit(x1, x2, x3)
        print(f"{x1:>4} {x2:>4} {x3:>4} | " + " ".join(f"{f:>4}" for f in fs))
    print()
    print("Fixed-point boolean formulas:")
    print("  f1 = AND(x1, OR(x2,x3)) = x1(x2+x3)")
    print("  f2 = OR (x2, AND(x1,x3)) = x2+x1·x3")
    print("  f3 = AND(x3, OR(x1,x2)) = x3(x1+x2)")
    print("  f4 = OR (x1, AND(x2,x3)) = x1+x2·x3")
    print("  f5 = AND(x2, OR(x1,x3)) = x2(x1+x3)")
    print("  f6 = OR (x3, AND(x1,x2)) = x3+x1·x2")
    print()

    # Verify all sequences
    print("=" * 64)
    print("Verifying sequences (target = A; non-identity ↔ output = 1):")
    print("=" * 64)
    all_ok = True
    for name, seq in SEQUENCES.items():
        ok = verify(seq, BOOLEAN_FN[name], name)
        all_ok = all_ok and ok
    print()
    print("All correct!" if all_ok else "Some errors!")
    print()

    # Print sequences
    print("=" * 64)
    print("Conditional Permutation Sequences ")
    print("Format: {variable : perm_if_1, perm_if_0}   (* = identity)")
    print("=" * 64)
    for name, seq in SEQUENCES.items():
        print(f"\n{name}:  ({len(seq)} steps)")
        for k, step in enumerate(seq, 1):
            print(f"  [{k:>2}]  {step}")

    print()
    print("Named permutations (cycle notation):")
    for n in ['A','B','C','D','E']:
        print(f"  {n} = ({' '.join(str(x) for x in ([1,4,3,5,2] if n=='A' else [1,4,5,2,3] if n=='B' else [1,3,4,2,5] if n=='C' else [1,2,4,5,3] if n=='D' else [1,4,2,3,5]))})")
    print()

if __name__ == '__main__':
    main()