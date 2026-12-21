# TFIM scaling comparison

The width and depth cohorts test whether the iPrune certificate stays informative
and whether the recovered energy ranking changes at matched deletion counts.
The upper panels report the fraction of iPrune paths with pair bound below one.
The lower panels report the mean seed-paired iPrune minus dynamic-probe energy
gap per spin, with sample SD. The paired sign is positive when the dynamic
probe has lower energy. Seed coverage is shown as matched over attempted.

The figure uses every matched seed from the width and depth archives. The
depth archive includes four- and six-layer rings at 6 and 10 qubits and the
exploratory eight-layer extension at 10 qubits. Static-probe outcomes remain
in the numeric tables because the static probe was absent from the original
depth comparisons. Width and depth results represent distinct checkpoints.
They are not joined across cohorts. Error bars are descriptive and no tests
are represented.

The drawing source uses the archived checkpoint reader and writes
`scaling_comparison_source.csv` with every paired result and the certificate
value used to construct the figure. Panel alignment and PDF collision
checks pass. The PDF text floor is 8.3 pt. The source validator's generic
width warning is expected because the 152.9 mm figure is sized for IOP's
153 mm manuscript text area. A final-size visual review confirms readable
labels, distinct line styles and clear separation of the depth cohorts.
