# Christmas 26 production

[Run the private rendering tools](Geometry/README.md) in an isolated working directory. Keep the Complete Sources archive outside the public repository. The live concert site has no dependency on these scripts.

- [Backstage transitions](Geometry/Christmas26-Backstage.md) covers S00–S23, including the drummer’s age change across S20.
- [Visualizer checks](Geometry/Christmas26-QC.csv) records 23 private renders and five audio alignment samples per track. These checks do not certify character animation or lip-sync.
- [Chorus floor marks](Geometry/marks.csv) and [clearance tests](Geometry/clearance.json) document the seven-person blocking study for track 1.

## Check without recordings

Run from the production directory with Python 3.10+, NumPy, Pillow and a C++17 compiler.

    python Geometry/blocking.py --test
    g++ -std=c++17 -fsyntax-only Geometry/stream.cpp
    g++ -std=c++17 -fopenmp -fsyntax-only Geometry/T01/stage.cpp

The blocking test writes marks.csv and clearance.json to the current directory. Compare those with the snapshots under Geometry. Review any changes before promoting a new set of marks.

Keep human approval separate from render validation. No script uploads or publishes media.
