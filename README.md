# Xenoblade Chronicles 3D: Enhanced Edition

A fan-made mod for the **European and American versions with update 1.1.0**, on New 3DS / New 2DS or in Azahar, in all of their
languages: English, French and Spanish, and in the European version also German and Italian. It brings over conveniences from the
Definitive Edition and gives the menus a new look. The world and characters look as before.

**Tested on a real New 3DS:** the entire European game was played with the mod in English, with no crash and no other problem. The
American version was tried on a New 3DS too, and everything worked as intended.

## Make the mod with the builder

There are no game files here. The **builder** is a small program that reads your own copy of the game and makes the mod's files on your
computer. Your copy is not changed. One builder does both versions: it sees by itself whether your game is European or American.

You need:
- your own copy of the European or American game as a **decrypted** file (.3ds, .cci, .cxi, .app or .cia), dumped from your console, for
  example with GodMode9. If you have the cartridge, dump it once for the builder and then keep playing from the cartridge
- **update 1.1.0** installed on the console or in Azahar. The title menu then shows "1.1" at the bottom left. Without the update
  the game stops at the start (on a console with "An exception occurred")

**1. Download the builder** for your system from the **[release page](../../releases/latest)**:

| System | File | First start |
|---|---|---|
| Windows | `...-Windows.exe` | If Windows warns about an unknown program: **More info > Run anyway** |
| Linux (x86-64) | `...-Linux.tar.gz` | Unpack it and start the program inside |
| Mac with Apple Silicon (M1 or newer) | `...-macOS-Apple-Silicon.zip` | Unpack it and open it. macOS refuses the first time: allow it in **System Settings > Privacy & Security > Open Anyway** |
| Mac with Intel | `...-macOS-Intel.zip` | The same as above |

The warnings come because the programs are not signed; that costs money every year. All of the source is on this page.

**2. Choose your game file.** The builder shows whether it is the European or the American game.

**3. Press "Make the mod".** After a few seconds it says "Done". Every file has been compared with the tested mod.

