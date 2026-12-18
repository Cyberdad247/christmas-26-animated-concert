from pathlib import Path
import re
src=[list(map(str.strip,s.split('|')[1:-1])) for s in Path('CONCERT-DESIGN.md').read_text().splitlines() if re.match(r'^\| S\d+ ',s)]
beats="""Can the host count an entire town before the doors open?|Track the clipboard past the two crews. A flake lands on the last blank square. Mr. G ticks it off.|Mr. G — Snow? Present. Unfortunately.
Can four technicians make a street quiet?|Lock three lanterns above three faders. Cut the power. A bow answers in silver while every fader stays down.|Denim — Violin gets the street. We’re on standby.
Which way should Maya wave?|Pan with the rehearsed wave. Hold after everyone turns back. A mitten appears in the one dark window.|Ife — Everybody, follow the little hand.
Will the stage manager go back to playing the villain?|Push toward the clipboard in front of his face. The puppy deposits keys on the blank signature line.|Mr. G — My assistant has accepted the part on my behalf.
Will the globe clear the roofs?|Sight down Chloe’s megaphone. Maya folds the calculation into a wedge that stops the table wobbling. The globe clears by a whisker.|Chloe — Clearance? Maya — One napkin.
How many bells make a sleigh safe?|Dolly past identical harnesses. Stop on the one silent sleeve. Jide straightens it and sets off the whole row.|Tayo — One blessing. Two blessings. That one’s a tambourine.
Where does the party go when the amps leave?|Follow a road case past the last lamp. It turns around to reveal a hearth. A window comes alive where the speaker stood.|Vizion — We’ve heard the block. Let’s hear a house.
Can the crew match the storm’s red cue?|Frame the wrong gels across the lens. Lower them one at a time. The light changes after the last one leaves.|Ife — Ask him next time. He’s standing right here.
Can three gowns and three crowns fit behind one screen?|Hold on three distinct shadows. A crown appears above the screen, then a second hand calmly levels it.|Gold — We were never worried. The screen was.
What did Mr. G just authorize?|Insert on the stamp. Pull focus to a curved peppermint hook stealing the form from frame.|Mr. G — I need a smaller stamp and a longer pause.
Whose footwork survives rehearsal?|Start on Ife’s shoes. Grandma adds one heel tap. Widen on the third pass to show even the furniture sliding with her.|Ife — From the top. Grandma’s top.
Can two exes avoid each other in the same doorway?|Mirror their shoulders on either side of the split. Both turn to check Julián’s baton and meet eyes in the mirror.|Julián — Beautiful. Now avoid each other in harmony.
Does last December get to keep the room?|Carry the neon out past a velvet door. Mr. G flips the garage sign and smooths a single wrinkle with his sleeve.|Vizion — You can visit a memory. You don’t owe it rent.
Who can hold the sky steady?|Follow the fader to the falling aurora. A fur-trimmed cuff enters from the edge and lifts the sky with one finger.|Denim, very softly — She’s good.
Who is the second glass for?|Keep the camera on the table after the crew leaves. Julián nudges the second glass a centimeter. Leave the chair empty.|Mr. G, whispering — Standby… nothing. Just standby.
Can Julián conduct Grandma’s two-step?|Track the baton in three. Cut to two heels. On the next pass he slips the baton into his pocket and claps.|Grandma — Look at that. You brought two perfectly good hands.
Can the dolly dance too?|Move in two groups of three. One chandelier candle lights early. Ife gives it a look. It goes out and tries again.|Ife — Glide, glide, yes. Even you, little candle.
How can a dark town put on dawn?|Start with dead monitors. Follow one red work light to Mr. G’s paper cues. TRI steadies the count. Maya passes the light house to house. Give the final cue room.|Mr. G — Standby dawn.
Does Gray have to choose a color?|Show the bright swatches from Gray’s side. He chooses his own sleeve. The twins stick BEFORE on it without covering his hand.|Gray — I like this one. Julián — Keep it. Let’s see where it goes.
Will the young drummer be heard in the cathedral?|Start at the African American boy’s eye level. Follow a single stroke to a candle. Hold his smile before the choir asks for another.|Vizion — That’s not a sound check. That’s the show.
What grew between the two songs?|Match the notch and grip of the sticks from the altar. Pull back on the older drummer. The crew straightens too soon, then sinks an inch.|Mr. G — Knights standing? That’s not until the verse.
Will the neighbors complain about the jazz?|Track a door opening a crack. Each new door reveals another listener. An unplugged clock keeps time behind Grandma.|Grandma — Cider. For the acoustics.
Who is allowed to touch the empty chair?|Revisit the angle from S14. Chloe bars everyone, then quietly turns the chair toward the door. Jide follows its sightline.|Chloe, lowering the megaphone — Leave a way in.
What stays after the set comes down?|Reverse the opening clipboard move. Pass the extra light to the reindeer crew, see Mr. G’s new label, then hold on the open control-room door.|Vizion — Dreams don’t come true. Visions do.""".splitlines()
assert len(beats)==len(src)==24
out=['# Christmas 26 • Backstage transitions','1vizionrecords · Made by Invisioned Marketing Inc.','These proposed inserts preserve the design order and slot lengths. Dialogue is a short performance cue. Use it in place of an existing beat of equal length. Keep dialogue and effects separate from the song masters. Times are local to each skit. S01 has a rendered animatic. The other entries are staging notes.']
for i,((slot,where,cast,orig,handoff,dur),line) in enumerate(zip(src,beats)):
 q,cam,dial=line.split('|');m,s=map(int,dur.split(':'));t=60*m+s
 out.extend([f'## S{i:02} • {where} • {dur}',cast,f'**0–{t//4}s · Setup** — {q}',f'**{t//4}–{t*3//4}s · Reversal** — {cam}',f'**{t*3//4}–{t-4}s · Performance cue** — {dial}',f'**{t-4}–{t}s · Handoff** — {handoff}'])
Path('Christmas26-Backstage.md').write_text('\n\n'.join(out))
