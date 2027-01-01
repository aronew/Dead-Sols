# Dead Sols: game design document

This is the page to check before anything new gets built: what the game should be, what it has, and what is still missing. When something is decided, built or dropped, this page changes the same day. If another document says something else, this page counts.

| Status | Means |
|---|---|
| **IN THE GAME** | part of the main game |
| **TEST PAGE** | playable, but only on a page of its own until it is approved |
| **BEING BUILT** | approved, work has begun |
| **AGREED** | decided, not built yet |
| **WANTED** | the author wants it, but how it works still has to be talked through. Nothing gets built before that |
| **OPEN** | an idea or a question without an answer. Nothing gets built before there is one |
| **LATER** | put aside on purpose |

## What the game is

A 2D action roguevania. One hero, a new run every time, death sends her back to the start. It **plays like Dead Cells** and **looks like a crisp, clean anime film**: as clean and beautiful as Nine Sols, in the direction of Akira and Ghost in the Shell. Everything drawn is our own.

1. **Moving is fun on its own.** Running, jumping and rolling feel great before any enemy shows up.
2. **Combat is fluid and heavy.** Every blow has weight. People bleed, machines spill oil, both burst into chunks.
3. **It looks drawn, not rendered.** One thin ink line, flat colour, hard shadows. Rain, puddles and birds.
4. **Places feel real.** A place first, a level second. The road winds and splits like an adventure, inside and outside, and one always knows the direction.
5. **Weapons become favourites.** Each one moves and fights in its own way, not just with other numbers.
6. **Fighting pays.** There is always something to earn, to choose and to come back for.
7. **It sounds as good as it looks.** Music people want to own as a soundtrack, and effects that make every blow feel big.
8. **It is our own.** World, characters, names and art are original.

## What is still missing

The short list. Everything here is explained further down.

| | Status |
|---|---|
| A whole run: 3 districts, boss, 2 districts, boss, 1 district, last boss | AGREED |
| Three bosses | AGREED. The author has pictures, we look at them together later |
| Every level of every district. Each of the four newer ones has two places so far, in an order that changes from run to run | AGREED |
| Music and sound effects at the level of a big game | WANTED |
| Secret places in every district ([secrets.md](secrets.md)) | five ways to find them AGREED, two hidden rooms are IN THE GAME |
| More that sols buy: skills, mutations, outfits, a backpack, recycling | WANTED. Momo has twelve things so far |
| A super that clears a crowd | WANTED, three pictures to choose from |
| Two skills besides sword and gun | OPEN, chosen once, not confirmed |
| How she grows during a run | OPEN |
| Four more district ideas: snow mountain, bamboo forest, neon city, highway market | OPEN |
| A parry | LATER |

## One run

**A run** is how far she gets before she dies. It begins at the station and ends with her death, or with the last boss beaten.

