# APW editing playbook (v5)

House rules for every long film and Short, distilled from how top explainer channels (Johnny Harris, Vox, RealLifeLore, Wendover, Caspian Report) build their edits, adapted to our engine.

## Pacing
- New visual idea every 3–6 s. Never hold a static frame more than 8 s: add a camera drift, a light sweep or a reveal.
- Cut on the voice: a visual change lands on the stressed word ("China", "$31 billion"), not between sentences.
- Pattern interrupts every 45–60 s: stamp, glitch, music drop, full-screen kinetic words.
- Open with the strongest artefact (the document, the map, the number), not a logo.

## Maps (engine: apw.Map + pro.Lift/Flow)
- Fly in, hold, tilt: zoom to the region, hold 1–2 s, then add 25–40° tilt and a slight rotation during the hold.
- Spotlight: dim everything else and *raise* the subject country (pro.Lift): shadow, rim light, one light sweep.
- Flows, not lines: trade and money move as particle streams whose width equals the share (pro.Flow), labelled with the number.
- Declutter: no labels except the 2–3 places the narration names. Labels never overlap (QA every map frame).
- Every map move gets a sound: map_zoom on fly-ins, whoosh_hi on line draws, shimmer on spotlight.

## Text (engine: pro.words, pro.odometer, pro.lower3, pro.letter)
- Kinetic words: 3–6 words per screen, each sliding up from a mask, one highlighter swipe on the key word.
- Numbers roll (odometer) and the unit slams in on a boom. Always state the unit and period underneath.
- Lower thirds: small, bottom-left, kicker tab plus one line, wipe on/off. Never more than 2 lines.
- Documents: rebuild them as a typed sheet with highlights and redactions, and *label it an illustration of reported terms*. Never imitate a real letterhead.

## Footage and photos
- Show the exact place or thing named whenever a licensed photo or clip exists; label generic or file footage as such.
- Stills always move: 3D push and pan (pro.parallax), plus a light sweep or leak at most once.
- People named in the script: name card in our style. The editor drops the free-licensed portrait in during the final edit (insert list supplied).

## Transitions
- Whip-pan with motion blur between scenes in different places (pro.whip) plus a whoosh 0.15 s before the cut.
- Glitch plus stamp only for "leak", "breaking" and "exposed" beats. Hard cuts everywhere else.

## Sound
- Score is composed to the film (apw/score.py), one mood per chapter: investigate, tension, dark, drive, hope.
- Music ducks to about -21 dB under the voice and comes back to about -9 dB in gaps. Drop it out for 0.3–1 s before a punchline.
- SFX kit (apw/sfx2.py): whoosh, whoosh_hi, map_zoom, riser, boom, sub_drop, stamp, glitch, type_tick, paper, pop, counter_tick, shimmer, reverse_swell.
- Every hit has a lead-in: a riser or reverse swell into each boom.
- Final master -14 LUFS, true peak -1.5 dB.

## Voice
- Voice chain (apw/master_vo.sh): high-pass 75 Hz, -2.5 dB at 220 Hz, +2.5 dB at 3.2 kHz, air shelf, de-esser, 3:1 compression, limiter.
- Speed 0.97 for long films and 1.08 for Shorts. Pauses: 0.35 s between sentences, 0.8 s before chapter turns.
