"""Exact cover, lexicographically smallest, for a batch of instances.

Input (one file): line 1 is T; each instance is a line "R C" followed by
R lines listing the 0-based columns that row covers.  For each instance
write the lexicographically smallest exact cover as ascending row
indices separated by single spaces, or -1 when no exact cover exists.

Method.  Comparing two covers' ascending index lists, the first index
where they differ decides, and the cover holding that index wins; so the
smallest list is the one whose characteristic vector is lexicographically
largest: include row 0 if any cover does, then row 1, and so on.  The
solver builds the answer that way, one row at a time.  A witness cover
of the columns still uncovered is kept throughout: a row already in the
witness is taken for free, a row conflicting with the answer so far is
never considered, and any other row is taken exactly when a feasibility
search finds a cover of the rest through it (which then becomes the new
witness).

The feasibility search is Algorithm X over bitmasks.  Columns are bits
of one integer (C <= 30), rows are bits of another (R <= 64).  The state
is the covered-column mask plus the mask of rows still available (rows
after the current index that touch no covered column); taking a row
removes every row sharing a column with it in one AND, with that
conflict mask built lazily the first time a row is used.  Branching
picks an uncovered column with few covering rows (columns are scanned
in order of increasing static degree, stopping at the first column with
at most two candidates, which is nearly always the minimum), tries the
witness row for that column first, and remembers covered masks proved
dead so later, narrower searches reuse the proof.  Two cheap cuts run
at every node: if every available row covers an even number of columns
the uncovered count must be even, and likewise modulo 3.  A later row
identical to an earlier one can never be in the smallest cover (swapping
in the earlier row makes the list smaller), so duplicates are dropped
before searching.

In grading the batch is the only file in /input and the answers go to
the matching file in /output; outside grading stdin/stdout are used, so
the brief's sample check works as written.  Python 3 standard library
only.
"""

import os
import sys

BIT = [1 << i for i in range(64)]
# Column token -> its bit, so parsing a row is dict lookups and ORs.
TOK = {str(i).encode(): 1 << i for i in range(30)}


