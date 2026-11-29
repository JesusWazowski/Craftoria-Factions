# Craftoria - 1.21

LambDynamicLights defaults to off to reduce client performance overhead. Players can enable it in the mod settings.

## PneumaticCraft drone initialization compatibility

`mods/craftoria-drone-compat-1.0.0.jar` fixes an initialization incompatibility
between PneumaticCraft 8.2.23 and AStages 2.5.3. AStages can query a drone fake
player's position during its superclass constructor, before PneumaticCraft has
assigned its drone reference. This crashed an Amadron Delivery Drone on its first
tick. While the reference is null, the compatibility mod returns the normal
entity position through the superclass; initialized drones retain their original
position logic. AStages restrictions and world entities are preserved.

The resource-only NeoForge coremod is pinned to PneumaticCraft 8.2.23 and checks
the exact method shape before applying. Reaudit when updating PneumaticCraft.
Build with `python automation/drone-compat/build.py`, then refresh packwiz.
Offline verification uses `python automation/drone-compat/verify.py <prism_root>
<minecraft_instance> --java-bin <java_bin>`; it reproduces the original exception
with the native constructor and checks the transformed initialization and normal
position behavior against API fixtures, without launching Minecraft.

## Elytra flight cancellation

Sneak while gliding to cancel elytra flight. Holding sneak continues to cancel
gliding; release it before starting another glide. This does not reset fall
distance or protect the player from landing damage.

`kubejs/server_scripts/elytra_cancel.js` stops Minecraft's gliding state on the
server, regardless of the item or effect providing it. This covers chest-slot
elytra, Elytra Slot/Curios equipment, and effects using the same standard
fall-flying state. It does not change equipment, durability, attributes, or
effects, and does not cancel creative flight, hovering, or jetpacks. Providers
with a separate flight implementation or that force gliding back on may need
their own integration.

This replaces the proposed Elytra Toggle datapack, whose functions only handle
vanilla chest-slot elytra by temporarily modifying durability. Do not also install
that datapack. Packwiz distributes the script; it loads on server/world start
or `/reload`, including existing worlds. No datapack enable command is needed.
After updating **Craftoria Factions Test**, check chest-slot and Curios-slot
elytra, any other gliding providers, resuming flight after releasing sneak, and
normal sneaking/creative flight. These connected-client checks remain pending.

## Pylons spawn-area compatibility

Expulsion Pylons may operate near world spawn. Pylons 5.4.2 otherwise rejects
any pylon whose operating area intersects the spawn exclusion area, using the
larger of its configured radius and the world's `spawnRadius` gamerule. Setting
`expulsionWorldSpawnRadius` to zero does not disable this: its valid range is
1–512. The pack keeps a valid value of 1 and supplies
`mods/craftoria-pylons-compat-1.0.0.jar` to bypass only that intersection veto.
The spawn gamerule, allowed dimensions, owner/team/player filters, redstone
controls, and expulsion range are preserved. Apply on the next startup sync.

The compatibility mod is pinned to Pylons 5.4.2 and Minecraft 1.21.1. Build it
with `python automation/pylons-compat/build.py`, then refresh packwiz. Its source
and offline bytecode verification are in `automation/pylons-compat/`. Reaudit
before updating Pylons. Connected-client verification near spawn remains pending.

Infusion Pylons and Potion Filters are craftable again. Upstream Craftoria
commit `c598f898c` disabled infusion because many mod effects are not designed
for infinite duration. This pack uses an explicit vanilla-effect allowlist:
Speed, Haste, Strength, Jump Boost, Regeneration, Resistance, Fire Resistance,
Water Breathing, Invisibility, Night Vision, Slow Falling, and Glowing.
Modded effects, instant effects, Absorption, Health Boost, Saturation, and every
other effect outside this list remain excluded. The potency cap is the upstream
default of IV (`infusionMaximumPotency = 3`), as requested; automatic chunkloading
remains off. Filters still require one hour of collected effect duration.

## Faction content design handoff

[FACTION_CONTENT_DESIGN.md](FACTION_CONTENT_DESIGN.md) records the faction
identities, content-sorting principles, current exceptions, and assignment
snapshot for further gameplay research. It covers content beyond crafting
recipes and provides distinctions for later quest classification without
specifying a milestone system. Implementation and operating details remain below.

## AdachiRei-nui recipe compatibility

`kubejs/server_scripts/Mods/AdachiReiNui/Recipes.js` restores the four crafting
recipes from AdachiRei-nui NeoForge v1.1.5 on Minecraft 1.21.1 without editing
the mod JAR. Its bundled recipes use the obsolete `recipes/` directory and
`result.item` format. The script preserves the original shaped patterns,
ingredients, recipe IDs, and yields: one of each stuffed Rei variant, or eight
Adachi Rei's blocks from one Stuffed Adachi Rei surrounded by eight white wool.

These are temporary fixes. On every AdachiRei-nui version change, check and
validate all four native recipes; remove each workaround once its native recipe
works, and delete the script when all four are fixed. Version changes alone do
not prove the recipes are repaired. Reload server data with `/reload` or restart
to apply the script. Verify all four recipes in **Craftoria Factions Test**.

## Recipes from local additions

The 2026-10-17 static audit against the locally available `upstream/main`
(`d9b70f8c6`) covers 439 recipe JSON files in added mods and OpenLoader packs,
including disabled/overridden recipes. Source versions, recipe types, and
ingredient references are recorded in `automation/additional-recipes-audit.json`.
Packwiz-managed mod archives were checked against their pinned download hashes.

`kubejs/server_scripts/Mods/ImmersiveAircraft/Unification.js` explicitly converts
Create iron, copper, and brass sheets to `#c:plates/iron`, `#c:plates/copper`, and
`#c:plates/brass` in aircraft recipe namespaces. This covers ten recipes in the
Create Immersive Aircrafts datapack, retaining their patterns and yields. The
existing Almost Unified priorities select Modern Industrialization iron/copper
plates and Create brass sheets, while accepting other items in those tags.

Big Cannons (151 recipes) and Radars (18) already use common plate/metal tags.
Big Cannons bronze/steel crafting and Create processing outputs are covered by
the existing Almost Unified material rules. Its cast iron, nethersteel, cannon
parts, assembly intermediates, and molten fluids remain distinct. The Man of
Many Planes datapack, Compact Machines pack, CC:Tweaked, FramedBlocksPlus, and
Plushie Buddies introduce no additional plate substitutions; their shared
materials use the existing global rules. The AdachiRei-nui repair is documented
above. Source inspection does not confirm the final runtime recipe registry.

