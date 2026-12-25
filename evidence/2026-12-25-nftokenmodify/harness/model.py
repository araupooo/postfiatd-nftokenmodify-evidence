#!/usr/bin/env python3
"""Synthetic offline model of NFTokenModify branches at pinned
postfiatd 0085a1ff885d6a446369cf73a4430f75af22be55. Does not execute
postfiatd and does not observe a ledger."""
import hashlib, json, sys

PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"
TX_TYPE = 61  # transactions.macro:801-809
FIELDS = (("sfNFTokenID", True), ("sfOwner", False), ("sfURI", False))
TF_UNIVERSAL = 0xC0000000  # TxFlags.h:60-63 (tfFullyCanonicalSig|tfInnerBatchTxn)
MAX_URI = 256  # Protocol.h:223
FLAG_MUTABLE = 0x0010  # nft.h:57
TER = {"temMALFORMED": -299, "tesSUCCESS": 0, "tecNO_PERMISSION": 139,
       "tecNO_ENTRY": 140, "tecINTERNAL": 144}  # TER.h:87,244,305-306,310
SFIELD = {"sfNFTokenID": 10, "sfURI": 5, "sfOwner": 2, "sfNFTokenMinter": 9}

def preflight(dynamic=True, v11=True, flags=0, account="acct",
              owner=None, uri_len=None, trace=False):
    # Transactor.h:412-431 gate order, then NFTokenModify.cpp:28-47.
    if not dynamic:  # macro feature featureDynamicNFT, macro:803
        return "temDISABLED"
    if not v11:  # checkExtraFeatures cpp:28-32 featureNonFungibleTokensV1_1
        return "temDISABLED"
    if flags & ~TF_UNIVERSAL:  # default mask Transactor.cpp:303-306
        return "temINVALID_FLAG"
    if owner is not None and owner == account:  # cpp:37-38
        return ("owner_eq_account", "temMALFORMED") if trace else "temMALFORMED"
    if uri_len is not None and (uri_len == 0 or uri_len > MAX_URI):  # cpp:40-44
        return ("uri_len", "temMALFORMED") if trace else "temMALFORMED"
    return "tesSUCCESS"  # cpp:46

def resolve_owner(account, owner):
    # cpp:53-54 and cpp:81-82: sfOwner if present else sfAccount.
    return owner if owner is not None else account

def preclaim(account="issuer", owner=None, token_found=True,
             token_owner=None, flags=FLAG_MUTABLE, issuer="issuer",
             issuer_exists=True, minter=None, trace=False):
    # NFTokenModify.cpp:49-75, checks in source order.
    resolved = resolve_owner(account, owner)
    found = token_found and (token_owner is None or token_owner == resolved)
    if not found:  # cpp:56-57 findToken(view, owner, id)
        return ("find_token", "tecNO_ENTRY") if trace else "tecNO_ENTRY"
    if not (flags & FLAG_MUTABLE):  # cpp:60-61
        return ("mutable", "tecNO_PERMISSION") if trace else "tecNO_PERMISSION"
    if issuer != account:  # cpp:64-72
        if not issuer_exists:
            return "tecINTERNAL"  # cpp:67-69
        if minter != account:  # cpp:70-71 (absent minter != account)
            return "tecNO_PERMISSION"
    return "tesSUCCESS"  # cpp:74

def change_uri(page_tokens, token="tok", uri="new", page_exists=True):
    # NFTokenUtils.cpp:245-276 changeTokenURI.
    if not page_exists:
        return ("tecINTERNAL", page_tokens)  # utils:252-256
    tokens = [dict(t) for t in page_tokens]
    for t in tokens:  # utils:259-267 locate in page array
        if t["id"] == token:
            if uri is not None:
                t["uri"] = uri  # utils:269-270 setFieldVL
            elif "uri" in t:
                del t["uri"]  # utils:271-272 makeFieldAbsent
            return ("tesSUCCESS", tokens)  # utils:274-275 update+success
    return ("tecINTERNAL", page_tokens)  # utils:266-267

def doapply(account="issuer", owner=None, page_tokens=(), token="tok",
            uri="new", page_exists=True, pages=None):
    # NFTokenModify.cpp:77-85: resolve owner, delegate to changeTokenURI.
    resolved = resolve_owner(account, owner)
    if pages is not None:
        if resolved not in pages:
            return ("tecINTERNAL", resolved)
        return (change_uri(pages[resolved], token, uri)[0], resolved)
    return change_uri(list(page_tokens), token, uri, page_exists)[0]

