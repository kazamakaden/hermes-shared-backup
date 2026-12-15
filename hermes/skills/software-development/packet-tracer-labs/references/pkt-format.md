# .pkt / .pka container: decode, edit, re-encode

## The four stages (from the file format notes)

Encoding runs: zlib compress (with a 4-byte big-endian uncompressed length prefix) → XOR each byte with
`(length - i) & 0xff` → Twofish-EAX encrypt with key `0x89`×16 and IV `0x10`×16 → reverse + XOR
`out[length-1-i] = in[i] ^ ((length - i*length) & 0xff)`.
Decoding inverts it. EAX (CMAC+CTR) is pure Python in the codec; only Twofish is native, so a C compiler
is the sole build dependency.

## Working commands (sandbox)

```bash
git clone --depth 1 https://github.com/jeamxn/cisco-pka-to-xml.git /tmp/pka2x
cd /tmp/pka2x && python3 build_libtwofish.py          # emits pka2xml/libtwofish.so
mkdir -p /opt/pka && cp pka2xml/libtwofish.so /opt/pka/
LIBTWOFISH=/opt/pka/libtwofish.so python3 -m pka2xml decode in.pkt out.xml
LIBTWOFISH=/opt/pka/libtwofish.so python3 -m pka2xml encode out.xml rebuilt.pkt
```

The `/opt/pka` copy is not cosmetic: loading the `.so` straight from `/tmp` fails with
`failed to map segment from shared object` when that mount is no-exec.

`decrypt_pka` raises `PkaError` when the EAX tag does not verify — that means the file is not a PT 6.0+
container (or is truncated), not that the tool is wrong.

## Verification that is possible without Packet Tracer

```python
import sys; sys.path.insert(0, '/tmp/pka2x')
from pka2xml import encrypt_pka, decrypt_pka
xml_bytes = build()                       # your edited XML
data = encrypt_pka(xml_bytes); open(out, 'wb').write(data)
assert decrypt_pka(open(out, 'rb').read()) == xml_bytes   # roundtrip identical
```

Report it as "structure roundtrip-verified", never as "tested in Packet Tracer".

## XML node map (PT 8/9)

- `<PACKETTRACER5><VERSION>` — e.g. `9.0.1.0858`.
- `<NETWORK><DEVICES><DEVICE>` — one per device. `DEVICE` has `ENGINE` and `WORKSPACE`.
- `ENGINE/TYPE` — `model="2960-24TT"` / `"PC-PT"`, text is the class (Switch/Pc/Router).
- `ENGINE/NAME` — workspace label. `ENGINE/SYS_NAME` — hostname. `ENGINE/SAVE_REF_ID` — `save-ref-id:` + 20 digits,
  the key every `LINK` uses. `SERIALNUMBER`, `BUILD_IN_ADDR` (chassis MAC).
- `ENGINE/MODULE/SLOT/MODULE/PORT` — one per interface, with `MACADDRESS`, `BIA`, `TYPE`, `SPEED`,
  `FULLDUPLEX`. 26 ports for a 2960-24TT (Fa0/1-24, Gi0/1-2).
- `ENGINE/RUNNINGCONFIG/LINE` — the live config, one `<LINE>` per line of `show running-config`,
  sub-mode lines keep their leading space. `ENGINE/STARTUPCONFIG` is empty in ordinary saves.
- `WORKSPACE/LOGICAL` — `X`, `Y`, `DEVCLUSTERID`, `MEM_ADDR`, `DEV_ADDR`. `WORKSPACE/PHYSICAL` +
  `PHYSICAL_CPUR` hold rack UUID paths.
- `<NETWORK><LINKS><LINK><CABLE>` — `FROM` (save-ref-id) / `PORT` / `TO` / `PORT`, plus `LENGTH`,
  `FROM_DEVICE_MEM_ADDR` etc. Switch ports are named `FastEthernet0/1`; PC NICs `FastEthernet0`.
- `<COMMAND_LOGS><LOG_ENTRY>` — hex of `timestamp \0 device \0 prompt \0 command \0 raw`.
  `bytes.fromhex(e.text)` and split on `\x00`.
- `<SCRIPT_MODULE>` / `<CEPS>` / `<SCENARIOSET>` are extension scaffolding — leave alone.

## Adding a switch (byte-exact string surgery — not yet confirmed to open in PT)

Status: this produces a structurally consistent file that roundtrip-encodes cleanly, but no live Packet
Tracer has opened one yet. Treat it as an attempt, and see the fallback at the end of this section.

Edit the decoded XML **as text**, never by re-serializing the tree: Packet Tracer is strict about the
original bytes (`<X></X>` vs `<X />`, the absent XML declaration, LF endings). Splice whole blocks:

1. `sw2_block` = the `<DEVICE>…</DEVICE>` slice that contains `model="2960-24TT"`.
   `sw1_block` = copy of it, then string-replace in this order:
   `Switch0`→`SW1` (the `<NAME translate="true">` label), `<SYS_NAME>SW2</SYS_NAME>`→`SW1`,
   the `save-ref-id:` + 20 fresh digits, `SERIALNUMBER`, `BUILD_IN_ADDR`, port `MACADDRESS`/`BIA`
   (bump the last hex octet, e.g. `0010.1199.DC..` → `0010.1199.E1..`), `LOGICAL/X` (shift left, e.g. 624→330),
   a fresh `MEM_ADDR`/`DEV_ADDR`, and the physical-node UUID inside `WORKSPACE/PHYSICAL`.
   Leave `LOGICAL/DEVCLUSTERID` at the existing cluster (`1-1`) — a made-up cluster id is not a cluster.
2. Insert `sw1_block` right after `<DEVICES>` in the text; replace the block's `<RUNNINGCONFIG>` body with
   `\n<indent>  <LINE>…</LINE>` lines, matching the original indentation exactly.
3. Physical workspace is a `NODE` tree: Intercity → Home City → Corporate Office → Main Wiring Closet →
   Rack, with device nodes (type 6) under `Rack`. Copy the switch's `NODE` block, give it a fresh
   `UUID_STR`, a free `X` (4 → 8), insert it right after the original node's `</NODE>`, then set the clone's
   `WORKSPACE/PHYSICAL` to `HOMERACK,<new uuid>` and `PHYSICAL_CPUR` to `X`, `X_PN`, `PARENT_PATH`=HOMERACK,
   `CONTAINER_ID`=<parent container uuid, the same Rack uuid the original used>, `ORIGINAL_DEVICE_UUID`=new.
   Every device uuid appears exactly twice in the file (node `UUID_STR` + device `PHYSICAL`); keep that.
4. Rewire `LINKS` by text: inside each `<LINK>` block the two `<PORT>` children are FROM-port then TO-port
   (`ElementTree.findtext('PORT')` returns only the first — a verification trap). Append new `<LINK>` blocks
   before `</LINKS>`.

**Verified fallback when the user reports it still will not open:** stop fabricating devices. Ask the user
to drop the extra device in Packet Tracer and save, then edit only `RUNNINGCONFIG` and `LINKS` in the file
Packet Tracer itself wrote, and keep shipping the paste-ready `configure terminal` text so they are never
blocked.

## Files that must stay consistent

`ENGINE/NAME`, `SYS_NAME`, the `hostname` line in `RUNNINGCONFIG`, and the `WORKSPACE/LOGICAL` position.
Mismatched names are the most visible defect in a delivered lab: the label says one thing, the prompt another.