MFFS's steel compound and smelting recipes and Big Cannons' standalone steel
and bronze mixing recipes are disabled to preserve shared alloy progression.
Big Cannons' Nethersteel recipe requires steel and netherite scrap because the
cast iron alternative is disabled. Casting and recycling existing metal remain
available. CBC Advanced Technologies has no standalone alloy recipe in its
pinned release.

After installing in **Craftoria Factions Test**, check the aircraft propeller,
hull reinforcement, eco engine, cannon mount, radar dish, and bronze/steel
processing recipes with the preferred materials. Inspect KubeJS/Almost Unified
logs for reload errors. No Minecraft instance was launched for this audit.

# Setup
Follow the instructions below to get your workspace setup:

## CurseForge App (Windows / Mac)
1. Download the [CurseForge App](https://curseforge.overwolf.com/) and [Git](https://git-scm.com/downloads) if you haven't already.

2. Fork and clone the repository to the Instances folder of the CurseForge App, the default path is `C:\Users\{UserName}\Documents\Curseforge\Minecraft\Instances`.

* Note: If you've previously used the Twitch App the path will most likely be `C:\Users\{UserName}\Documents\Twitch\Minecraft\Instances`.
3. Double click the script InstanceSyncSetup.bat to setup InstanceSync. It is found in the automation folder.

4. Open the CurseForge App and you should see the modpack. If you already had CurseForge App open, restart it.

You're done!

# Discord server

Official discord server (Team AOF): https://discord.gg/6rkdm48

## Faction sessions

This feature uses the pack's existing KubeJS, FTB Teams, FTB Chunks, FTB Ranks,
and FTB XMod Compat, plus pinned AStages 2.5.3 and the bundled faction permission
guard. FTB Chunks owns all claim data and map display; claim protections are globally disabled. The existing
faction IDs and mod assignments are preserved in the shared document below.

Verified against Minecraft 1.21.1 / NeoForge 21.1.249, KubeJS
2101.7.2-build.377, FTB Chunks 2101.1.22, FTB Teams 2101.1.11,
FTB Ranks 2101.1.5, and FTB XMod Compat 21.1.12.

| Command | Who can use it | Effect |
| --- | --- | --- |
| `/session unlock [duration] [delay]` | Permission level 2 or console | Allows exploration and FTB claim/unclaim operations. |
| `/session lock [duration] [delay]` | Permission level 2 or console | Freezes claims and confines players to chunks claimed by anyone. |
| `/session cancel` | Permission level 2 or console | Cancels a delayed change or reversal while keeping the current session state. |
| `/session info` | Permission level 2 or console | Shows the session state and any scheduled reversal. |
| `/sethome [party]` | Own party: owner/officers; explicit party: operators | Sets the selected party's home at your position while unlocked, within world bounds in that party's claim. |
| `/home` | Party members | Shows the validated home or explains missing setup. |

Use `/session unlock 2h` to open for two hours, or
`/session unlock 3h20m 4h5m09s` to open for three hours and twenty minutes
after a delay of four hours, five minutes and nine seconds. Each time is one
word, with optional hours, minutes and seconds in that order. Times must be
positive. An untimed command takes effect immediately and cancels pending timers.
A new timed command replaces pending timers. Timers use real time and survive
restarts, including time spent offline. Overdue transitions run on startup.
Automatic locks use the usual faction-home checks and alert operators on failure.

`/home` only reports the shared faction checkpoint; it never teleports. Travel
relies on player-built infrastructure. `/sethome` replaces `/faction home set`;
`/faction home` and `/factionhome` are removed. Essentials personal-home commands
are disabled for everyone, including operators. Saved personal-home data is kept
without migration. FTB Essentials also disables these teleport command groups
for everyone, including operators:

- Player requests: `/tpa`, `/tpahere`, `/tpaccept`, `/tpdeny`.
- Travel: `/rtp`, `/back`, `/spawn`, `/playerspawn`, and `/warp`. Disabling
  warps also removes `/setwarp`, `/delwarp`, and `/listwarps`.
- Operator utilities: `/jump`, `/tpx`, `/teleport_last` (TPL), and `/tp_offline`.

Vanilla operator teleportation, faction session mechanics, and in-world travel
such as portals and Waystones keep their usual behavior. **Fully restart after
this update** so Essentials and KubeJS register the correct commands. The pack
ships the settings in both `defaultconfigs/ftbessentials-server.snbt` and
`config/ftbessentials.snbt`. For existing servers that keep their own active FTB
Essentials config, merge the disabled flags into that file before restarting.

Operators can use `/sethome <party>` to move another party's home
without joining it or holding an officer rank. The optional argument uses FTB's
case-sensitive short party identifiers. Use Tab completion to select the exact
identifier, especially for renamed parties. Stand in the **target party's claimed chunk**.
Omitting the argument keeps the existing owner/officer rules. This requires an
in-game player position; console cannot set a home. The session must be unlocked.

Before locking, every nonempty FTB player party, including offline parties, must
have a valid home. In managed faction worlds, unaffiliated online players do not
block locking: they are immediately frozen at their current position and sent a
fresh faction selection prompt. Selecting a faction sends them to its valid home
before releasing the hold, including joins through native FTB controls. Existing
unmanaged worlds still require online players to belong to a party. Missing
party homes reject the lock and list what needs fixing. Homes follow the
current FTB party UUID, not scoreboard teams or progression-stage names.
New worlds create the four faction parties automatically; reserved system members
do not count toward the home-readiness check. Existing worlds retain their parties.

During a locked session, players already inside any claim stay in place on
login. Wilderness crossings try recent valid claimed positions, then nearby
positions within four blocks, before using the faction home. On login outside
claims, nearby recovery comes first, followed by the last saved claimed position
in the same dimension and the faction home. Positions include height and facing,
and allow collision-free airborne returns. The latest position survives restart.
Own, allied, enemy, and server claims all count. Adjacent
claims connect; unclaimed holes and gaps remain wilderness. Teleports to
disconnected claimed areas are allowed. Operators obey these rules too.
Members who lose a valid home are disconnected and operators are alerted. In new
faction worlds, unaffiliated arrivals and removed members instead wait at their
login/current position with gameplay interactions disabled. Click a faction name
in chat, or use `/faction choose`; selection requires that faction's valid home
and sends the player directly there. Existing worlds retain the original
unaffiliated-player rejection. Joining another party uses that party's home.

Homes save dimension, position, and facing in server persistent NBT alongside the
existing `sessionLocked` flag. Restarting or reloading scripts preserves both.
An unset lock flag defaults to unlocked. Return teleports dismount players,
stop elytra flight, and clear velocity and fall distance. Every return checks
ownership, world-height bounds, and full-body containment in the saved home
chunk, with at most 125 nearby candidates within that chunk. Home validation
does not inspect supporting blocks, fluids, hazards, or collisions; changing
blocks at a checkpoint does not invalidate it.

### Shared faction definitions and parties

Edit `kubejs/config/factions.json` while the server is stopped, then restart.
Both recipe gating and party selection read this validated document. Its four
factions are Stargazers, Mechanists, Spellcasters, and Ritualists. Stargazers and
Mechanists share `science_shared`; Spellcasters and Ritualists share `magic_shared`.
For example, a faction entry has this shape (retain its complete existing mod list):

```json
{
  "id": "stargazers",
  "name": "Stargazers",
  "mods": ["ae2"],
  "sharedGroups": ["science_shared"]
}
```

The top-level `factions` and `sharedGroups` arrays contain entries with stable
lowercase IDs; groups have `id` and `mods`. Keep `version` at `1`. Restricted mods
belong to exactly one faction or shared group. `unrestrictedMods` records explicit
Everyone decisions without adding a stage or party; other unassigned mods are
also unrestricted. Duplicate IDs, conflicting mod
assignments, and unknown group references are rejected before creating parties.
Change names or mod assignments as needed; names are used for selection and
initial party creation, and owners can rename their party independently. Keep
existing IDs stable. Adding or removing factions/groups is a **new-world
customization**, not a migration of an existing save. Restart after editing the
document or changing either dependency; do not rely on live recipe reloads.

### Recipe access and balance decisions (October 26, 2026)

Addon assignments follow their parents except for the explicitly chosen
cross-mod integrations. Everyone includes CC:Tweaked and its addons, Farmer's
Delight and Ars Delight, Flux Networks, Functional Storage, Sophisticated
Storage in Motion, Compact Machines, Logistics Networks, LaserIO, More Red,
Little Big Redstone, SFM, and the other explicitly unrestricted utilities in
`factions.json`. Everyone does not grant a stage or create a fifth faction.
Twilight Delight remains Ritualists. Both Modular Routers connectors follow
Modular Routers in `science_shared`. Integrated Dynamics and its addons,
including their compatibility namespaces, use `magic_shared`.

`kubejs/config/faction_recipe_overrides.json` lists exact recipe IDs excluded
from faction gating. The gate selects recipes with Minecraft's crafting recipe
type and uses their namespaces to assign faction stages. Smithing, smelting,
Create assembly, and other recipe types fall outside the gate. The configured
exceptions cover both directions of AE2 interface,
pattern-provider and energy-acceptor block/cable-part conversions, and all six
compression/decompression recipes across Ars experience, greater experience,
giant experience and gargantuan experience gems. Initial AE2 device crafting,
other Ars equipment, and unrelated conversion recipes retain their normal gates.

The October 26 conversion expansion additionally exempts the 168 recipe IDs for
the 85 reviewed one-item-in/one-item-out reversible pairs, plus all 189 entries
in the reviewed state-reset/disassembly list. The exact groups and prior 12-ID
baseline are recorded in `automation/faction-recipe-override-audit.json`; the
runtime document now contains 461 unique recipe IDs. The six additional dust
exceptions allow every faction to mix copper and tin into bronze dust at either
size and convert copper and tin between regular and tiny dust in both directions.
Converting between regular and tiny bronze dust remains gated. The six existing
XP-gem conversion exceptions remain as previously approved. Recipe exceptions do not create
new item-task exemptions for quest rewards.

Shared storage block exceptions cover 25 reversible material pairs (78 exact
recipe IDs). Every faction can pack and unpack these blocks at a crafting table
if they have the inputs. Examples include steel, bronze, raw ores, Certus Quartz,
and Fluix. Equivalent recipes from different mods are included so that the
exception survives Almost Unified's duplicate removal. Faction-only material
storage, alloy production, and machine recipes retain their existing behavior.
Every faction can also convert bronze ingots and nuggets in both directions.
The exception covers Mekanism, Modern Industrialization, and Create Big
Cannons, whose bronze scrap counts as a bronze nugget.

Cognition's book recipe and Twilight Forest's maze slime ball magma cream
recipe are public because they overlap with public recipes for the same items.
AStages checks the selected crafting recipe, so a gated match can hide the
result even when the same grid also matches a public recipe. The pack removes
XyCraft's duplicate lead and sticky piston recipes so the public recipes handle
those crafting grids.

These reset/disassembly recipes are real recipe-manager definitions, generally
loaded from JSON whose `type` selects custom Java matching/result code in the
mod. The reviewed list contains 170 AE2-style cell-disassembly definitions,
seven crafting-unit transformations, five Integrated Dynamics clears, one
Mekanism clear, one Pipez clear, and four Spectrum clears. It also contains
one ordinary XyCraft stonecutting entry caught by the original scan; that exact
ID is included for completeness but is outside the crafting-table gate.

**Startup troubleshooting watchpoint:** if new cross-faction crafting bugs,
configuration loss, unexpected component refunds, or reset/disassembly output
problems appear after this update, check these custom serializers first. Save
the recipe ID, mod version, faction/stages, exact input stack/components and
observed result, and compare behavior with an eligible faction in a disposable
test world. An exception changes eligibility only; it does not rewrite the
serializer or guarantee its component handling. Use the audit's
`stateResetAndDisassembly` list to identify specific suspect exception IDs;
remove only the relevant IDs from `recipeIds` while investigating and restart.
Do not alter compression recipes or disable faction gating globally as a
workaround. Full-pack client acceptance remains pending; Minecraft was not
launched for this change.

The same document's `publicQuestItems` exempts those four XP-gem items from the
faction quest-reward item-task check. They are generic XP tokens for machines
and quests; this does not exempt other requirements in the same quest or change
quest progress sharing. AE2 conversion outputs are not generally exempted from
quest checks. Recipe restrictions match recipe-ID namespaces, whereas quest
checks match item-ID namespaces; a pack-authored cross-namespace recipe can
therefore have different access. These overrides do not change existing recipes,
ingredients, output quantities, stored item components, or machine access.

The optional `recipeNamespaceAliases` object in `factions.json` maps a recipe
namespace to an assigned mod ID. XyCraft's native recipes use `xycraft:`, so
`"xycraft": "xycraft_world"` makes them follow the XyCraft family's science-shared
assignment. Alias targets must exist in the assigned or explicit unrestricted
mod lists; aliases cannot overlap actual configured mod IDs. This adds no stage
or item restriction. Other pack-generated `craftoria:` recipes retain their
existing namespace behavior.

Keep the following balance decisions visible when revisiting assignments:

- Farmer's Delight, including Ars Delight, is an Everyone baseline and a possible
  content addition for an unpopular faction. Always move Ars Delight with it.
- Functional Storage is Everyone and a possible logistical boost for a faction
  that lacks storage options.
- Modular Routers is science-shared, with Everyone as a future option. Keep both
  its Mekanism and MI connectors with it.
- After reviewing the two science factions side by side, MI and its addons,
  including Modern Dynamics, remain Mechanists. Replication is `science_shared`.
  This keeps a substantial industrial progression path for each science faction
  while sharing access to replication. Preserve this decision unless a later
  balance review revisits MI/Mekanism replication progression and HNN farms.
- Powah remains Stargazers; reconsider Mechanists if they lose MI.

Restart after applying faction or override changes. No automatic world/party
migration is performed. The [grouped faction review](docs/mod-faction-review.md) and
[conversion override review](docs/recipe-conversion-review.md) are tracked
decision aids, not distributable gameplay configuration.

Only an unused new world (no played ticks, known players, or teams) receives
parties. Existing worlds receive no automatic party creation, adoption, or
membership migration. Party UUID mappings are stored in FTB Teams manager data
inside the save and survive script reloads and restarts. Back up the whole save;
a missing mapped party is an error and is not silently recreated.

| Command | Who can use it | Effect |
| --- | --- | --- |
| `/faction choose` | Unaffiliated players | Redisplays the selection prompt and blue, underlined `[Faction Name]` links. |
| `/faction join <id>` | Unaffiliated players | Joins the selected faction as an ordinary member, even if invite-only. |
| `/faction claims` | Everyone | Shows the party's claimed chunks and its milestone claim allowance. |
| `/ftbteams party transfer_ownership_for <party> <player>` | Operator/console | Appoints an existing member as party owner using native FTB completion. |
| `/faction assign <id> <player>` | Operator/console | Moves an online player to a faction; validates its home first while locked. |
| `/faction remove <player>` | Operator/console | Removes an online player; restores system ownership first if needed. |

Faction IDs support partial-ID Tab completion in `join` and `assign`.
Assignment uses **faction first**; the old
player-first `assign` syntax is replaced.

Use FTB's normal [team management commands and GUI](https://docs.feed-the-beast.com/mod-docs/mods/suite/Teams/)
for invitations, officers, settings, and ownership. `/faction owner` is removed;
the native ownership command takes a Tab-completed party identifier and a member.

Appointed owners need not be operators. They retain FTB settings, invitations,
kicks, officer promotion/demotion, alliances, and home management. Creation,
voluntary leaving, ownership transfer, and disbanding require an operator.
Changing membership leaves party UUIDs, territory, and saved homes intact.
Reserved system identities hold initial ownership and remain protected members
after appointment, so removing the last human does not delete the faction.
Do not disband a configured faction, even as an operator: its mapping would then
require restoring a backup.

Two generated FTB ranks (`faction_members` and `faction_operators`) enforce the
`command.ftbteams.party.create`, `.leave`, `.transfer_ownership`,
`.transfer_ownership_for`, and `command.ftbteams.force-disband` permissions in
managed worlds. Their settings are maintained by the script. The bundled guard
also checks native GUI paths, protects system identities, and enforces quest reward
forfeiture. It contains no faction names or mod lists and requires exactly FTB
Teams 2101.1.11 and FTB Quests 2101.1.36. Both are pinned. Rebuild and reverify it
before updating either mod. Its source and build instructions are in
`automation/faction-guard/`.

The bundled guard also handles HTML connection errors such as upstream
"Service unavailable" pages. It displays a short explanation with Minecraft's
normal return button, so players can go back to the server list and retry
without restarting the game. It logs the upstream response under
`Craftoria Connection` for diagnosis. Updating this behavior requires a client
restart once to load the new guard.

Two additional maintained ranks (`infrastructure_members` and
`infrastructure_operators`) deny/allow `command.spawn` and `command.back` in
existing and new worlds using [Essentials rank permissions](https://docs.feed-the-beast.com/mod-docs/mods/suite/Essentials/Ranks_Integration/).
Unrelated rank settings are preserved.

Membership uses the documented [KubeJS FTB Teams events](https://kubejs.com/wiki/addons/ftb-xmod-compat)
for joins and departures, with tick reconciliation after reloads. It synchronizes **actual AStages stages**, including exclusive and
shared stages, on login, changes, and script reload. Only IDs controlled by the
faction document are removed; unrelated progression such as `first_join` is
preserved. KubeJS's separate stage storage is not used as a substitute. AStages
recipe restrictions still load in existing worlds, but their membership/stages
are not automatically migrated by this feature.

### Manual stages for testing

Normal managed-world behavior makes faction stages follow party membership on
login, membership changes, and reload. Consequently, faction stages granted with
AStages commands are normally replaced on rejoin; unrelated stages are preserved.

Operators can pause that synchronization for an individual online player:

- `/faction stages manual [player]`: grant every faction/shared access stage in
  `factions.json`, then let native AStages commands control them, including after
  rejoin/reload/restart. Repeating manual grants all configured access stages again.
- `/faction stages auto [player]`: immediately restore normal party-based stages,
  even when already in auto mode. Unrelated stages are preserved.

Omit the player to target yourself; console must specify an online player. These
commands require operator permission level 2 and a managed faction world.
The mode is saved by player UUID in the
world's FTB Teams manager data, and membership changes do not clear it. It does
not bypass session locks, faction selection, or membership-
based quest rewards. Other players retain automatic synchronization. Fully restart
or reload server scripts to register the new commands.

### Manual quest charters for testing

- `/faction quests manual [player]`: save the quest team's original charter gates,
  grant all four faction charters, and pause that team's automatic charter checks.
  This exposes every faction chapter for review; ordinary quest objectives stay active.
- `/faction quests auto [player]`: restore the saved charter task progress and
  task/quest completion timestamps, then immediately complete the currently eligible
  faction charter and resume normal checks. Ordinary quest progress and reward state
  are retained, including progress earned while testing. Without a saved override,
  auto simply reconciles the eligible charter without resetting progress.

These commands require operator permission level 2. Omit the player to target
yourself; console must specify an online player. Quest data must be loaded and
unlocked. The override affects **everyone sharing that quest team**, persists by
quest-team UUID across reconnects/reloads/restarts, and follows the team rather
than a developer who changes teams. Repeating manual reasserts all charters without
replacing the original snapshot. Run auto for the original team to restore it.

Quest mode and stage mode are independent: use both manual commands to inspect
all chapters and unlock all faction recipes. Neither changes faction membership,
reward eligibility, or the faction used to calculate claim allowances. In legacy
worlds, manual quest mode retains the original charter-derived faction for claims.
This is a developer workflow; return both modes to auto after review.

### Local quest backups before testing updates

The local test client in Prism's `Craftoria Factions` instance runs
`automation/quest-prelaunch.ps1` from this repository before its existing localhost
packwiz installer. Every launch archives that client's entire
`config/ftbquests/quests` folder, including language files, into this repository's
`quest-backups/` folder. Each UTC-timestamped ZIP is verified against source SHA-256
hashes before packwiz starts. Backup errors or an empty/missing quest folder stop
the pre-launch command. Backups are retained without automatic deletion and are
excluded from Git and packwiz; keep the hook script available at its configured path.

To take a backup without running packwiz or Minecraft:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File automation/quest-prelaunch.ps1 -GameDirectory '..\Craftoria Factions\minecraft' -BackupOnly
```

ZIP contents are relative to the quest folder. To recover an edit, close Minecraft,
extract a selected archive into a separate folder, and copy the desired files back
into the client's `config/ftbquests/quests` folder. Backups protect in-game edits;
they do not update the JavaScript definitions or change generation behavior.

### Quest rewards and faction access

In managed faction worlds, FTB quest progress remains shared. When claiming a
reward, the guard checks the parent quest's item tasks against the player's
current faction and shared mod groups. If any item task has no accessible option,
**the reward is permanently forfeited**: FTB records the claim but delivers
nothing. Automatic claims, claim-all, and choice rewards use the same check.
Changing factions afterward cannot recover that forfeited claim. Existing rewards
already delivered are not revoked, and existing unmanaged worlds retain normal
quest behavior. FTB's ordinary per-player/team-reward and repeatable-quest claim
semantics remain in effect; a team reward's forfeiture affects its shared claim.

Tags and filters use FTB's matching-item list, and a task with an accessible
alternative is permitted. Vanilla and unassigned mods remain accessible. Unresolved
filters are left unrestricted and logged once per quest until cache reload. This
is an item-requirement rule: non-item tasks and reward contents are not screened.
Quest requirements are cached, then invalidated when scripts, quests, or datapacks
reload. Operators obey the reward rule too.

### Existing world migration

Back up the world and stop the server. Apply the following values under
`claiming` in the existing world's `serverconfig/ftbchunks-world.snbt` override.
The pack defaults are in `config/ftbchunks-world.snbt`:

```snbt
max_claimed_chunks: 4
hard_team_claim_limit: 124
party_limit_mode: "largest"
max_idle_days_before_unclaim: 0
```

The pack default for `max_force_loaded_chunks` is 64. Force loading uses its own
limit and remains subject to the number of chunks the faction can claim.
The script enforces these claim values
at runtime too (taking the base and cap from `kubejs/config/faction_milestones.json`),
normalizes `ftbchunks.max_claimed` on existing FTB ranks to the base, and manages
extra-claim bonuses from faction milestones; the admin bonus `set`/`add` commands
are disabled. Do not add conflicting rank overrides or change claim settings while
the server is running. Lowering the allowance never unclaims territory: a faction
already above its allowance keeps its chunks but cannot claim more until it earns
them. See [Faction milestones](#faction-milestones).

## Faction milestones

Each faction has a milestone chapter in the **Faction Milestones** quest group:
Stargazers, Mechanists, Spellcasters and Ritualists. A party starts with **4**
claimable chunks and earns the other **120** (up to **124**) by completing its own
chapter. Every chapter opens with the same two 1-chunk starters (set a faction
home with `/sethome`; craft a Sophisticated Backpack) and uses the same chunk
budget per tier: 10 / 14 / 16 / 14 chunks for tiers I-IV plus a 4-chunk capstone.
The quests, their rationale and the related mod assignments are in
[docs/faction-milestones.md](docs/faction-milestones.md); the generated review
table is [docs/faction-milestone-quests.md](docs/faction-milestone-quests.md).

How it works:

- A hidden **charter** quest completes automatically for members of the matching
  faction party. Everything else in the chapter depends on it and is hidden until
  it completes, so each faction only sees its own chapter. In existing unmanaged
  worlds the charter instead follows an operator-granted AStages faction stage, and
  the party's faction is the charter it holds.
- The allowance is **derived from completion**, not from claimed rewards: base +
  the chunk value of every completed quest in the party's own chapter, capped at 124.
  The `+N Claimed Chunks` rewards are team rewards that auto-claim to announce the
  change; a forfeited or unclaimed reward does not change the allowance. Quest
  progress is per party, so late joiners, ownership transfers and offline owners
  do not matter.
- FTB Chunks ignores bonuses stored on a party and uses each member's *personal*
  bonus (`party_limit_mode: "largest"`). The script therefore gives every member of
  a party that party's earned chunks as their personal bonus, and 0 to players
  outside a party, every second and whenever a milestone reward is claimed. A
  player moved to another faction carries the new faction's value within a second.
- FTB caches offline members' limits from their last login; the reserved system
  member is never online. If a party's computed limit is above its allowance (an
  existing world's cached "unlimited" value, or a quest reset), the script empties
  that party's member cache once so FTB rebuilds it from the config and personal
  bonuses. That rebuild also forgets which claims each member originally brought
  into the party, so a member who later leaves does not take those chunks back.
- `/faction claims` shows the party's claimed chunks and current allowance.
- Volume quests (for example 8,192 Fluix Crystals or 4,096 Brass Ingots) consume
  their items. Submit them from the inventory in batches, or pipe them into an
  FTB Quests **Task Screen** (craftable; assign it to the task and feed it).
- Cooperation quests list connector content that needs another faction's
  materials. They are optional and award no chunks.

Edit the definitions under `automation/faction-milestones/`, never the generated files:

- `stages/stargazers.cjs`, `mechanists.cjs`, `spellcasters.cjs`, and `ritualists.cjs`
  contain the four faction definitions and their progression pillars.
- `stages/science_shared.cjs` and `magic_shared.cjs` contain reusable shared-access
  quests. The Modular Routers quest accepts any installed router upgrade in the mod's upgrade tag.
- `layout.json` stores the four milestone chapter layouts exported from the in-game editor.
- `helpers.cjs` defines task constructors; `starters.cjs` defines shared starter quests.
- `spec.cjs` assembles these definitions in explicit faction order and sets the
  global claim budget and chapter group. Access stages are distinct from tiers I-IV.

Then run
`node automation/faction-milestones/generate.cjs` from the repository root. It
rewrites the four `chapters/milestones_*.snbt` files, the milestone entries in
`lang/en_us.snbt`, the chapter group, `kubejs/config/faction_milestones.json` and
the review table. Quest, task and reward IDs are hashes of the permanent spec keys,
so renaming text or moving quests keeps progress; changing a key creates a new
quest. Task IDs also depend on task-list position, so keep task order stable when
preserving task progress matters. Import in-game layout edits into `layout.json` before regenerating.
Each generator invocation reloads the stage modules and helpers.
Tests fail when the generated files are stale. Restart the server after
regenerating: custom tasks are bound when FTB Quests loads its file.

### Verification and release checks

Run `node --test automation/tests/*.test.cjs` from the repository root
and `npx eslint .` from `kubejs`. CI runs lint and all test suites. Faction tests cover definition validation,
new-world initialization, identity persistence, stage reconciliation, selection,
operator commands, locked-session holding, partial-ID completion, hyperlink
formatting, native membership events, existing-world travel permissions, quest
requirement checks, cache reload, and local boundary returns. Session policy tests cover permissions,
claim cancellation, persistence, home preflight, rank/bonus normalization,
negative coordinates, dimensions, shared claims, gaps, invalid homes, and riders.

The consolidated integration passes 50 automated policy tests and 36 isolated
native checks, including console/operator ownership transfer, nonmember rejection,
protected system membership, personal-home command removal, target completion,
and spawn/back permissions in managed and existing-world contexts. Restart and
script reload preserve four party UUIDs. GUI clicks and connected-player event
acceptance still require a normal modded client.

The pinned NeoForge/FTB/KubeJS staging server has also been exercised with
connected protocol clients: 626 claims, console and player permissions, frozen
bulk/admin operations, closure in wilderness, disconnected claimed teleports,
new-player rejection, invalid-home disconnection, and reload/restart persistence
passed. The force-loading allowance remained 25. Before deploying to the full pack, use a disposable
multiplayer world and complete these checks with normal modded clients:

- Set each existing faction's home, lock from console and an operator, and check
  nonoperators cannot lock/unlock. Test missing homes and offline parties.
- Claim more than 500 chunks while unlocked; confirm force-loading limits stay
  unchanged. While locked, try map clicks/dragging, command radius claims,
  unclaim-all, admin claim-as/unclaim-as, and admin bulk removal. Inspect the
  authoritative claims afterward; bulk command summaries may count attempts.
- Walk/fly/ride across adjacent own, allied, enemy, and server claims. Cross a
  wilderness boundary: verify a quiet return near the departure block, not home.
  Check closure/login in wilderness and unsafe-snapshot home fallback. Test holes,
  diagonal corners, negative chunk edges, elytra, and fast modded vehicles.
- Test closure in wilderness, reconnect, death/respawn, portals, pearls, chorus,
  cross-dimension `/tp`, FTB Essentials, Waystones, and other modded travel.
  A claimed destination in a disconnected zone must remain accessible.
- Unclaim a home: affected members must be disconnected and operators
  alerted. Remove a member in a new faction world: they must enter selection
  holding instead. Existing claims must remain intact. Unlock to repair
  setup, then confirm homes and lock state survive script reload and restart.
- In a disposable new world, verify four parties exist before joining. Try
  create, leave, transfer ownership, and disband through commands and the FTB
  GUI as a nonoperator owner; all must be denied. Confirm invitations, kicks,
  officer management, settings, alliances, and homes still work. Appoint an
  owner, remove the last human, reload, and restart; verify UUIDs and empty
  parties persist. During a lock, join without a party, try interactions and
  movement, and select a faction with a valid home. Confirm recipe access follows
  membership and unrelated stages survive. Use **Craftoria Factions Test** for
  full-pack client acceptance; launching it applies the local packwiz update.
- Claim an inaccessible-mod quest through individual, automatic, choice, and
  claim-all paths: verify no reward is delivered and the claim is consumed. Move
  the player to an eligible faction and restart: verify forfeiture persists.
  Confirm eligible, shared-mod, and vanilla quest rewards work normally.
- Refresh the packwiz index after pack-file changes and before distribution.

Containment is server-enforced return teleportation, without border graphics or
collision. Native teleport events reject wilderness destinations beforehand when
the event supplies enough information; all travel paths receive a tick check.
Path checks use accepted client movement to detect skipped wilderness chunks.
Unhooked mod teleports and unusual server-driven vehicle motion cannot always
be distinguished by scripts; validate those mods on staging. The full pack's
GUI, vehicles, and Waystones still need normal-client acceptance testing.
FTB claim protections are globally disabled;
enemy players can still meet or fight inside claimed territory.

### Packwiz hosting on GitHub Pages

Use `https://jesuswazowski.github.io/Craftoria-Factions/pack.toml` as the
packwiz bootstrap pack URL. GitHub Pages publishes the `main` branch root.
The root `.nojekyll` file disables Jekyll so in-game Markdown guides and all
other pack files are served unchanged, preserving packwiz checksums.

Before publishing pack updates, run `packwiz refresh` from a clean checkout
of the files being published. The index must not reference local-only or
Git-ignored files; every indexed file must exist in the repository. Commit
`index.toml` and the corresponding `pack.toml` hash together, then confirm
that the Pages build and deployment succeeds after pushing.


### Optional technical and distance-rendering mods

The packwiz bootstrap installer offers these client mods, all disabled by default:

| Mod | Selected release | Dedicated server |
| --- | --- | --- |
| Distant Horizons | 3.3.3 / Minecraft 1.21.1 | Required |
| Bobby ReNeoForged | 5.2.4-0.4+mc1.21 | Client only |
| Bobby Sync | 1.3 | Required |
| Tweakerge | 0.4.3+mc1.21.1 | Client only |
| Forgematica | 0.4.3+mc1.21.1 | Client only |
| BoccHUD | 0.4.1+mc1.21.1 | Client only |
| Carpet: NeoForged | 1.0.8 | Required |
| Finally Useful Stonecutter | 1.1 | Client only |
| ServuxForged | 0.4.1+mc1.21.1 | Required; server only |

Choose **either Bobby or Distant Horizons**, or leave both off. The
standard installer cannot enforce that choice. Bobby Sync is always installed
so the client can join servers running its required network channel. Only
Bobby uses the region cache downloaded by Bobby Sync.

MaFgLib 0.4.3 is required on clients so selecting any of Tweakerge, Forgematica,
or BoccHUD cannot leave its shared library missing. Bobby's required Cloth Config
15.0.140 is already required by the pack. Libraries therefore install even when
the optional features are off.

Stock packwiz's option table supports only optional/default/description, with no
dependency selection, groups, or mutually exclusive choices. Dependency discovery
in `packwiz modrinth install` is an authoring feature, not a runtime option resolver.
Strict radio-button choices require a custom installer/selector or separately
maintained pack profiles.
Use the graphical bootstrap installer for client selection. In installer 0.5.14,
headless/CLI mode accepts all newly presented options, ignoring their disabled
defaults; it will install both distance renderers unless choices were already
saved in that installation's `packwiz.json`.

Server-capable additions have separate required `side = "server"` metadata;
their client entries use `side = "client"`. Bobby Sync is required on both sides. Run the installer
with `-s server` for a dedicated server. Server JAR filenames have a `-server`
suffix so wrong-side cleanup cannot remove the client's copy. Use
separate client and server installation folders. Bobby itself and MaFgLib are
client only; Bobby Sync's server component does not require Bobby.
Both entries in each client/server pair are pinned. Update each pair together
and retain the server filename suffix; ordinary `packwiz update` must not
silently undo the separate destinations or leave different protocol versions.

Forgematica is explicitly pinned with top-level `pin = true`: Modrinth release
PFUOWUDF incorrectly marks its sources JAR as primary. The manifest instead uses
the compiled JAR and its published SHA-512 hash. Keep this pin until the upstream
artifact selection is corrected and a replacement is audited. This release also
contains the upstream access-transformer fix. Existing ModernFix, FerriteCore,
and Packet Fixer remain in the pack. Carpet-Fixes has no native NeoForge 1.21.1
release; Fabric-only patches are not installed through Connector as a workaround.

Carpet rules retain upstream defaults; no extra travel commands or gameplay
rules are enabled here. Bobby Sync exposes `/bobbysync sync [radius] [dimension]`,
`/bobbysync config`, and `/bobbysync cancel`; it transfers server region data
rather than enforcing faction-claim visibility. Its upstream notes list modded
dimensions as unsupported. Neither distance renderer expands faction movement
or interaction permissions. Check rendering, shaders, HUDs, schematics, and
server cache transfer in **Craftoria Factions Test** before accepting the update.
Minecraft is not launched by the release validation.
Release validation checked every indexed file and all new artifact hashes,
compiled NeoForge JAR contents, isolated server installs and repeat updates,
and client downloads plus persisted-option deselection cleanup.

### Server support for the technical client mods

[ServuxForged](https://modrinth.com/mod/servuxforged) is the native NeoForge
server companion for all three technical client ports. It installs automatically
on dedicated servers and is excluded from clients; it is not needed in single
player. Ordinary client features work without it, but Carpet alone does not
provide all of these mods' server integrations.

| Client mod | Additional support supplied by ServuxForged |
| --- | --- |
| Forgematica (Litematica) | Entity/block-entity data for schematics, schematic transfer and creative-mode server pasting, and accurate Easy Place protocol support |
| BoccHUD (MiniHUD) | Structure bounding boxes, server HUD and entity data, and optional debug-data integration |
| Tweakerge (Tweakeroo) | Entity/block-entity data and accurate placement protocol V3; its automatic protocol selection prefers Servux over Carpet's V2 |

Checked the published sources for the exact installed versions: Litematica and
Tweaks protocols are V1, HUD and Structures V2, and Entities and Debug V1 on
both client and server. This verifies the protocol versions; connected-client
acceptance in **Craftoria Factions Test** is still required.

ServuxForged 0.4.2 for Minecraft 1.21.1 fixes the dedicated-server bootstrap
crash in 0.4.1. The server uses the publisherÃ¢â‚¬â„¢s 1.21.1 NeoForge artifact. The
installed Forgematica 0.4.3 is newer than its security-fixed 0.4.2 release.
This ServuxForged version requires no additional mods.

Installing the companion makes the integration available; it does not enable
every toggle or grant every permission. Upstream defaults enable the normal data
providers, but disable debug data, seed sharing, weather sharing, HUD loggers,
and stackable shulkers. Server pasting still requires creative mode and its
permission check. Player inventory and Ender Chest queries default to permission
level 2. These defaults are retained; client feature toggles and server settings
still control access. No extra Carpet extensions are required for these core
integrations, and no faction travel restrictions are changed.

## Dedicated server packwiz compatibility

Use the packwiz installer with the server side selected. That selection skips
client UI, renderer, and particle mods and installs the dedicated server build
of AdachiRei-nui v1.1.5. The build keeps the original blocks, items, and registry
IDs and removes client GUI and rendering references from the server entry
point. Clients still install the upstream build. The existing four KubeJS
recipe corrections still apply.

The patched build, MIT license, and patch source are in
`server_files/third-party/adachirei-nui/`. To rebuild, use Java 21 or later and
put ASM and ASM Tree on the classpath. Run `java -cp "<ASM classpath>"
PatchAdachiServer.java <upstream-jar> <output-jar>` with a new output path.
The audited input JAR has SHA-256
`3f3a99489058937a706faf26fd5fad60b8cefb0505a241d181e702cf93b58b4e`.
Include the upstream MIT license in the JAR under
`META-INF/LICENSE-AdachiRei-nui.txt` and refresh the server metafile hash and
packwiz index before publishing. Retest all four vendor recipes on a version
change before removing any KubeJS correction.

## Bundled Cataclysm: Spellbooks

`mods/cataclysm_spellbooks-1.1.14-1.21.jar` is distributed directly with the pack,
using author permission reported by the pack maintainer. It is the unchanged
[CurseForge file 8847070](https://www.curseforge.com/minecraft/mc-mods/cataclysm-spellbooks/files/8847070)
for NeoForge 1.21.1, verified against the original packwiz SHA-1 before bundling.
The CurseForge `.pw.toml` download entry has been removed so installs use the
bundled jar without needing CurseForge API access or a manual download.

Updates to this bundled mod are manual: replace the jar, update its Git/packwiz
inclusion rules and this version reference, then run `packwiz refresh`. Do not
restore the API download entry alongside the bundled jar.


## Console chat compatibility

Advanced Peripherals is pinned to 1.21.1-0.8.2a for NeoForge. It requires
CC: Tweaked 1.119.0 or newer; the pack retains 1.120.2. Update clients through
Packwiz when the server updates. Upstream's smart-glasses overlay API now uses
the `gui` field to distinguish GUI and world rendering; player-authored overlay
programs may need adapting. See the
[upstream release notes](https://github.com/IntelligenceModding/AdvancedPeripherals/releases/tag/1.21.1-0.8.2a).

Chipped Express 1.3.2 adds stonecutter recipes for Chipped blocks, allowing
automation with machines that support stonecutting. Its resource-only universal
1.21.x jar is included on both sides so singleplayer receives the recipes too.
Chipped remains at 4.0.2. Restart after updating to load the new recipes.

`craftoria-chatbox-compat-1.0.1.jar` guards Advanced Peripherals 0.8.2a's
console `/say` observer when the command has no world context. This prevents
its `getLevel().dimension()` exception without canceling the command. Chatbox
messages with a valid world retain their normal public/private handling.
The addon pins that AP version and rejects an unexpected handler layout.
Build with `python automation/chatbox-compat/build.py`; its offline verifier
executes the installed native handler against null-world and normal contexts.

## Offline dropped-pumpkin recovery

`automation/clear-dropped-pumpkins.py` requires Python 3.10+ on the host and a
stopped server. Disable automatic starts first. Run it against the server's
`world` directory without flags to review the dry-run report, then repeat with
`--apply` to remove only standalone dropped `minecraft:pumpkin` item entities
from Overworld `entities/r.*.*.mca` files. Counts represent entity stacks, not
individual pumpkins. It leaves terrain, inventories, other drops, other
dimensions, and passenger trees intact. It acquires the world's native session
lock and refuses malformed or unsupported region data.

Before changing any region, it backs up all affected regions and writes a
manifest in `pumpkin-cleanup-backup-<timestamp>` beside the world. Keep that
directory until verification. To undo immediately, stop the server and copy
the backed-up `.mca` files into `world/entities`; doing this after further play
would revert other entity progress in those regions too. Test with
`python -m unittest discover -s automation/tests -p test_pumpkin_cleanup.py`.

Restart through Crafty after cleanup and repair the farm immediately. Prevent
overflow with adequate collection/storage, an overflow sink, or an automatic
farm shutoff when storage is full. Offline cleanup does not stop new drops.

## Deferred upstream content

The unfinished Hephaestus addition from upstream commit `bd346b7ad` is reverted:
its quest chapter, quest text/theme assets, and generated recipe scripts are not
shipped until that content is ready. Other upstream fixes remain in place.

Pipez is explicitly listed under `unrestrictedMods` in `kubejs/config/factions.json`
and is available to all factions. Restart after updating faction definitions.

### Claims without land protection

FTB Chunks claim visibility is private. On server startup the pack sets existing
teams to Private and makes Claim Visibility read-only through FTB Teams. Members
can still see and manage their own faction's claims in FTB Chunks and Xaero's
World Map. On a server running the older pack, use the gear in **My Team** to
set **Claim Visibility** to **Private** for each faction. To set the default,
open the FTB Chunks fullscreen map and use **Ctrl+S** as an operator, or merge
`team_prop_defaults.def_claim_visibility: "private"` into the active FTB Chunks config.
Restart after installing the pack update to enforce the setting.

`config/ftbchunks-world.snbt` sets `disable_protection: true`. Claims reserve
ownership and permit force-loading under the existing limits. Session locks and
faction-home ownership checks still apply. All claim boundary protections are off,
fake players are allowed, and PvP is always allowed. Pastel/Spectrum claim-based
decay protection remains disabled. The KubeJS override empties FTB Chunks'
`entity_mob_griefing_blacklist` entity-type tag: in pinned 2101.1.22, its NeoForge
Enderman griefing check bypasses the global switch and otherwise honors saved
team preferences. This override removes that independent claim protection.
Independent security blocks and grave mechanics
are unchanged.

FTB Ranks infrastructure ranks deny `command.ftbteams.party.settings` and
`command.ftbteams.party.settings_for` to non-operators in existing and new worlds,
with operator overrides. Ranks restricts the whole settings command; use the GUI
for unrelated party preferences. Owners/officers can still save GUI protection
preferences, but they cannot override the global protection switch. After an
accepted GUI save containing protection settings, the saving player alone receives
red chat text: "Claim protections are disabled on this server!" The guard only
adds this notification; it does not restrict settings edits. No warning is sent
for unrelated-only payloads or while `disable_protection` is false.

For an existing world, update its `serverconfig/ftbchunks-world.snbt` override
before restarting: use the protection policy in
`defaultconfigs/ftbchunks/ftbchunks-world.snbt`, merging only those keys and keeping
claim/force-load limits and other overrides. Pack defaults cannot replace an
existing per-world override. No claim ownership or faction migration is required.

Connected-client acceptance: check enemy block/container/entity access, armor
stands, explosions (including unknown sources), mob griefing, fake-player
machines, pistons, fluids, fire, and PvP with restrictive saved team preferences.
Verify ownership cannot be stolen, existing force-loading limits still apply,
and session/home rules still work. As member/officer/owner/operator, verify command
permissions and GUI saves; test repeated saves, unrelated-only saves, unauthorized
packets, and both values of `disable_protection`. Each qualifying save must send
exactly one red message only to the saving player.

Upstream references: [FTB Chunks configuration](https://github.com/FTBTeam/FTB-Chunks/blob/1.21.1/main/common/src/main/java/dev/ftb/mods/ftbchunks/FTBChunksWorldConfig.java),
[NeoForge mob-griefing handler](https://github.com/FTBTeam/FTB-Chunks/blob/1.21.1/main/neoforge/src/main/java/dev/ftb/mods/ftbchunks/neoforge/FTBChunksForge.java),
and [FTB Ranks command nodes](https://docs.feed-the-beast.com/mod-docs/mods/suite/Ranks/Configuration/).
The policy and notification hook were checked against the installed pinned jars;
upstream branches may change.

Completed milestone quests now grant twice their former chunk allowance. Existing
worlds receive the increase automatically after restart as allowances are rebuilt
from completed quests. Reward claims and quest progress do not need resetting.
The base remains four chunks and the maximum is 124.

Locked-session border recovery tries a short history of claimed positions, then
valid positions within four blocks, before returning a player home. Logging in
inside claims preserves the logout position. Outside claims, nearby recovery is
tried before the last persisted claimed position in the same dimension and home.
Restart the server after installing this update.