def token_id(flags=FLAG_MUTABLE, fee=0, issuer=b"\x11"*20):
    # nft.h:53-73,119-123: flags bytes 0-1 BE, fee 2-3, issuer from byte 4.
    return flags.to_bytes(2, "big") + fee.to_bytes(2, "big") + issuer + b"\x00"*8

def get_flags(tid):
    return int.from_bytes(tid[0:2], "big")  # nft.h:59-65

def get_issuer(tid):
    return tid[4:24]  # nft.h:119-123

CASES = []
def case(name, got, want):
    CASES.append((name, got, want))

case("tx_format_type61_delegatable_fields",
     (TX_TYPE, FIELDS),
     (61, (("sfNFTokenID", True), ("sfOwner", False), ("sfURI", False))))
case("feature_dynamicnft_off_disabled", preflight(dynamic=False), "temDISABLED")
case("feature_v11_off_extra_disabled", preflight(v11=False), "temDISABLED")
case("both_features_on_preflight_ok", preflight(), "tesSUCCESS")
case("flags_universal_only_default_mask",
     (preflight(flags=0x80000000), preflight(flags=0x40000000),
      preflight(flags=TF_UNIVERSAL)),
     ("tesSUCCESS",) * 3)
case("flags_nonuniversal_invalid",
     (preflight(flags=1), preflight(flags=0x00010000)),
     ("temINVALID_FLAG",) * 2)
case("preflight_owner_equals_account_malformed",
     preflight(owner="acct"), "temMALFORMED")
case("preflight_owner_absent_ok", preflight(owner=None), "tesSUCCESS")
case("preflight_owner_other_ok", preflight(owner="holder"), "tesSUCCESS")
case("preflight_uri_absent_ok_removal", preflight(uri_len=None), "tesSUCCESS")
case("preflight_uri_len1_ok", preflight(uri_len=1), "tesSUCCESS")
case("preflight_uri_len256_ok", preflight(uri_len=256), "tesSUCCESS")
case("preflight_uri_len0_malformed", preflight(uri_len=0), "temMALFORMED")
case("preflight_uri_len257_malformed", preflight(uri_len=257), "temMALFORMED")
case("preflight_uri_huge_malformed", preflight(uri_len=100000), "temMALFORMED")
case("preflight_owner_eq_precedes_uri_check",
     preflight(owner="acct", uri_len=0, trace=True),
     ("owner_eq_account", "temMALFORMED"))
case("preclaim_token_not_found_no_entry",
     preclaim(token_found=False), "tecNO_ENTRY")
case("preclaim_token_other_owner_no_entry",
     preclaim(owner="holder", token_owner="someone_else"), "tecNO_ENTRY")
case("preclaim_owner_absent_defaults_account",
     preclaim(account="issuer", owner=None, token_owner="issuer"),
     "tesSUCCESS")
case("preclaim_owner_present_used",
     preclaim(account="issuer", owner="holder", token_owner="holder"),
     "tesSUCCESS")
case("preclaim_immutable_no_permission", preclaim(flags=0), "tecNO_PERMISSION")
case("preclaim_mutable_with_other_flags_ok",
     preclaim(flags=FLAG_MUTABLE | 0x0001 | 0x0008), "tesSUCCESS")
case("preclaim_flags_only_mutable_ok",
     preclaim(flags=FLAG_MUTABLE), "tesSUCCESS")
case("preclaim_nonmutable_flags_no_permission",
     preclaim(flags=0x0001 | 0x0002 | 0x0004 | 0x0008), "tecNO_PERMISSION")
case("preclaim_issuer_is_account_no_minter_lookup",
     preclaim(account="issuer", issuer="issuer", issuer_exists=False,
              minter=None), "tesSUCCESS")
case("preclaim_minter_is_account_ok",
     preclaim(account="minter", issuer="issuer", minter="minter"),
     "tesSUCCESS")
case("preclaim_minter_other_no_permission",
     preclaim(account="stranger", issuer="issuer", minter="minter"),
     "tecNO_PERMISSION")
case("preclaim_minter_absent_no_permission",
     preclaim(account="stranger", issuer="issuer", minter=None),
     "tecNO_PERMISSION")
case("preclaim_issuer_account_missing_internal",
     preclaim(account="minter", issuer="issuer", issuer_exists=False,
              minter="minter"), "tecINTERNAL")
case("preclaim_notfound_precedes_mutable",
     preclaim(token_found=False, flags=0, trace=True),
     ("find_token", "tecNO_ENTRY"))
case("preclaim_immutable_precedes_issuer_auth",
     preclaim(account="stranger", flags=0, issuer="issuer", minter=None,
              trace=True), ("mutable", "tecNO_PERMISSION"))
