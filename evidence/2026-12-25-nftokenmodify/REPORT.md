# Postfiatd NFTokenModify evidence pack

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`. [FAKTA] Every source claim below
was read at that commit in a local checkout and cited by
file and line. [ANALISIS] The harness is a synthetic branch
model of those citations; it does not execute postfiatd.
[ESTIMASI] No live-network quantities are estimated.

Paths: transactors `src/xrpld/app/tx/detail/`, protocol
`include/xrpl/protocol/`. NFTokenModify.cpp/.h,
NFTokenUtils.cpp/.h and Transactor.h are transactor-detail
files unless pathed.

## A1. Transactor, format, flags, feature gates

[FAKTA] `ttNFTOKEN_MODIFY` is transaction type 61,
delegatable, gated on `featureDynamicNFT`, with required
`sfNFTokenID` and optional `sfOwner` and `sfURI`
(`include/xrpl/protocol/detail/transactions.macro:801-809`).
The class derives from `Transactor`, uses a `Normal`
consequences factory, and declares `checkExtraFeatures`,
`preflight`, `preclaim`, and `doApply`
(`NFTokenModify.h:27-47`); it declares no `getFlagsMask`
and no `calculateBaseFee` override, so the defaults apply.
[FAKTA] Two feature gates stack: `invokePreflight` returns
`temDISABLED` when the transaction type's macro feature
(`featureDynamicNFT`) is not enabled, then when
`checkExtraFeatures` fails, then flag-mask preflight, then
`T::preflight` (`Transactor.h:412-431`).
`NFTokenModify::checkExtraFeatures` additionally requires
`featureNonFungibleTokensV1_1`
(`NFTokenModify.cpp:28-32`). Both features are declared
supported, default-yes
(`include/xrpl/protocol/detail/features.macro:60,96`);
that declaration alone does not establish enablement on
any live network.
[FAKTA] Flags are universal-only by default:
`Transactor::getFlagsMask` returns `tfUniversalMask`
(`Transactor.cpp:303-306`), the complement of
`tfUniversal` = `tfFullyCanonicalSig | tfInnerBatchTxn`
(`include/xrpl/protocol/TxFlags.h:60-63`). Any other flag
bit is rejected by flag-mask preflight before
`T::preflight` (`Transactor.h:425-428`).
[FAKTA] Field numbers: `sfNFTokenID` UINT256 field 10,
`sfURI` VL field 5, `sfOwner` ACCOUNT field 2,
`sfNFTokenMinter` ACCOUNT field 9
(`include/xrpl/protocol/detail/sfields.macro:194,293,325,332`).
Constants: `maxTokenURILength` = 256
(`include/xrpl/protocol/Protocol.h:223`) and
`nft::flagMutable` = 0x0010
(`include/xrpl/protocol/nft.h:57`). The token ID encodes
flags in bytes 0-1 big-endian, transfer fee in bytes 2-3,
and the issuer account from byte 4
(`include/xrpl/protocol/nft.h:53-73,119-123`); preclaim
reads mutability and issuer from the ID itself, not from
ledger state (A3).

## A2. Preflight: owner and URI shape

[FAKTA] `preflight` (`NFTokenModify.cpp:34-47`) has two
checks, in order. First, if the optional `sfOwner` is
present and equals `sfAccount`, it returns `temMALFORMED`
(`NFTokenModify.cpp:37-38`): naming yourself as owner is
malformed, the field exists only to name a different
holder. An absent owner, or an owner different from the
sender, passes this check.
[FAKTA] Second, if `sfURI` is present its length must be
1..256 bytes: length 0 or above `maxTokenURILength`
returns `temMALFORMED` (`NFTokenModify.cpp:40-44`).
Length 1 and length 256 pass. An absent `sfURI` is valid
and means removal at apply time (A4), not a no-op error.
Otherwise preflight returns `tesSUCCESS`
(`NFTokenModify.cpp:46`). No other field-shape checks
exist in this transactor's preflight.

## A3. Preclaim: existence, mutability, issuer/minter

[FAKTA] `preclaim` (`NFTokenModify.cpp:49-75`) resolves
the holder as `sfOwner` when present, else `sfAccount`
(`NFTokenModify.cpp:52-54`), then checks in source order:
(1) `nft::findToken(view, owner, sfNFTokenID)` must find
the token in that holder's directory, else `tecNO_ENTRY`
(`NFTokenModify.cpp:56-57`); `findToken` locates the
holder's page and scans it for the ID, returning nothing
when the page or the entry is absent
(`NFTokenUtils.cpp:559-579`). A token held by someone
other than the resolved owner therefore fails here.
(2) The token must be mutable: if the ID's flag bits lack
`nft::flagMutable` (0x0010), `tecNO_PERMISSION`
(`NFTokenModify.cpp:59-61`), regardless of who sends.
Other flag bits alongside mutable do not matter.
(3) Sender authorization: the issuer is decoded from the
token ID (`NFTokenModify.cpp:64`). If the sender is the
issuer, no further check runs. Otherwise the issuer
account is read; a missing issuer account returns
`tecINTERNAL` (`NFTokenModify.cpp:67-69`), and the sender
must equal the issuer's `sfNFTokenMinter`, else
`tecNO_PERMISSION` (`NFTokenModify.cpp:70-71`) — an absent
minter field also fails, since it cannot equal the sender.
[FAKTA] Consequences: the holder alone cannot modify a
token they hold unless they are issuer or authorized
minter; conversely issuer/minter can modify a token held
by another account by naming that holder in `sfOwner`.
Success returns `tesSUCCESS` (`NFTokenModify.cpp:74`).

## A4. Apply: URI set or remove

[FAKTA] `doApply` (`NFTokenModify.cpp:77-85`) re-resolves
the holder the same way (`NFTokenModify.cpp:80-82`) and
delegates to `nft::changeTokenURI(view, owner, id,
optional sfURI)` (`NFTokenModify.cpp:84`).
[FAKTA] `changeTokenURI` (`NFTokenUtils.cpp:245-276`)
locates the holder's page (`NFTokenUtils.cpp:252`); a
missing page returns `tecINTERNAL`
(`NFTokenUtils.cpp:254-256`), as does the token not being
found in the page array (`NFTokenUtils.cpp:259-267`) —
both unreachable after a passing preclaim on the same
view, kept as internal guards. If a URI is supplied it is
written with `setFieldVL(sfURI, uri)`, replacing any
existing value or creating the field
(`NFTokenUtils.cpp:269-270`). If no URI is supplied and
the field is present it is made absent
(`NFTokenUtils.cpp:271-272`); if already absent nothing
changes. The page is updated and `tesSUCCESS` returned
(`NFTokenUtils.cpp:274-275`). No other token field,
owner count, or reserve changes in this path.

## A5. Result codes

[FAKTA] Codes used: `temMALFORMED` -299, `tesSUCCESS` 0,
`tecNO_PERMISSION` 139, `tecNO_ENTRY` 140, `tecINTERNAL`
144 (`include/xrpl/protocol/TER.h:87,244,305-306,310`),
plus `temDISABLED`/`temINVALID_FLAG` from the generic
preflight gate (`Transactor.h:419-428`). Malformed shape
(owner equals sender, URI length) is a tem-class preflight
rejection; existence, mutability, and authorization are
tec-class preclaim rejections; apply-time page/token
absence and a missing issuer account are `tecINTERNAL`.

## A6. Harness scope

[ANALISIS] `harness/model.py` is a synthetic stdlib model
of the branches above, labelled as not executing
postfiatd and not observing a ledger. Its 50 cases cover
format/gates/flags, every preflight branch and boundary
(URI 0/1/256/257), owner resolution, preclaim order
(existence before mutability before authorization),
issuer/minter/absent-minter/missing-issuer paths, apply
set/replace/remove/no-op/internal guards, token-ID
encoding, and numeric constants. INDEX.md maps each case
to its citation and expected result.
