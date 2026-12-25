# Postfiatd NFTokenModify evidence pack

NFTokenModify transactor rules at a pinned commit:
transaction format and featureDynamicNFT gate plus
featureNonFungibleTokensV1_1 extra-feature check,
universal-only flags, preflight owner and URI-length
rules, preclaim token lookup, mutable-flag and
issuer/authorized-minter permission checks, apply URI
set/remove via changeTokenURI, and result codes.
Evidence: `evidence/2026-12-25-nftokenmodify/`
(REPORT.md, INDEX.md, harness/model.py,
scripts/verify-upstream-pin.sh, unedited logs,
MANIFEST.sha256, clean-clone transcript archived in repo;
the clean-clone check also runs in CI). CI: harness,
upstream pin, manifest, tamper detection, clean clone;
separate tamper-abort expected-failure workflow.
`ci-evidence.md` at the repository root archives the
verification evidence for this pack: harness result and
digest, manifest and tamper checks, and clean-clone
evidence.
