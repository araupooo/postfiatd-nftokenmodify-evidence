# Claim index — NFTokenModify

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`.
Paths: transactors `src/xrpld/app/tx/detail/`, protocol
`include/xrpl/protocol/`. NFTokenModify.cpp/.h and
Transactor.h are transactor-detail files unless pathed.

| Claim | Citation; harness case | Expected | Status |
|---|---|---|---|
| ttNFTOKEN_MODIFY=61 delegatable, NFTokenID required, Owner/URI optional (A1) | transactions.macro:801-809; tx_format_type61_delegatable_fields | format | verified |
| featureDynamicNFT off (A1) | transactions.macro:803; Transactor.h:419-420; feature_dynamicnft_off_disabled | temDISABLED | verified |
| featureNonFungibleTokensV1_1 off extra check (A1) | NFTokenModify.cpp:28-32; Transactor.h:422-423; feature_v11_off_extra_disabled | temDISABLED | verified |
| Both features on (A1) | NFTokenModify.cpp:28-32,46; both_features_on_preflight_ok | tesSUCCESS | verified |
| Universal flags pass default mask (A1) | Transactor.cpp:303-306; TxFlags.h:60-63; flags_universal_only_default_mask | tesSUCCESS | verified |
| Non-universal flag bit (A1) | Transactor.h:425-428; TxFlags.h:60-63; flags_nonuniversal_invalid | temINVALID_FLAG | verified |
| Owner equals sender (A2) | NFTokenModify.cpp:37-38; preflight_owner_equals_account_malformed | temMALFORMED | verified |
| Owner absent (A2) | NFTokenModify.cpp:37-38; preflight_owner_absent_ok | tesSUCCESS | verified |
| Owner is other holder (A2) | NFTokenModify.cpp:37-38; preflight_owner_other_ok | tesSUCCESS | verified |
| URI absent means removal (A2/A4) | NFTokenModify.cpp:40-46,84; preflight_uri_absent_ok_removal | tesSUCCESS | verified |
| URI length 1 (A2) | NFTokenModify.cpp:40-44; preflight_uri_len1_ok | tesSUCCESS | verified |
| URI length 256 boundary (A2) | NFTokenModify.cpp:42; Protocol.h:223; preflight_uri_len256_ok | tesSUCCESS | verified |
| URI length 0 (A2) | NFTokenModify.cpp:42-43; preflight_uri_len0_malformed | temMALFORMED | verified |
| URI length 257 (A2) | NFTokenModify.cpp:42-43; Protocol.h:223; preflight_uri_len257_malformed | temMALFORMED | verified |
| URI length huge (A2) | NFTokenModify.cpp:42-43; preflight_uri_huge_malformed | temMALFORMED | verified |
| Owner check precedes URI check (A2) | NFTokenModify.cpp:37-44; preflight_owner_eq_precedes_uri_check | temMALFORMED | verified |
| Token not found (A3) | NFTokenModify.cpp:56-57; NFTokenUtils.cpp:559-579; preclaim_token_not_found_no_entry | tecNO_ENTRY | verified |
| Token held by other than resolved owner (A3) | NFTokenModify.cpp:53-57; preclaim_token_other_owner_no_entry | tecNO_ENTRY | verified |
| Owner absent defaults to sender (A3) | NFTokenModify.cpp:53-54; preclaim_owner_absent_defaults_account | tesSUCCESS | verified |
| Owner present is used (A3) | NFTokenModify.cpp:53-56; preclaim_owner_present_used | tesSUCCESS | verified |
| Immutable token (A3) | NFTokenModify.cpp:60-61; nft.h:57; preclaim_immutable_no_permission | tecNO_PERMISSION | verified |
| Mutable plus other flags (A3) | NFTokenModify.cpp:60-61; preclaim_mutable_with_other_flags_ok | tesSUCCESS | verified |
| Only mutable flag (A3) | NFTokenModify.cpp:60-61; preclaim_flags_only_mutable_ok | tesSUCCESS | verified |
| All non-mutable flags, no mutable (A3) | NFTokenModify.cpp:60-61; nft.h:53-57; preclaim_nonmutable_flags_no_permission | tecNO_PERMISSION | verified |
| Issuer sender skips minter lookup (A3) | NFTokenModify.cpp:64-72; preclaim_issuer_is_account_no_minter_lookup | tesSUCCESS | verified |
| Authorized minter sender (A3) | NFTokenModify.cpp:70-71; preclaim_minter_is_account_ok | tesSUCCESS | verified |
| Minter is someone else (A3) | NFTokenModify.cpp:70-71; preclaim_minter_other_no_permission | tecNO_PERMISSION | verified |
| No minter set (A3) | NFTokenModify.cpp:70-71; preclaim_minter_absent_no_permission | tecNO_PERMISSION | verified |
| Issuer account missing (A3) | NFTokenModify.cpp:67-69; preclaim_issuer_account_missing_internal | tecINTERNAL | verified |
| Existence precedes mutability (A3) | NFTokenModify.cpp:56-61; preclaim_notfound_precedes_mutable | tecNO_ENTRY | verified |
| Mutability precedes authorization (A3) | NFTokenModify.cpp:60-71; preclaim_immutable_precedes_issuer_auth | tecNO_PERMISSION | verified |
| Issuer modifies other's token via Owner (A3) | NFTokenModify.cpp:53-64; preclaim_owner_not_sender_issuer_ok | tesSUCCESS | verified |
| Minter modifies other's token via Owner (A3) | NFTokenModify.cpp:53-71; preclaim_owner_not_sender_minter_ok | tesSUCCESS | verified |
| Holder self, not issuer/minter (A3) | NFTokenModify.cpp:64-71; preclaim_holder_self_not_issuer_no_permission | tecNO_PERMISSION | verified |
| Apply replaces URI (A4) | NFTokenUtils.cpp:269-275; doapply_set_uri_replaces | tesSUCCESS | verified |
| Apply sets URI when field absent (A4) | NFTokenUtils.cpp:269-270; doapply_set_uri_when_field_absent | tesSUCCESS | verified |
| Apply removes URI when tx URI absent (A4) | NFTokenModify.cpp:84; NFTokenUtils.cpp:271-272; doapply_remove_uri_when_absent_in_tx | tesSUCCESS | verified |
| Apply remove already-absent URI no-op (A4) | NFTokenUtils.cpp:271-275; doapply_remove_uri_already_absent_noop | tesSUCCESS | verified |
| Apply page missing guard (A4) | NFTokenUtils.cpp:252-256; doapply_page_missing_internal | tecINTERNAL | verified |
| Apply token not in page guard (A4) | NFTokenUtils.cpp:259-267; doapply_token_not_in_page_internal | tecINTERNAL | verified |
| Apply owner resolution present (A4) | NFTokenModify.cpp:80-84; doapply_owner_resolution_present | tesSUCCESS | verified |
| Apply owner resolution absent (A4) | NFTokenModify.cpp:80-84; doapply_owner_resolution_absent | tesSUCCESS | verified |
| Apply preserves other tokens (A4) | NFTokenUtils.cpp:259-275; doapply_preserves_other_tokens | tesSUCCESS | verified |
| Token ID flags big-endian (A1/A3) | nft.h:53-65; token_id_flags_big_endian_mutable | 0x0010 | verified |
| Token ID issuer at byte 4 (A1/A3) | nft.h:119-123; token_id_issuer_offset4 | issuer | verified |
| Result code numbers (A5) | TER.h:87,244,305-306,310; result_codes_numeric | codes | verified |
| Field numbers (A1) | sfields.macro:194,293,325,332; field_numbers | fields | verified |
| maxTokenURILength and flagMutable values (A1) | Protocol.h:223; nft.h:57; max_uri_and_mutable_constants | 256/0x0010 | verified |
| End-to-end issuer modify (A2-A4) | NFTokenModify.cpp:34-85; end_to_end_issuer_modify_success | tesSUCCESS | verified |
| End-to-end minter URI removal (A2-A4) | NFTokenModify.cpp:34-85; NFTokenUtils.cpp:271-275; end_to_end_minter_remove_uri_success | tesSUCCESS | verified |
