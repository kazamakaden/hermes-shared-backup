# Cisco switch config blocks for PT labs (2960 / IOS 15)

Written into `RUNNINGCONFIG` as `show running-config` text, or pasted into the CLI. Covers the
redundancy/guard worksheet set: STP roles, LACP EtherChannel, loop guard, BPDU guard, speed/duplex mismatch.

## Topology this assumes

SW1 and SW2 joined by Fa0/1 + Fa0/2 (the bundle pair), each with Fa0/3 (and Fa0/4) going to a PC,
all in VLAN 1, nothing hard-coded on speed/duplex. Change port names to the decoded topology — the
blocks are otherwise unchanged.

## STP stage (before bundling — the screenshot that shows port roles)

SW1 (root):
```
spanning-tree mode pvst
spanning-tree extend system-id
spanning-tree vlan 1 priority 4096
spanning-tree loopguard default
interface FastEthernet0/1
 switchport mode trunk
interface FastEthernet0/2
 switchport mode trunk
```

SW2 (default priority 32768) — same minus the priority line.

Expected on SW2 `show spanning-tree`: Fa0/1 `Root FWD`, Fa0/2 `Altn BLK`, Fa0/3 `Desg FWD`.
Why: equal path cost, so the tie breaks on lowest sender Port ID (SW1 Fa0/1), leaving the SW1 Fa0/2–SW2 Fa0/2
segment with SW2's port as the blocked alternate.

Use `pvst`, not `rapid-pvst`, when the worksheet's answer key shows `FWD`/`BLK` — RSTP prints `Discarding`.

## LACP stage (after bundling)

Both sides, same `mode active`:
```
interface range FastEthernet0/1 - 2
 switchport mode trunk
 channel-group 1 mode active
interface Port-channel1
 switchport mode trunk
```

Expected `show etherchannel summary`: `1  Po1(SU)  LACP  Fa0/1(P) Fa0/2(P)`.
Two `passive` ends never send LACPDU → `Po1(SD)` and members stay `(I)` stand-alone. `active`+`passive` works.

## Guards

```
spanning-tree loopguard default                  ! switch-to-switch / non-designated ports
interface FastEthernet0/3
 switchport mode access
 spanning-tree portfast
 spanning-tree bpduguard enable                 ! edge ports that must never see a BPDU
errdisable recovery interval 30                  ! only if the lab wants auto-recovery
```

Loop guard: port up but BPDUs stop (unidirectional link, one-way fiber, dead switch) → port goes
`loop-inconsistent` instead of forwarding into a loop. BPDU guard: BPDU arrives on a PortFast port →
`err-disabled` immediately, fix with `shutdown` / `no shutdown`.

**Packet Tracer cannot simulate a unidirectional link**, so the loop-guard state cannot be photographed.
Write the principle into the answer; test the state on real hardware.

## Speed/duplex mismatch (the "will the bundle form" question)

```
interface FastEthernet0/1
 speed 100
 duplex full
interface FastEthernet0/2
 speed 10
 duplex half
! then bounce both: shutdown / no shutdown
```

The odd port drops out of the bundle (`suspended (s)` or stand-alone `(I)`), Po1 comes up on one member, no
bandwidth gain and no redundancy. Check with `show interfaces status`, `show interfaces Fa0/2`
(late collision, FCS, runts), `show interfaces Fa0/2 capabilities`, `show etherchannel summary`.
Fix: hard-code identical `speed`/`duplex` on every member **on both switches**, bounce the ports, re-check
that all members are `(P)`.

## Config-writing rules that survive PT's parser

- One `<LINE>` per line, exactly as `show running-config` prints it, `!` separators included.
- Sub-mode lines keep one leading space (` switchport mode trunk`).
- Put `interface Port-channel1` before its member interfaces — cosmetic, but it matches real output and
  makes the file easier to eyeball.
- Delete experiment leftovers (`spanning-tree cost 10`, `channel-group` on a PC port) instead of building on them.