**Now, IN THE GAME** (31 Dec, how it is put together: [run.md](run.md#the-run-as-it-is-in-the-game)): the station and a district of the city that is laid out anew every time, then Old Town, the River Village, the Harbour of Light and the White Towers, two places each, with a ride on the train between every two of them. Behind the towers the city comes again, laid out differently, and everything goes round once more, with stronger enemies, until she dies. Gold buys weapons and makes them stronger, Nagi pours a drink on each of the first three rides, and in the first city she earns the knee slide. Sols from every enemy buy things at Momo's that stay for good, and a run can be left and continued. No bosses yet.

**The aim, AGREED:** 3 districts → boss 1 → 2 districts → boss 2 → 1 district → last boss. A train ride lies between the districts. Dying ends the run.

- **How a district is laid out, AGREED:** by the rules of the roguevania generator, with its four types (mixed, long halls, towers, tight cells) and three sizes. Rooms are built by hand; the generator arranges them. The rules stand in [district.md](district.md). The city works this way: IN THE GAME.
- **Maze-like, not a real maze, AGREED:** the road winds, splits and turns back, but one always knows the direction. Only a clear way would be boring, a real maze confusing.
- **Nobody walks back, AGREED:** a dead end, or a long way back, ends in a teleporter. She always chooses on the map where to go. IN THE GAME
- **Up and down:** jumps, long drops, ways that turn back and lifts, IN THE GAME. No ladders, few stairs.
- **Secret places, AGREED:** every district hides some. Five ways lead to them: a white bird that flies into a wall, a floor where the lift does not stop, a missing voice in the music, water that runs into a crack, and a mirror that shows a lamp nobody sees. [secrets.md](secrets.md) has each of them. How many there are and what lies inside is still a proposal. The white bird is in the palm house, IN THE GAME, and was found there by a player whom nobody had told where to look.
- **Platforms** are easy to notice, but never shout.
- **Two districts to choose from** at some stops, as in Dead Cells: WANTED.
- **What she starts with:** katana and red SMG, IN THE GAME. Only the katana, and everything else found or bought: OPEN, a proposal.
- Which district comes when is OPEN. The order in the game is a first one: from day into dusk and night and out into a pale day again, and from the easier enemies to the harder ones. Proposals stand in [run.md](run.md).

## Districts

| District | Its places | Status |
|---|---|---|
| **The city** | station, yard, street of stairs, canal, rooftops, bridge, market, car park | IN THE GAME |
| | department store, moon theatre, car ferry, aquarium, storm drain, palm house | IN THE GAME |
| | lift towers, a block of flats to fall through, four small rooms with a find, the tram wash, the train platform | IN THE GAME |
| **Harbour of Light** | the quay with the great figure of light; the container yard with the two giant carps | IN THE GAME |
| **White Towers** | the airfield with the globe; the glass hall with the long fall past six floors | IN THE GAME |
| **Old Town** | the rusty roofs with the walking tiger; the bath house where the tiger lies in the water | IN THE GAME |
| **River village** at night, inspired by the stilt houses of Fenghuang | the stilt houses ([plan](../drafts/village/plan.md)); the covered bridge, with a night market that is only there in the water under it | IN THE GAME |
| Snow mountain, bamboo forest, neon city, highway market | ideas with pictures | OPEN |

- **Light and colours of its own:** every new district has them, IN THE GAME. How that is done: [look.md](look.md#another-area).
- **Enemies of its own:** every new district has its four, IN THE GAME. Some of the city's six stand there too.
- The light drifts slowly. The city goes through a whole day, the other districts drift between two hours of their own. Light never changes as an event, and there is no clock that does anything.

## The train

The passthrough room between two districts, AGREED. She boards, walks past the people, and leaves through the door at the far end into the next district. Riding from one district to the next is IN THE GAME. The inside is AGREED (28 Dec): one train of several carriages, first the red bench, then Nagi's bar, Kuri's forge and Momo's engine, and a red door at the far end. It is built with its people, IN THE GAME. How it works: [train.md](train.md).

| Who | What for | Status |
|---|---|---|
| **Momo**, engineer with pink hair and a huge machine arm | takes sols and feeds them to the train's engine, unlocks things for good. Sols can be paid in parts, and what was paid stays paid | IN THE GAME with five jars and twelve things ([sols.md](sols.md)). More of them WANTED |
| **Kuri**, gentle smith with weapons in his iron back | takes gold, makes the sword or gun in her hand stronger for this run, or sells another one | makes both stronger, IN THE GAME ([gold.md](gold.md)). That he sells one: WANTED |
| **Nagi**, bartender with long blue hair | free: on each of the first three rides three drinks, a Bold, a Cool and a Strange one. She takes one, and it changes how she fights for the rest of the run | IN THE GAME. Her [fifteen drinks](drinks.md) stay as they are, all of them (AGREED, 29 Dec): nine are there from the start, six are unlocked at Momo's |
| Better weapons turn up more often, after a boss | paid in sols: at Momo's, or at a blacksmith of its own? | OPEN |

**Who these people are:** we work out names, uses and what an image model has to be told; the author makes the pictures. The words for each stand in [people.md](../drafts/train/people.md).

## Gold and sols

**Gold is IN THE GAME** (how it works: [gold.md](gold.md)): 5 to 30 from each enemy, 200 for a weapon, 300 for a + (20 % more damage), 600 more for a ++ (40 %). All three [looks for upgraded blades](../drafts/gold/blades.jpg) go in, and the weapon decides which one it gets ([all nine as they are in the game](../drafts/gold/finished.jpg)): **violet**, a longer edge made of light, for what cuts clean (katana, long katana, laser cannon); **dark blue** steel for what hits hard (giant sword, motor sword, double-barrel); **lime**, only the tip, for what is fast (twin blades, whip sword, red SMG). Which weapon has which look is AGREED. More pictures: [the workbench that stood on the platform before Kuri took over its work](../drafts/gold/bench.jpg), [how gold drops and is spent](../drafts/gold/coins.jpg). Counted on 24 random maps: an ordinary first district holds about 900 gold, so somebody who fights has one weapon and a + by the first train.

**Sols are IN THE GAME** (how they work: [sols.md](sols.md), [a sheet with pictures](../drafts/sols/sols_and_momo.jpg)): every enemy loses 1 to 3, and twice as many behind the first train, small black suns with a bright rim that rise out of whoever falls and come to her by themselves. Momo takes them on the train. Up to five jars stand before her, each for one thing, and whatever is poured in stays in, also when she falls. Twelve things: a third and a fourth flask, 200 or 500 gold that outlive her, four weapons (long katana, laser cannon, whip sword, motor sword), the last six of Nagi's drinks in two lots, and the first sword and the first gun of every run. A weapon can only be built once she has found its plan: one lies on the road of the first district, the others are carried by the Rackmother, the Signal Marshal and the Continuity Clerk. All numbers are first values.

| | Gold | Sols |
|---|---|---|
| comes from | enemies | enemies |
| buys | things for **this run**: a weapon at a stand, upgrades on the train | things that **stay**, as cells do in Dead Cells |
| at death | gone | unspent sols are gone, what was bought stays |

- **An upgrade stays on the weapon it was paid for, AGREED:** a new find is a real choice between the strong old one and the new one.
- **Weapons with a power of their own, WANTED:** the same katana can turn up with something extra, as the Blood Sword does in Dead Cells. It looks almost the same, is stronger in its own way, and works with other weapons. Bleeding is wanted for certain. A proposal with a rule for each weapon, six powers and six builds: [the weapon plan](../drafts/weapons/plan.md).
- **What sols will buy as well, WANTED:** skills, mutations and outfits, once she has found their blueprint; a backpack, recycling. After a boss, better weapons, from Momo or a blacksmith (OPEN).
- **Why:** people should *want* to fight, and at a weapon stand they should have to choose.

**OPEN:** whether gold also comes from purses and bosses, and whether the numbers for sols feel right: what each enemy loses, and what things cost. An older proposal with more rules stands in [run.md](run.md#sols-and-gold).

## The hero

**IN THE GAME**

- **Moves:** run, two jumps, ledge pull-up, long leap, slam, roll. The knee slide is one of them once she has earned it in the tram wash, and sliding is fun for its own sake.
- **A roll at the last moment** slows time, and the next cut goes straight through.
- **Fighting pays a little already:** striking back quickly wins back lost life (a share of what the blow has really cost him, never more than 15), and a kill makes her faster.
- **Also:** swords strike arrows and hooks out of the air; a flask to heal.

| | Status |
|---|---|
| **A super** that fills with kills and clears a crowd: *One Cut*, *Dead Sun* or *Red Storm* ([pictures](../drafts/supers)) | WANTED. Which one first? |
| **New moves earned for good**, on top of all she can do today. Each one opens ways and districts that were closed before, as runes do in Dead Cells | AGREED |
| **Knee Slide**: a fast, low slide. Opens low holes in walls | IN THE GAME. How she earns it (AGREED, 28 Dec): she beats a stray Sweep Runner in a tram wash, the dark sign over the low way lights up, and the slide is hers for good. The first low hole is a half-shut shutter under the Rooftops, with a lantern workshop and a weapon behind it. ([pictures](../drafts/moves/slide_holes_built.jpg)). Later: the Bridge and Old Town |
| **Red Line**: she throws her sash. It pulls light enemies to her, and her to heavy ones and to hooks. Opens hatches with a hook | AGREED |
| **Wall Run**: she runs up a wall and kicks off it. Opens high doors | AGREED |
| From whom she earns each move, which buttons they use and where the closed ways are: [proposal](../drafts/moves/plan.md) | OPEN |
| **Skills** besides sword and gun | OPEN. The author once chose two, not confirmed since |
| **How she grows** during a run | OPEN, a proposal with lamps of life stands in [run.md](run.md#a-district) |
| **Parry:** a well-timed block that throws the enemy off balance | LATER. Fights are designed so that they work without it |

## Weapons

- **IN THE GAME:** she carries one sword and one gun. Swords: katana, giant sword, twin blades, long katana, whip sword, motor sword. Guns: laser cannon, red SMG, double-barrel. She begins with katana and red SMG and finds or buys the others: they lie in cases at the ends of side ways and beside the trains. How they were designed: [the weapon drawings](concepts/weapons/README.md).
- **The red SMG**, stronger since 27 Dec: big flames and bolts, a shaking picture, a fuller sound, and enemies that jerk and spray. A shot does 9 instead of 6.5. The other two guns shake longer.

## Enemies

**IN THE GAME:** Riot Shell, Wire Jack, Press Walker, Reed Archer, Hollow Tech, Lens Drone in the city. Sparehand, Socket Thug, Backstreet Ronin and Rackmother in Old Town; Prism Orb, Gate Bailiff, Glass Duelist and Continuity Clerk in White Towers; Sweep Runner, Afterimage, Relay Cantor and Signal Marshal in the Harbour of Light; Eave Widow, Pole Ferryman, Drowned Porter and Lantern Keeper in the River Village. Pictures and how each one fights: [drafts/enemies](../drafts/enemies).

| District | Name on the author's sheet | Enemies (last one: elite) | What they are about |
|---|---|---|---|
| Old Town | Augmentation Night Market | Socket Thug, Sparehand, Backstreet Ronin, **Rackmother** | improvised, aggressive, unpredictable |
| White Towers | Corporate Heights | Glass Duelist, Prism Orb, Gate Bailiff, **Continuity Clerk** | precise, disciplined, controlling |
| Harbour of Light | Hologram Concourse | Afterimage, Sweep Runner, Relay Cantor, **Signal Marshal** | deception and moving attack lanes |
| River village | Fenghuang: The Hushed River | Pole Ferryman, Eave Widow, Drowned Porter, **Lantern Keeper** | reach, ambush, uneasy stillness |

In the river village each of the four has a floor of its own: the Widow hangs over the washing stones, the Ferryman waits on the landing, the Porter sleeps in the mask workshop behind a Ferryman and a Widow, and the Lantern Keeper stands alone on the roof. She does not throw her lantern: a ring on the floor follows the heroine, and where it stops, light falls.

**How they are put together**

- Every attack is announced by something one can see, and has an answer one can learn.
- Light alone never hurts. Whatever hurts shows it first.
- White Towers: the Bailiff controls how she comes closer, the Orb makes her move. There is always a way out within reach.
- Old Town: the Thug protects the Patch Vendor, so one has to choose whom to strike first. A Sparehand joins later, against players who stand still.
- One enemy of a group strikes at a time. This is our addition, not the author's, and has to be judged when it is played. IN THE GAME
- The first one of a kind she meets in a run always gets to show its blow: it notices her sooner and is harder to interrupt, and nobody else who is new joins in meanwhile unless she goes to him. Our addition, IN THE GAME
- Small shots do less from far away, and less to some of the new enemies while they are on their feet. Our addition, IN THE GAME

**OPEN**

- The *Patch Vendor*: who is he, does he heal the others, can she strike him?
- The Continuity Clerk's gold disc: a weapon he throws, or only his seal?
- The Lantern Keeper: one person met once in a run, or a kind that stands in several places?

## Bosses

Three, AGREED. The author has made first pictures of them. We look at them together, then each fight is planned. What such a picture needs stands in [run.md](run.md#the-bosses).

## Music and sound

WANTED. The aim: people should ask where they can get the soundtrack, as they did with Hollow Knight. The music belongs to this game and makes it feel complete. The effects are just as important: everything should feel and sound like a big production.

**Today, IN THE GAME:** one piece of music of 53 seconds for everything, rain, and 71 effects. All of it is made by a program, as a placeholder.

## Saving

**IN THE GAME**, as AGREED. How it works: [saving.md](saving.md).

- **Stays for good, as in Dead Cells:** what was bought with sols, the moves she has earned, the plans she has brought to Momo, and how far she has ever got.
- **The start changes with it, WANTED:** the station she begins in looks different the further she has got, so the first run and a late one do not begin alike. How it changes is OPEN.
- **Stopping in the middle of a run, as in Dead Cells:** one can leave a run and go on with it later with "Continue". She stands at the door by which she came into the place she was in. It is a pause, not a save to go back to: dying still ends the run.

## The story

The author is thinking about the story and the ending. Nobody else writes them.

## Not talked about yet

Nobody has decided these, and a finished game needs them:

- title screen, pause, settings, choosing one's own keys. Today only sound and flash frames can be switched off
- where the finished game will be sold or played. Today it runs in the browser and in Godot, with keys, gamepad or touch
- the final name; Dead Sols is a working title

## The test pages

Everything on them but the plain market is in the main game since 31 Dec. The pages stay as they were on the day they were made.

| Page | What it is for |
|---|---|
| **One district** ([district.md](district.md)) | winding roads, lifts, teleporters, weapons in cases, the six newer city places |
| **Harbour, white towers and old town** ([look.md](look.md#another-area)) | the first place of three districts, with train rides between them. The new enemies come here |
| **The low way** ([district.md](district.md)) | the knee slide, how she earns it, and the first low hole |
| **Gold** ([gold.md](gold.md)) | what enemies leave behind, what it buys, what Kuri does for it, and the three looks of stronger weapons |
| **The train** ([train.md](train.md)) | the ride between two districts, with Nagi and her drinks ([drinks.md](drinks.md)), Kuri and Momo. It begins at the train, and the first two districts are short |
| **Plain market** ([market.md](market.md)) | an early try in plain blocks, with chests and gold that buys nothing. Found confusing; replaced by the first page |

## How we work

- **Talk first.** Nothing that changes the gameplay gets built before it is agreed. No answer is not a yes.
- **Pictures first.** New characters, weapons and places are shown and approved before they are animated.
- **Test page first.** New things come into the main game only after they have been tried there.
- **Small inventions get named.** Whoever adds a rule nobody asked for says so.
- **The author's own art** may come in later: a folder of terrain drawings, not looked at yet.
- The game is not cut down for weak computers.

How things get made stands in [path.md](path.md) for characters and weapons, and in [rooms.md](rooms.md) for places.

## Decided, and why

| When | What | Why |
|---|---|---|
| Dec 2026 | The clock that turned time back was taken out | nobody had asked for it |
| | Guns instead of a bow | a laser gun like the one in Akira looks great |
| | Hand-built rooms, arranged by the game | the generator alone needs many ladders, and the hand-built station felt like a real place |
| | No ladders, few stairs, maze-like but no real maze | places should feel real, and never confuse |
| | Structure of a run: 3, 2 and 1 districts with a boss after each part | as in Dead Cells |
| | The train is the passthrough room | as in Dead Cells, in our own way |
| | Teleporters at dead ends, she chooses the destination | nobody should walk back through known rooms |
| 26 Dec | Gold for the run, sols for good. Details still open | people should want to fight, and have to choose |
| 27 Dec | All sixteen new enemies get built | every district needs its own |
| 27 Dec | The parry waits | not sure yet whether the game needs it |
| 27 Dec | The river village gets built | its night version is the favourite |
| 27 Dec | Nagi becomes a bartender with long blue hair. Tansu, the old woman with drawers, is dropped for Momo | the people on the train should look cool |
| 27 Dec | The game saves, and has secret places | every game of this kind should |
| 27 Dec | The station changes with how far she has got | the start of Dead Cells changes a lot between the first run and later ones |
| 27 Dec | Saving works as in Dead Cells | one can stop in the middle of a run, but dying ends it |
| 27 Dec | A gold upgrade stays on the weapon | taking a new weapon should be a real choice |
| 27 Dec | The same weapon can turn up with a power of its own, such as bleeding | finds stay exciting, and people can plan their pair of weapons |
| 27 Dec | She earns new moves for good, and they open new ways | that is the Metroidvania half of a roguevania |
| 27 Dec | The three moves are Knee Slide, Red Line and Wall Run | each opens one kind of closed way: low, hooked, high |
| 27 Dec | The knee slide stays as it is | tried on the test page: sliding is fun, even with nobody to fight |
| 28 Dec | She earns the knee slide by beating the Sweep Runner in the tram wash, and the first low hole is under the Rooftops | one place teaches the move, the next one uses it |
| 28 Dec | Gold gets built next | fighting has to pay, and there was no sense of reward yet |
| 28 Dec | All three looks for upgraded weapons, depending on the weapon, instead of one for all | each weapon should feel like its own |
| 28 Dec | Violet for katana, long katana and laser cannon, dark blue for giant sword, motor sword and double-barrel, lime for twin blades, whip sword and red SMG | grouped by how a weapon fights, and every group has two swords and a gun |
| 28 Dec | The people on the train come next: Nagi, Kuri and Momo in a train she walks through | the room between two districts |
| 29 Dec | Nagi's fifteen drinks get built | each one changes how one plays, not only a number |
| 29 Dec | All fifteen drinks stay as they were built | tried on the train's test page |
| 29 Dec | Everything on the test pages becomes one run in the main game. Sound and music come after it | so far it is spread over separate pages |
| 31 Dec | What is missing gets built: saving, sols, Momo's shop, and more places in the four newer districts. The bosses wait for the author's pictures | the whole run should have what was talked about |
| 27 Dec | All five ways to find a secret place | each has a clue one can notice, and none needs hitting every wall |
| 27 Dec | This document | to stay true to the plan and see what is missing |