case("preclaim_owner_not_sender_issuer_ok",
     preclaim(account="issuer", owner="holder", token_owner="holder",
              issuer="issuer"), "tesSUCCESS")
case("preclaim_owner_not_sender_minter_ok",
     preclaim(account="minter", owner="holder", token_owner="holder",
              issuer="issuer", minter="minter"), "tesSUCCESS")
case("preclaim_holder_self_not_issuer_no_permission",
     preclaim(account="holder", owner=None, token_owner="holder",
              issuer="issuer", minter=None), "tecNO_PERMISSION")
case("doapply_set_uri_replaces",
     change_uri([{"id": "tok", "uri": "old"}], uri="new"),
     ("tesSUCCESS", [{"id": "tok", "uri": "new"}]))
case("doapply_set_uri_when_field_absent",
     change_uri([{"id": "tok"}], uri="new"),
     ("tesSUCCESS", [{"id": "tok", "uri": "new"}]))
case("doapply_remove_uri_when_absent_in_tx",
     change_uri([{"id": "tok", "uri": "old"}], uri=None),
     ("tesSUCCESS", [{"id": "tok"}]))
case("doapply_remove_uri_already_absent_noop",
     change_uri([{"id": "tok"}], uri=None),
     ("tesSUCCESS", [{"id": "tok"}]))
case("doapply_page_missing_internal",
     doapply(page_exists=False), "tecINTERNAL")
case("doapply_token_not_in_page_internal",
     doapply(page_tokens=[{"id": "other", "uri": "x"}]), "tecINTERNAL")
case("doapply_owner_resolution_present",
     doapply(account="issuer", owner="holder",
             pages={"holder": [{"id": "tok", "uri": "old"}]}),
     ("tesSUCCESS", "holder"))
case("doapply_owner_resolution_absent",
     doapply(account="issuer", owner=None,
             pages={"issuer": [{"id": "tok", "uri": "old"}]}),
     ("tesSUCCESS", "issuer"))
case("doapply_preserves_other_tokens",
     change_uri([{"id": "a", "uri": "keep"}, {"id": "tok", "uri": "old"}],
                uri="new"),
     ("tesSUCCESS", [{"id": "a", "uri": "keep"}, {"id": "tok", "uri": "new"}]))
case("token_id_flags_big_endian_mutable",
     (get_flags(token_id(flags=0x0010)), get_flags(token_id(flags=0x1000))),
     (0x0010, 0x1000))
case("token_id_issuer_offset4",
     get_issuer(token_id(issuer=b"\x22"*20)), b"\x22"*20)
case("result_codes_numeric", TER,
     {"temMALFORMED": -299, "tesSUCCESS": 0, "tecNO_PERMISSION": 139,
      "tecNO_ENTRY": 140, "tecINTERNAL": 144})
case("field_numbers", SFIELD,
     {"sfNFTokenID": 10, "sfURI": 5, "sfOwner": 2, "sfNFTokenMinter": 9})
case("max_uri_and_mutable_constants", (MAX_URI, FLAG_MUTABLE), (256, 0x0010))
case("end_to_end_issuer_modify_success",
     (preflight(owner="holder", uri_len=10),
      preclaim(account="issuer", owner="holder", token_owner="holder"),
      doapply(account="issuer", owner="holder",
              page_tokens=[{"id": "tok", "uri": "old"}], uri="new")),
     ("tesSUCCESS",) * 3)
case("end_to_end_minter_remove_uri_success",
     (preflight(owner="holder", uri_len=None),
      preclaim(account="minter", owner="holder", token_owner="holder",
               issuer="issuer", minter="minter"),
      change_uri([{"id": "tok", "uri": "old"}], uri=None)),
     ("tesSUCCESS", "tesSUCCESS", ("tesSUCCESS", [{"id": "tok"}])))

def main():
    results = [{"case": n, "detail": "ok" if g == w else
                f"got {g!r} want {w!r}", "pass": g == w}
               for n, g, w in CASES]
    passed = sum(r["pass"] for r in results)
    digest = hashlib.sha256(json.dumps(
        results, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    out = {"pin": PIN, "passed": passed, "total": len(results),
           "overall_pass": passed == len(results), "digest": digest,
           "cases": results}
    json.dump(out, sys.stdout, indent=2, sort_keys=True)
    print()
    print(f"HARNESS {'PASS' if out['overall_pass'] else 'FAIL'}: "
          f"{passed}/{len(results)} cases passed", file=sys.stderr)
    print(f"digest: {digest}", file=sys.stderr)
    return 0 if out["overall_pass"] else 1

if __name__ == "__main__":
    sys.exit(main())
