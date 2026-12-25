#!/usr/bin/env bash
# Fetch postfiatd at the pinned commit, verify HEAD, and grep anchor
# symbols as spot checks. The greps are anchors only: they do not
# verify every line cited in REPORT.md.
set -euo pipefail
PIN=0085a1ff885d6a446369cf73a4430f75af22be55
WORK="$(mktemp -d)"
git init -q "$WORK"
cd "$WORK"
git remote add origin https://github.com/postfiatorg/postfiatd.git
git fetch -q --depth 1 origin "$PIN"
git checkout -q FETCH_HEAD
HEAD_SHA="$(git rev-parse HEAD)"
echo "$HEAD_SHA"
test "$HEAD_SHA" = "$PIN"
echo "PIN VERIFIED: HEAD == $PIN"
grep -n "NFTokenModify::checkExtraFeatures" src/xrpld/app/tx/detail/NFTokenModify.cpp
grep -n "NFTokenModify::preflight" src/xrpld/app/tx/detail/NFTokenModify.cpp
grep -n "NFTokenModify::preclaim" src/xrpld/app/tx/detail/NFTokenModify.cpp
grep -n "NFTokenModify::doApply" src/xrpld/app/tx/detail/NFTokenModify.cpp
grep -n "TRANSACTION(ttNFTOKEN_MODIFY, 61, NFTokenModify," include/xrpl/protocol/detail/transactions.macro
grep -n "featureDynamicNFT" include/xrpl/protocol/detail/transactions.macro
grep -n "flagMutable = 0x0010" include/xrpl/protocol/nft.h
grep -n "maxTokenURILength = 256" include/xrpl/protocol/Protocol.h
grep -n "changeTokenURI" src/xrpld/app/tx/detail/NFTokenUtils.cpp
grep -n "tecNO_PERMISSION = 139" include/xrpl/protocol/TER.h
echo "UPSTREAM PIN CHECK PASS"