def solve_instance(rows, ncols):
    """rows: list of column-bitmasks.  Return the smallest cover as a
    list of row indices, or None when there is no exact cover."""
    nrows = len(rows)
    full = (1 << ncols) - 1
    bit = BIT

    # Column -> mask of rows covering it; drop later duplicate rows.
    col_rows = [0] * ncols
    sizes = [0] * nrows
    seen = set()
    avail = 0
    odd_rows = 0
    not_mult3_rows = 0
    for r, mask in enumerate(rows):
        if mask in seen:
            continue
        seen.add(mask)
        row_bit = bit[r]
        avail |= row_bit
        size = mask.bit_count()
        sizes[r] = size
        if size & 1:
            odd_rows |= row_bit
        if size % 3:
            not_mult3_rows |= row_bit
        m = mask
        while m:
            lsb = m & -m
            col_rows[lsb.bit_length() - 1] |= row_bit
            m ^= lsb
    if 0 in col_rows:
        return None

    # Row -> mask of rows sharing a column with it (itself included),
    # built lazily: many rows are never branched on or tried.
    conflict = [None] * nrows

    def conflict_of(r, rows=rows, col_rows=col_rows, conflict=conflict):
        conf = conflict[r]
        if conf is None:
            conf = 0
            m = rows[r]
            while m:
                lsb = m & -m
                conf |= col_rows[lsb.bit_length() - 1]
                m ^= lsb
            conflict[r] = conf
        return conf

    # Scan columns rarest-first when choosing a branch column.
    degrees = [cr.bit_count() for cr in col_rows]
    order = [(bit[c], c)
             for c in sorted(range(ncols), key=degrees.__getitem__)]

    dead = {}          # covered mask -> smallest start index proved dead
    stack = []         # rows chosen by the running feasibility search
    wit_col = [-1] * ncols   # witness row covering each column, or -1
    start = -1         # feasibility searches may use rows after this

    def search(covered, avail, rest_count, full=full, rows=rows,
               sizes=sizes, col_rows=col_rows, order=order, dead=dead,
               stack=stack, odd_rows=odd_rows,
               not_mult3_rows=not_mult3_rows, bit=bit,
               conflict=conflict):
        if covered == full:
            return True
        proved = dead.get(covered)
        if proved is not None and start >= proved:
            return False
        if (rest_count & 1 and not avail & odd_rows) or (
                rest_count % 3 and not avail & not_mult3_rows):
            if proved is None or start < proved:
                dead[covered] = start
            return False
        # Choose an uncovered column with few covering rows.
        best_cand = 0
        best_count = 65
        best_col = -1
        for col_bit, c in order:
            if covered & col_bit:
                continue
            cand = col_rows[c] & avail
            count = cand.bit_count()
            if count == 0:
                if proved is None or start < proved:
                    dead[covered] = start
                return False
            if count < best_count:
                best_count = count
                best_cand = cand
                best_col = c
                if count <= 2:
                    break
        cand = best_cand
        # Try the witness row for this column first: it is part of a
        # known cover of a nearby state, so it often completes fast.
        # Conflict masks are looked up inline here, the hot path, and
        # built on first use.
        w = wit_col[best_col]
        if w >= 0 and (cand >> w) & 1:
            conf = conflict[w]
            if conf is None:
                conf = 0
                m = rows[w]
                while m:
                    lsb = m & -m
                    conf |= col_rows[lsb.bit_length() - 1]
                    m ^= lsb
                conflict[w] = conf
            stack.append(w)
            if search(covered | rows[w], avail & ~conf,
                      rest_count - sizes[w]):
                return True
            stack.pop()
            cand &= ~bit[w]
        while cand:
            lsb = cand & -cand
            r = lsb.bit_length() - 1
            conf = conflict[r]
            if conf is None:
                conf = 0
                m = rows[r]
                while m:
                    mlsb = m & -m
                    conf |= col_rows[mlsb.bit_length() - 1]
                    m ^= mlsb
                conflict[r] = conf
            stack.append(r)
            if search(covered | rows[r], avail & ~conf,
                      rest_count - sizes[r]):
                return True
            stack.pop()
            cand ^= lsb
        if proved is None or start < proved:
            dead[covered] = start
        return False

    # First witness: any exact cover at all.
    if not search(0, avail, ncols):
        return None
    witness = 0
    for r in stack:
        witness |= bit[r]
        cols = rows[r]
        while cols:
            lsb = cols & -cols
            wit_col[lsb.bit_length() - 1] = r
            cols ^= lsb
    del stack[:]

    # Greedy lexicographic construction.  The rows still worth deciding
    # are exactly the available ones, in ascending order: every other
    # row is decided, a dropped duplicate, or conflicts with the answer.
    answer = []
    covered = 0
    rest_count = ncols
    while avail:
        lsb = avail & -avail
        r = lsb.bit_length() - 1
        avail ^= lsb
        conf = conflict_of(r)
        if witness & lsb:
            answer.append(r)
            covered |= rows[r]
            rest_count -= sizes[r]
            avail &= ~conf
            continue
        # Take r exactly when the rest is still coverable through it.
        start = r
        if search(covered | rows[r], avail & ~conf,
                  rest_count - sizes[r]):
            answer.append(r)
            covered |= rows[r]
            rest_count -= sizes[r]
            avail &= ~conf
            witness = lsb
            for w in stack:
                witness |= bit[w]
                cols = rows[w]
                while cols:
                    clsb = cols & -cols
                    wit_col[clsb.bit_length() - 1] = w
                    cols ^= clsb
            del stack[:]
    return answer


def solve(data):
    lines = data.splitlines()
    if not lines:
        return b""
    total = int(lines[0])
    out = []
    pos = 1
    tok_bit = TOK
    for _ in range(total):
        header = lines[pos].split()
        pos += 1
        nrows = int(header[0])
        ncols = int(header[1])
        rows = []
        append = rows.append
        for _ in range(nrows):
            mask = 0
            for tok in lines[pos].split():
                mask |= tok_bit[tok]
            pos += 1
            append(mask)
        cover = solve_instance(rows, ncols)
        if cover is None:
            out.append("-1")
        else:
            out.append(" ".join(map(str, cover)))
    return ("\n".join(out) + "\n").encode()


def main():
    try:
        names = [n for n in os.listdir("/input") if n.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(os.path.join("/input", name), "rb") as fh:
            data = fh.read()
        result = solve(data)
        os.makedirs("/output", exist_ok=True)
        out_name = name[:-3] + ".out"
        with open(os.path.join("/output", out_name), "wb") as fh:
            fh.write(result)
    else:
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