The mod is now in the folder `Xenoblade 3D Enhanced Edition` beside your game. Copy it to your console or to Azahar as explained in
[Installing](#installing). Do not share it: it contains parts of the game.

<details>
<summary>Without the builder, with Python</summary>

With [Python](https://www.python.org/downloads/) 3.12 or newer: press **Code > Download ZIP** on this page, unpack it, and drag your game
file onto `Patch my game.bat` (Windows) or run `python3 patcher.py your-game-file`. The mod is then in the folder `output`.

</details>

## What it adds

**Quest tracking**
- Press **START** on a quest in the Quest Log to track it, and START again to stop.
- Its name stays at the top of the bottom screen. A red flag on the map and the game's own arrow with the distance show
  the way.
- The arrow steps aside while you have an enemy selected, so its name stays readable.
- If the next step is in another area, the flag and arrow lead to the right exit and the name shows which area it is.
- Quest targets (people, monsters, items) are marked on the area map and the bottom-screen map.
- Quest Log texts say more clearly where things are and when people are around.
- When the person you need is out at another time of day, the hour stands behind the quest's name. **Tap the name** and the
  clock opens at the right time.

**Choose your look**
- In **Change Equipment**, press **ZL** on a piece of gear to show it instead of what the character wears. The values stay those
  of the gear worn. Press ZL on it again, or on the worn piece, to go back.
- This works for each part of the body and for weapons, for every character, with everything that character can wear.
- A small gold hanger marks the piece shown. The look appears in the field, in fights, in scenes and in menus, and is saved.
- You can sell the piece afterwards and keep its look.

**Best Gear**
- In **Change Equipment**, on the list of the parts of the body, press **ZL** to give that character the strongest gear in your bag.
- It only takes what the character can wear, and nothing that somebody else is wearing. Pressing it again changes nothing.
- Gems stay in the old pieces, so put them into the new ones yourself. Your chosen look stays as it is.

**Colony 6 tracker**
- On the reconstruction screen, press **START** on Housing, Commerce, Nature or Special to track its next level like a quest.
- Its line on the bottom screen counts the materials. **Tap it** for the list: what is missing, where it is found, and which
  monster drops it. The flag and arrow lead to the nearest area with something still missing.
- When a level is built, the tracker goes on to the next one.

**Needed items and sell warning**
- Items lying around glow **gold** instead of blue while you need them: for an accepted quest, for the tracked Colony 6 level, or
  for a gap in the Collectopaedia. They are small gold dots on the bottom-screen map.
- The shop asks before you sell something that a quest, the Collectopaedia or Colony 6 still needs. It counts, so it does not ask
  while enough are left.

**Named monsters on the map**
- Once you have been near a named monster, its head stays on both maps with its level: red until you beat it, then grey.

**Heart-to-heart helper**
- On the area map, move the cursor onto a heart-to-heart. It says which two characters it needs, whether it has to be night, and
  whether their affinity is high enough. Text in red means it is still too low.
- Those you have watched say "Already seen". Those that come later say only "Later in the story", so no character is spoiled.
- As in the original game, heart-to-hearts appear on the map once the story has introduced them.

**Collectopaedia count**
- The last line of the area map's legend shows how much of the area's page you have, such as 14/18. It changes with the area you
  look at. Areas without a page have no such line.

**Landmark count**
- Beside "Landmark" on the area map you see how many of the area's landmarks you have found, such as 9/10, and how many of its
  secret areas, such as 2/4. Areas without a secret area show only the first.

**Reminder dots**
- A small gold dot in the main menu shows that somebody can level up an Art, or has the affinity coins for a skill link that
  fits a free slot.

**Casual Mode and Expert Mode**
- Both are at the end of the Options menu, under **Difficulty**. Switch them at any time outside of fights, also together.
- **Casual Mode**: the party deals 1.5 times the damage and takes half. The Definitive Edition's own numbers are not
  published, so these are the mod's choice.
- **Expert Mode**: EXP from quests, landmarks and achievements is held back for each character. EXP from fights works as
  usual.
- While Expert Mode is on, the Options menu has a row for each party member under **Levels**. Lower a level to get its EXP
  back, or raise it with the EXP held back. The top screen shows how much there is and what the next level costs.
- A level cannot go below the one the character starts with (Dunban 20, Sharla 10, Riki 22, Melia 23). Learned Arts are
  kept, HP is full afterwards, and a level gives its affinity coin only once.
- The numbers above the party show the EXP you earned, also when it is held back.
- Turning Expert Mode off keeps the EXP held back for later.

**Keep Battle Music**
- At the end of the Options menu, under **Music**. Switch it on and the battle music keeps playing during a vision, instead of changing
  to "Visions of the Future". It is off at first, as in the original game, and is saved with your other settings.
- Everything else about visions stays as it is. The music for a party in trouble, "Enemies Closing In", still comes.

**Art bonus hints**
- A blue **!** appears on an Art while its bonus would work: from the side (Slit Edge), from behind (Back Slash), on an
  enemy suffering Break, Topple or Daze, on Mechon, or after the Art it follows. This includes the Monado Arts.
- It only shows when the Art is ready and the target is in range, so a "!" means "use it now".
- **Monado Shield** gets a "!" during a vision if it can block the attack: a Talent Art of the Shield's level or lower.

**Break, Topple, Daze and Sleep timers**
- A small bar under the enemy's status icon shows how long the effect still lasts. Every enemy in the fight has its own.

**Arts Manuals**
- Manuals in your bag are used when you open the Arts screen, and a message says what was studied.
- Only manuals that do something now are used: for characters in your party, and for Arts that can take them. The others stay
  in the bag.

**Collection**
- The models and music tracks in the title screen's Collection need no tokens any more. Everything the story has released
  so far is open, and more follows as you play, so nothing is spoiled.
- The rows for tokens and StreetPass are gone while the mod is installed. Tokens you already have stay in your save.

**Bottom screen**
- The map fills the whole screen, centred on the party.
- **Drag** with the stylus to look around, also while walking. **Tap** an empty spot to return to the party.
- **Tap a landmark** you have found to travel there. The game asks first. Landmarks only show for the area you are in.
- **Tap the sun or moon** to change the time.
- **Tap a portrait** to open that character's equipment. B goes straight back to the game.
- These three taps work wherever the game lets you open its area map, so not in fights.
- Tap **+** or **-** at the right to zoom. There are four steps; markers keep their size.
- The party's HP, level and tension are along the bottom edge. EXP, AP and SP appear above each member after a fight.
- Button hints are at the top left. The sun or moon at the top right shows day or night.
- Parts of an area that you have not visited yet are dark.

**Menu look**
- All menus, windows, shops and the fight display are Monado blue with gold frames, gold patterns and a gold cursor.
- Only colours and frames changed. Every menu works as before, and nothing moved.
- Colours that mean something stay: Art colours, HP bars, the flames in gem crafting, red for "too expensive" and warnings.

**Title screen**
- "Enhanced Edition" below the logo.

**Sprint and auto-run**
- Hold **Y** while moving to run at twice the speed, also when swimming. It is off during fights.
- Y still trades with a person when you stand still.
- **Tap Y twice** to keep running without holding anything. Left and right still steer. Y, pulling back, a menu, a fight or a
  wall ends it.

## Installing

First [make the mod with the builder](#make-the-mod-with-the-builder). The next steps are the same for both versions of the game, on a
cartridge or installed; only the number of the folder is different, `ID` below:

| Version | ID |
|---|---|
| European | `000400000F700200` |
| American | `000400000F700100` |

**Console with Luma3DS**
1. If the SD card has a folder `luma/titles/ID` already, delete it.
2. Copy the folder `luma` to the top of the SD card, and let it merge with the one there.
3. Hold SELECT while switching the console on, turn on "Enable game patching", and press START to save.

**Azahar**
1. Right-click the game in the list and open its mods folder.
2. Copy `code.ips` and `romfs` from `luma/titles/ID` into it.
   The result must be `load/mods/ID/code.ips` and `load/mods/ID/romfs`.
3. If dragging the map does nothing: in the controls settings, under Motion / Touch, set the touch provider to the
   emulator window instead of UDP.

The game picks the language by the console's setting, as always.

To remove the mod, delete the folder `ID` again. Saves work with and without the mod (checked in both directions). Saving
without the mod loses the EXP that Expert Mode held back (so use it up first), the chosen looks and the named monsters you have
met but not beaten.

To update the mod, make it again with the newest builder and put it in place of the old folder `ID`. Your saves and settings stay.

**Do not load an emulator save state from before an update.** Save states contain the game's code and the positions of its
files, so an older one crashes the game as soon as a menu opens. Load a normal save after installing or updating, then make
new save states.

## Known limits

- The full playthrough was of the European version in English. Its French, German, Italian and Spanish were checked in Azahar:
  menus, maps, quests, Colony 6 and Arts, but not the whole story.
- The American version was tried on a New 3DS, and in Azahar also in French and Spanish. Its program and files
  are the European ones but for small differences, and so is its mod. If something is wrong with it, please open an issue.
- "Keep Battle Music" is new in version 2.1. It was tested in Azahar with the American version and on a New 3DS, and it works, but not yet
  through the whole story. If the music does something odd, please open an issue.
- The Mac builders are made and started once on GitHub's Macs, but nobody has used them on their own Mac yet.
- The Japanese version is not supported.
- The words "Enhanced Edition" below the logo stay in English in every language.
- In some quests the target cannot be marked, because the game's data does not say where it is.
- A long quest name leaves no room for the area's name; the flag and arrow still show the way.

## For developers

- `tools/build_data.py GAME FOLDER` makes `romfs` for all languages of the game. This is what the patcher runs.
- `tools/build_code.py code.bin code.ips` makes `code.ips` from the decompressed program of update 1.1.0 (needs LLVM). `code.ips` only
  holds what differs from the game.
- `mod/EUR` and `mod/USA` hold `code.ips` and `checksums.txt` of the two versions. After a change, `checksums.txt` must be written
  again: one line "SHA-256 name" for `code.ips` and each file in `romfs`.
- The source and the new pictures are in `src`. The mod's own texts in all languages are in `src/texts.py` and `src/quest_text.py`; where a
  line of the game is only changed in part, just the changed words are there.
- The sources use the addresses of the European version 1.0.0, and `tools/version.py` turns them into those of update 1.1.0, European or
  American. The American program is the European one with 16 bytes less at one place.
- `builder/builder.py` is the window around `patcher.py`. `builder/make_builder.py` makes the programs for the release page;
  `.github/workflows/builder.yml` runs it on Windows, Linux and macOS.
- The colours of the menu look are in `tools/menu_look.py` and in the table `BLUE` of `tools/build_code.py`.

This is an unofficial fan project, not affiliated with or endorsed by Nintendo or Monolith Soft. Xenoblade Chronicles is a trademark
of Nintendo.
