# Legacy Studio build repair

**Status:** scoped development repair, not a product release or security certification.

The historical main CI run [52359101142](https://github.com/Aequera/axiform/actions/runs/52359101142) exposed unrelated legacy failures while the research replay passed. This change addresses the reproducible frontend and packaging-input issues without modifying the Python containment test or sandbox implementation.

| Issue | Repair | Evidence |
| --- | --- | --- |
| ESLint errors for Node scripts | Explicit Node globals for .js/.mjs/.cjs; make provenance verifier compatible with the repository's ESM package while preserving its requested existing Sigstore module loader. | Local lint passed; verifier syntax passed; trust verification itself not rerun. |
| Vite/Vitest plugin type mismatch | Use Vitest 3.2.6 which declares Vite 6 compatibility; resolve Vite 6.4.6 once instead of a nested conflicting Vite. | npm ls, TypeScript build and Vite build passed. |
| Test renders leaked between cases | Explicitly register Testing Library cleanup with Vitest's imported afterEach. | All three existing tests pass unchanged, after reproducing two leaked-render failures. |
| Unlocked npm dependencies | Commit package-lock v3 and use npm ci in existing CI. | Clean offline npm ci from frozen cache; all 394 lock entries checked for registry URL/integrity where applicable. |
| Tauri missing icon inputs | Commit original historical Axiform mark as a source SVG, generate desktop icons with the existing Tauri CLI and list bundle icons. | Decoded PNG, ICO and ICNS assets; required ICO layer sizes present. |
| Rust cache looks for manifest in wrong directory | Set the existing rust-cache action workspace to src-tauri. | Requires CI runner verification. |

## Verification

In a disposable Linux checkout of main at `76ce3ec6a943485bc780cda0076594db33540c4d`, Node 24.24.0, npm 11.21.3:

```sh
npm install --ignore-scripts --no-audit --no-fund
npm ci --offline --ignore-scripts --no-audit --no-fund
npm run lint
npm test
npm run build
node --check research/npm-provenance/verify-native.js
```

Both local rounds passed lint, 3/3 existing tests (after explicit cleanup was added), and production frontend build. Offline installation requires the populated npm cache. The existing GitHub runners still need actual results, including Node 22, Rust compilation, and native platform builds. npm emitted an ESLint support lifecycle warning; a larger lint-tool migration is separate. This is not a dependency security audit.

Icon source: `src-tauri/icons/app-icon.svg` adapts the repository's original site/index.html geometric mark to a contrasting square, not a change to the public website. Generated desktop files with local Tauri CLI 2.13.1:

```sh
./node_modules/.bin/tauri icon src-tauri/icons/app-icon.svg --output src-tauri/icons
```

## Remaining boundary

No local Rust compiler was available. The Linux host refused even a benign isolated bubblewrap command with a network-namespace permission error both with and without the existing RLIMIT_NPROC=16. GitHub's historical runner reported a resource-unavailable namespace error; these errors need not have the same cause. No valid native sandbox result is claimed. Existing sandbox integration tests must remain enabled and passing on a suitable runner; no privileges, resource limits, or isolation were relaxed. Do not merge merely because the frontend is green.
