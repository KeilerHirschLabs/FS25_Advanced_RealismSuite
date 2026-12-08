# Release notes / patchnotes template

**Template for future releases of the full ARS suite or its modules.** A standalone Physics Beta has been published; do not confuse that with general availability of the full ARS suite. Complete from the final committed build, reviewed changes and actual operator gameplay acceptance before publishing a ZIP.

## Advanced Realism Suite (ARS) — vX.Y.Z.W

**Release date:** TBD · **FS25 build:** TBD · **PC/Mac**

### New features
- [Player-visible functionality; supported vehicles/equipment and access path]

### Improvements
- [Observable gameplay or usability change]

### Bug fixes
- [Problem, trigger, and verified fix]

### Installation and compatibility
- **Exact ZIP / mod identifier:** [value]
- **Existing saves and settings:** [test evidence, required backups, migration steps]
- **Required mods and conflicts:** [tested conditions]
- **Update procedure:** [steps verified in FS25]

### Test and acceptance evidence
- **Lua / XML / CI:** [test count and commit]
- **In-game:** [FS25 version, save, test scenario]
- **Save/reload, multiplayer, late join, dedicated server:** [separate outcomes]
- **Known limitations:** [open bugs supported by evidence]

### Credits and download
For the standalone Physics Beta, build from the exact committed source using
`python tools/package_physics_beta.py <new-zip-path>`. The builder includes the
project licence and notices and validates the package member set; this does not
replace asset-rights clearance, gameplay acceptance or release authorization.

- **License/third-party rights:** [confirmed]
- **Contributors:** [confirmed credits]
- **Release ZIP:** [published GitHub Release link]
- **Checksum (SHA-256):** [exact build]

**Do not infer a release from a passing unit test, closed issue or the existence of a candidate ZIP.** Update the public changelog, feature status and roadmap only after reviewing actual delivered functionality.
