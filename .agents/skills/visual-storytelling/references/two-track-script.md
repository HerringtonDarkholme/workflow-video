# The two-track script

Write what the audience hears beside what it sees happening. The visual track is designed with
the narration as part of the script, not drawn afterwards to accompany it.

## Format

Open each stretch with its metaphor mapping, its look, its objects and its compositions, then
one row per visual change:

```markdown
## <stretch name>  (<unit ids>)

World: <the metaphor world>. <idea> = <object>. <idea> = <object>. ...
Objects: <every prop on screen, each polished before animating>.
Compositions: <e.g. Microscope → World → Character → Comparison>.

| Cue word | Hear | See | Camera | Sound |
| --- | --- | --- | --- | --- |
| <spoken word that starts the change> | "<narration>" | <objects and what they do> | <move + reason> | <effect, sparingly> |
```

- **Cue word:** the spoken word that starts the change, so re-recorded lines move their visuals.
- **See:** objects and what they do, in the metaphor's terms; never "a box labelled X appears".
- **Camera:** the move and its reason: reveal, follow, focus or jolt.
- **Sound:** an effect that marks a state change, sparingly.

Then read the See column alone, top to bottom. It should tell the story without the Hear column.

## Example: what dies with a process (systems)

World: the workshop. Process = a worker at a station. Memory = what she holds. Code = the
recipe card. Database = a filing cabinet. Log = a notebook.
Objects: recipe card, bookmark, parcel, receipt, index cards, claim ticket, filing cabinet,
folder, notebook, station.
Compositions: Microscope → World → Character → World → Microscope → Character.

The slide version was a headline ("Progress lives in memory"), a card listing five words, a code
panel and a statement.

| Cue word | Hear | See | Camera |
| --- | --- | --- | --- |
| (start) | "Start with an ordinary function." | the recipe card | close |
| runs | "While it runs," | a worker pops up at a lit station; a bookmark lands on line 1 | pull back |
| arguments | "the arguments," | a parcel `order-42` flies off line 1 into her hands | push toward her |
| local | "the local variables," | the bookmark drops to line 2; a receipt flies off it | |
| call stack | "the call stack," | two index cards settle over her head | |
| promise | "the promise it's waiting on," | the bookmark reaches line 3; a claim ticket flies off, its clock turning | |
| line it | "and the line it has reached." | the bookmark flares | |
| dies | "If the process dies," | a jolt; she burns away into stardust | jolt, push in |
| all of that | "all of that goes with it." | everything she held drops and fades; the station goes dark; the recipe stays | |
| back to | "Back to the order from the opening." | a filing cabinet across the room | pull back wide |
| database | "The order row is in the database," | spotlight; the drawer opens; folder `order-42` rises | track to it |
| survives | "so it survives." | a check on the folder | |
| doesn't survive | "What doesn't survive is the progress..." | the empty station: dashed outlines where each thing was | track back |
| unless | "Unless you wrote it down yourself," | a notebook on the floor opens: blank | push in |
| charge already | "nothing says the charge already happened," | "?" over the receipt's outline and line 2 | pull back |
| restart | "Restart the service," | a new worker pops up, hands empty; the bookmark is back on line 1 | push in |
| no idea | "and it has no idea what it already did." | she startles; the bookmark heads for the charge again | push in |

See column alone: a worker takes things off a recipe, dies, drops them; the filed folder
survives; the notebook is blank; a newcomer starts over and heads for the charge again.

## Example: a hash map lookup (data structures)

World: a coat check. Map = the cloakroom. Key = the guest's name. Hash = the clerk's quick sum
of the name's letters. Bucket = a numbered hook. Value = the coat. Collision = two coats on one
hook.
Objects: the counter, a rail of numbered hooks, coats, claim tickets, the clerk (the host).
Compositions: World → Microscope → Character → Comparison.

| Cue word | Hear | See | Camera |
| --- | --- | --- | --- |
| (start) | "A hash map is a coat check." | a cloakroom: a counter, a long rail of numbered hooks | wide |
| key | "You hand over a key," | a guest's name card slides across the counter | push in |
| hash | "it's hashed to a number," | the clerk taps the letters; a number pops up: 37 | |
| straight | "and the value goes straight to that slot." | the coat flies along the rail and lands on hook 37 | track the coat |
| lookup | "Looking it up is the same trip," | another card, the same 37, the clerk walks straight to it | |
| no search | "no searching." | the other hooks stay dark; only 37 lights | pull back |
| collide | "Unless two keys collide." | a second coat flies to 37 and hangs over the first | snap in |
| chain | "Then the slot keeps a short list," | the two coats hang on a small chain; the clerk checks the tag on each | |
| slower | "and the lookup gets a little slower." | the clerk's walk gains a step; a stopwatch ticks once more | Comparison: one hook vs a crowded hook |

See column alone: names turn into numbers that point straight at a hook, until two coats share
one.
