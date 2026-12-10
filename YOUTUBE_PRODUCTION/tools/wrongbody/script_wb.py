"""Wrong Body S1E1: "I Woke Up as My School Bully". Original story, original characters.
python3 script_wb.py -> 01_PROJECTS/wrong_body_s1e1/wb_script_v2.json (v1 = first stand marks)

Line = (speaker, mode, text[, opts]). mode: s = spoken, t = inner thought.
opts: insert=<name> (full-frame 2D insert instead of the set), pose=<pose>, e=<expression>, who=[...] (on screen),
      sfx=<name>, wide=True.
Bodies: after the swap OWEN's mind is in Cole's body ("big") and COLE's mind is in Owen's body ("slim").
"""
import json, os

# set, camera, time, cast {name: mark}
SC = []


def scene(sid, st, cam, tod, cast, lines, music=None, title=None):
    SC.append(dict(id=sid, set=st, cam=cam, tod=tod, cast=cast, music=music, title=title,
                   lines=[dict(zip(("who", "mode", "text"), l[:3]), **(l[3] if len(l) > 3 else {})) for l in lines]))


O, C, M, D, T, H, K, U = "OWEN", "COLE", "MIA", "DANA", "TREY", "HALE", "OSEI", "RUTH"

# ---------------------------------------------------------------- 1. cold open
scene("S01", "flat", "couch", "night", {O: "couch"}, [
    (O, "t", "Ugh. My head.", dict(e="pain", sfx="groan")),
    (O, "t", "Why is my bed so lumpy?"),
    (O, "t", "This isn't my room.", dict(e="shock")),
    (O, "t", "Pizza boxes. Energy drinks. A hole punched in the wall.", dict(insert="hole_wall")),
], music="tense")
scene("S02", "flat", "couch", "night", {O: "couch", M: "hall"}, [
    (M, "s", "Cole? You didn't come home last night."),
    (O, "t", "Cole?", dict(e="shock")),
    (M, "s", "I'm sorry. I'm sorry. I didn't eat the last noodles, I promise.", dict(e="scared")),
    (M, "s", "Please don't yell."),
    (O, "s", "Hey. Hey, I'm not going to yell.", dict(e="worried")),
    (M, "t", "He always yells when he wakes up.", dict(e="scared")),
])
scene("S03", "flat", "mirror", "night", {O: "mirror"}, [
    (O, "t", "Bathroom. Mirror. Please be me.", dict(sfx="footsteps")),
    (O, "t", "No.", dict(insert="mirror_reveal", sfx="sting")),
    (O, "t", "No, no, no.", dict(insert="mirror_reveal")),
    (O, "t", "That's Cole Ramsey's face."),
    (O, "t", "Yesterday this guy shoved my head into a locker.", dict(insert="flash_locker")),
    (O, "t", "In front of the whole school.", dict(insert="flash_locker")),
    (O, "t", "And today... I am him.", dict(e="shock", sfx="boom")),
])
# ---------------------------------------------------------------- 2. the rules
scene("S04", "flat", "kitchen", "night", {O: "kitchen"}, [
    (O, "t", "Okay. Breathe. Think like a scientist."),
    (O, "t", "If I'm in Cole's body..."),
    (O, "t", "then who's in mine?", dict(e="worried")),
    (O, "t", "His phone. Forty missed calls."),
    (O, "t", "From... my number?", dict(insert="phone_calls", sfx="buzz")),
], music="tense")
scene("S05", "owen_room", "desk", "night", {C: "desk"}, [
    (C, "s", "Price! What did you do to me?!", dict(e="angry", pose="phone")),
    (C, "s", "I woke up with glasses. And a cardigan. A cardigan, Price!", dict(pose="phone")),
    (O, "s", "I didn't do anything. I woke up on your couch.", dict(insert="split_call")),
    (C, "s", "Then fix it!", dict(pose="phone", e="angry")),
    (O, "s", "I don't know how! Do you?", dict(insert="split_call")),
    (C, "t", "Of course he doesn't. Nobody knows.", dict(e="worried", pose="phone")),
    (C, "s", "Fine. Rules. You don't tell anybody.", dict(pose="phone")),
    (C, "s", "And you stay away from my sister.", dict(pose="phone", e="angry")),
    (O, "s", "Your sister is hungry, Cole.", dict(insert="split_call")),
    (C, "t", "...", dict(e="sad", pose="phone")),
    (C, "s", "There's rice. Top shelf.", dict(pose="phone", e="sad")),
    (C, "s", "And don't you dare touch my stuff.", dict(pose="phone")),
    (O, "s", "Then don't you dare upset my mom.", dict(insert="split_call")),
    (C, "t", "His mom made the bed. With me in it. Who does that?", dict(e="confused", pose="phone")),
])
scene("S06", "flat", "kitchen", "night", {O: "kitchen"}, [
    (O, "t", "Empty fridge. One egg. Half a bag of rice.", dict(insert="fridge")),
    (O, "t", "And this.", dict(sfx="paper")),
    (O, "t", "Final notice. Power off on Friday. One hundred eighty-six dollars.", dict(insert="notice")),
    (O, "t", "Cole wears two-hundred-dollar sneakers to school every day."),
    (O, "t", "And his fridge is empty?", dict(e="confused")),
])
# ---------------------------------------------------------------- 3. first morning
scene("S07", "flat", "kitchen", "dawn", {O: "stove"}, [
    (O, "t", "Okay. Egg fried rice. My mom's recipe.", dict(sfx="sizzle")),
    (O, "t", "One egg, stretched as far as it goes."),
    (O, "t", "Little bit of soy sauce. Little bit of love.", dict(e="happy", sfx="sizzle")),
], music="warm", title="DAY 1")
scene("S08", "flat", "table", "dawn", {O: "stove", M: "table"}, [
    (M, "t", "Cole is... cooking?", dict(e="confused")),
    (M, "t", "Cole never cooks. Cole eats my cereal and slams the door."),
    (O, "s", "Morning. You hungry?", dict(e="happy")),
    (M, "s", "Is that for me?", dict(e="scared")),
    (O, "s", "All of it. Eat slow, it's hot."),
    (M, "s", "You're not gonna take it back?"),
    (O, "s", "Why would I take it back?", dict(e="sad")),
    (M, "t", "Last time he took it back and laughed.", dict(e="sad")),
    (O, "t", "What did you do to this kid, Cole?", dict(e="angry")),
    (M, "s", "It's so good. It's really, really good!", dict(e="happy", sfx="cute")),
    (M, "s", "Cole, you have some too."),
    (O, "s", "I already ate.", dict(e="happy")),
    (O, "t", "I haven't eaten. But she needs it more."),
])
scene("S09", "flat", "door", "dawn", {D: "door", O: "doorin"}, [
    (D, "s", "I'm home.", dict(sfx="door", e="tired")),
    (D, "t", "Twelve-hour shift. My feet are on fire.", dict(e="tired")),
    (D, "t", "Wait. The dishes are done.", dict(e="confused")),
    (D, "t", "And Cole is awake before noon?"),
    (O, "s", "Hi, Mrs. Ram-- Hi, Mom.", dict(e="worried")),
    (O, "s", "I saved you some rice. It's not much."),
    (D, "s", "What do you want, Cole?", dict(e="tired")),
    (O, "s", "Nothing. You must be tired. Sit down."),
    (D, "t", "Last time he was nice, he wanted forty dollars for a game.", dict(e="tired")),
    (D, "t", "Don't get your hopes up, Dana."),
    (D, "s", "I'm going to bed. Don't break anything.", dict(sfx="door")),
    (O, "t", "She didn't even look at me.", dict(e="sad")),
    (O, "t", "Okay. I guess Cole earned that.", dict(e="sad")),
])
scene("S09b", "kids_room", "bed", "day", {O: "floor"}, [
    (O, "t", "Mia's room. Crayons everywhere.", dict(e="neutral")),
    (O, "t", "A drawing on the wall. 'My family.'", dict(insert="mia_drawing")),
    (O, "t", "Mom, in a nurse hat. Mia, holding a balloon.", dict(insert="mia_drawing")),
    (O, "t", "And a black scribble with horns and sharp teeth.", dict(insert="mia_drawing")),
    (O, "t", "Underneath, in purple crayon: 'Cole.'", dict(insert="mia_drawing", sfx="sting")),
    (O, "t", "She's seven. And she draws her brother as a monster.", dict(e="sad")),
    (O, "t", "Okay, Cole. Let's fix your reputation.", dict(e="angry")),
])
scene("S09c", "street", "run", "dawn", {O: "center"}, [
    (O, "t", "Step one. This body.", dict(e="tired", sfx="footsteps")),
    (O, "t", "Cole looks strong. But he lives on chips and energy drinks."),
    (O, "t", "Half a mile and my lungs are on fire.", dict(e="pain")),
    (O, "t", "In my body, I ran every morning before school.", dict(e="tired")),
    (O, "t", "Fine. We go slow. Every day a little farther.", dict(e="neutral")),
    (O, "t", "Water instead of soda. Bed before two a.m.", dict(e="neutral")),
    (O, "t", "If I'm stuck in here, I'm taking care of it.", dict(e="happy")),
])
# ---------------------------------------------------------------- 4. school
scene("S10", "corridor", "wide", "day", {O: "center"}, [
    (O, "t", "Walking into school as Cole Ramsey.", dict(sfx="school")),
    (O, "t", "Everyone moves out of the way. Like I'm a shark.", dict(wide=True)),
    (O, "t", "A kid just dropped all his books. Because I looked at him."),
    (O, "t", "Is this what Cole feels every day?", dict(e="worried")),
], music="school", title="SCHOOL")
scene("S11", "corridor", "lockers", "day", {T: "left", C: "locker"}, [
    (T, "s", "Yo, look who's here. Price.", dict(e="smirk")),
    (C, "t", "Trey. My best friend. Who's now about to shove me.", dict(e="worried")),
    (T, "s", "Cole! Perfect timing. Want to do the locker thing again?", dict(e="smirk")),
    (C, "t", "Oh no. The locker thing. That was my thing.", dict(e="scared")),
])
scene("S12", "corridor", "lockers", "day", {T: "left", C: "locker", O: "right"}, [
    (O, "s", "Leave him alone, Trey.", dict(e="angry")),
    (T, "s", "What?", dict(e="confused")),
    (O, "s", "I said leave him alone. Go to class.", dict(e="angry")),
    (T, "s", "Whatever, man. You're being weird.", dict(e="confused", sfx="footsteps")),
    (C, "t", "He saved me. As me. From my own best friend.", dict(e="confused")),
    (C, "s", "I didn't need your help.", dict(e="angry")),
    (O, "s", "I know. I didn't need a locker in my face either.", dict(e="sad")),
    (C, "t", "...Fair.", dict(e="sad")),
])
scene("S13", "classroom", "front", "day", {H: "board", O: "desk"}, [
    (H, "s", "Ramsey. Since you're awake for once.", dict(e="smirk")),
    (H, "s", "Question four. Solve for x.", dict(insert="board_x")),
    (H, "t", "Here comes the shrug. Every single time.", dict(e="tired")),
    (O, "s", "x equals seven. You divide both sides by three first.", dict(e="neutral")),
    (H, "s", "...That's correct.", dict(e="shock")),
    (H, "t", "Twelve years teaching, and Cole Ramsey just showed his work.", dict(e="shock")),
    (O, "t", "Oops. Cole doesn't know algebra. Note to self.", dict(e="worried")),
])
scene("S13b", "cafeteria", "table", "day", {O: "table", T: "stand"}, [
    (O, "t", "Lunch. Cole's lunch is... nothing. A bag of chips.", dict(e="neutral", sfx="school")),
    (O, "t", "The kid who dropped his books is eating alone.", dict(e="sad")),
    (O, "s", "Hey. You want half? Sorry about this morning.", dict(e="happy")),
    (T, "s", "Bro. Are you sick or something?", dict(e="confused")),
    (T, "s", "You stood up for Price. You did math. Now you're sharing chips?", dict(e="confused")),
    (O, "s", "Maybe I'm just tired of being a jerk, Trey.", dict(e="neutral")),
    (T, "t", "Something's wrong with him. Cole doesn't get tired of anything.", dict(e="angry")),
    (T, "s", "The whole school's talking about you, man.", dict(e="smirk")),
    (O, "t", "Good. Let them talk.", dict(e="happy")),
])
# ---------------------------------------------------------------- 5. park talk
scene("S14", "park", "bench", "dusk", {C: "bench_l", O: "bench_r"}, [
    (C, "s", "Your mom made me pancakes.", dict(e="confused")),
    (C, "s", "With a smiley face. Out of blueberries.", dict(e="confused")),
    (O, "s", "She does that.", dict(e="happy")),
    (C, "s", "Then she asked about my day. Twice.", dict(e="sad")),
    (C, "s", "Nobody asks about my day.", dict(e="sad")),
    (O, "s", "Cole. Where's your dad?", dict(e="worried")),
    (C, "s", "Left two years ago. Took the car and the savings.", dict(e="sad")),
    (C, "s", "Mom works nights now. I'm supposed to watch Mia.", dict(e="sad")),
    (O, "s", "And the power bill?"),
    (C, "s", "I was gonna fix it.", dict(e="angry")),
    (O, "s", "How?", dict(e="neutral")),
    (C, "s", "...I don't know.", dict(e="sad")),
    (O, "s", "And the sneakers?"),
    (C, "s", "Fakes. Twelve bucks online. Taped up inside.", dict(e="sad", insert="sneakers")),
    (C, "s", "If you look tough, nobody asks why your lunch is empty.", dict(e="sad")),
    (O, "t", "For two years, I thought Cole Ramsey had everything.", dict(e="sad")),
    (O, "t", "He was hiding the same way I was. Just louder."),
], music="sad", title="DAY 1, EVENING")
scene("S14b", "owen_room", "door", "night", {C: "desk", U: "door"}, [
    (U, "s", "Owen, honey? I made cocoa. Can I come in?", dict(e="happy", sfx="knock")),
    (C, "t", "She knocks. She actually knocks before she comes in.", dict(e="confused")),
    (U, "s", "You were quiet at dinner. Is it the boy at school again?", dict(e="worried")),
    (C, "t", "The boy at school. She means me.", dict(e="sad")),
    (C, "s", "Mom. Is that boy... really bad?", dict(e="sad")),
    (U, "s", "I think he's a boy nobody is looking after.", dict(e="sad")),
    (U, "s", "Hurt people hurt people, honey. It's not an excuse. But it's a reason.", dict(e="neutral")),
    (C, "t", "Nobody has ever said anything nice about me. Not even my teachers.", dict(e="cry")),
    (U, "s", "Drink your cocoa before it gets cold. Love you.", dict(e="happy", sfx="door")),
    (C, "t", "Love you. She just says it. Like it's easy.", dict(e="cry")),
])
# ---------------------------------------------------------------- 6. talent
scene("S15", "kids_room", "bed", "night", {O: "floor", M: "bed"}, [
    (M, "s", "Cole? Can you read me a story?", dict(e="scared")),
    (O, "s", "Better. I'll draw you one.", dict(e="happy", pose="draw")),
    (O, "t", "In my real life, I draw comics. I never showed anyone.", dict(pose="draw")),
    (O, "t", "Cole's hands are shaky. But they'll do.", dict(pose="draw", sfx="pencil")),
    (O, "s", "Once upon a time, there was a hero named Captain Mia.", dict(insert="comic_1")),
    (M, "s", "That's me!", dict(e="happy", sfx="cute")),
    (O, "s", "She could fly. And she was never, ever hungry.", dict(insert="comic_1")),
    (M, "s", "Does Captain Mia have a big brother?", dict(e="happy")),
    (O, "s", "She does. He used to be a monster.", dict(insert="comic_2")),
    (O, "s", "But he's trying to be a hero now.", dict(insert="comic_2")),
    (M, "t", "I like this Cole.", dict(e="happy")),
    (M, "s", "Can I keep it?", dict(e="happy")),
    (O, "s", "It's yours.", dict(e="happy")),
], music="warm", title="DAY 2")
scene("S16", "flat", "couch", "night", {O: "couch"}, [
    (O, "t", "Four days until the power goes off.", dict(e="worried")),
    (O, "t", "I can't get a job by Friday. I'm seventeen."),
    (O, "t", "But I can draw.", dict(e="happy")),
    (O, "t", "Panelly. The comic app. Account name: Captain Mia.", dict(insert="app_post")),
    (O, "t", "Title: My little sister thinks I'm a monster.", dict(insert="app_post")),
    (O, "t", "Post.", dict(insert="app_post", sfx="click")),
    (O, "t", "Eleven views. Okay. Go to sleep, Owen.", dict(e="tired", insert="app_views_low")),
])
scene("S17", "flat", "couch", "day", {O: "couch"}, [
    (O, "t", "My phone won't stop buzzing.", dict(sfx="buzz")),
    (O, "t", "Four hundred eighty thousand views?!", dict(insert="app_views_high", sfx="sting")),
    (O, "t", "Comments. Hundreds of them.", dict(insert="app_comments")),
    (O, "t", "'This made me call my brother.' 'Draw my family, I'll pay.'", dict(insert="app_comments")),
    (O, "t", "Forty dollars a portrait. Twelve orders already.", dict(insert="app_orders", sfx="cash")),
    (O, "t", "That's four hundred eighty dollars.", dict(e="shock")),
    (O, "t", "The lights stay on.", dict(e="happy")),
], music="rise", title="DAY 3")
scene("S17b", "flat", "door", "day", {T: "door", O: "doorin"}, [
    (T, "s", "Cole! Let's go. The mall. Same as always.", dict(e="smirk", sfx="knock")),
    (O, "t", "Same as always. Cole fills his pockets and walks out.", dict(e="worried")),
    (O, "s", "I'm not going, Trey.", dict(e="neutral")),
    (T, "s", "You're kidding. You've been weird all week.", dict(e="angry")),
    (O, "s", "I've got work. Twelve portraits to draw.", dict(e="neutral")),
    (T, "s", "Portraits. You.", dict(e="confused")),
    (T, "t", "Captain Mia. Everyone at school shares that comic. No way...", dict(e="confused")),
    (T, "s", "Whatever, man. Call me when you're normal again.", dict(e="angry", sfx="door")),
    (O, "t", "Sorry, Cole. I think your normal just changed.", dict(e="happy")),
])
# ---------------------------------------------------------------- 7. mom
scene("S18", "flat", "door", "dawn", {D: "door", O: "doorin"}, [
    (D, "s", "Cole. What is this?", dict(e="angry", insert="notice_paid", sfx="paper")),
    (D, "s", "Paid in full. One hundred eighty-six dollars.", dict(insert="notice_paid")),
    (D, "s", "Where did you get this money?", dict(e="angry")),
    (D, "t", "Please don't let it be stolen. Please. Not again.", dict(e="sad")),
    (O, "s", "I earned it, Mom. Look.", dict(e="worried", pose="phone")),
    (O, "s", "I drew comics. People pay me for portraits.", dict(insert="app_orders")),
    (D, "s", "You... drew?", dict(e="confused")),
    (O, "s", "This one's for you. I didn't post it.", dict(insert="comic_mom")),
    (D, "t", "It's me. Asleep at the kitchen table. Still in my scrubs.", dict(insert="comic_mom")),
    (D, "t", "'My mom's real superpower: she never stops.'", dict(insert="comic_mom")),
    (D, "s", "Baby...", dict(e="cry")),
    (D, "s", "When did you start seeing me?", dict(e="cry")),
    (O, "t", "I didn't. Cole never did. But I see you now.", dict(e="sad")),
    (O, "s", "I'm sorry, Mom. For all of it.", dict(e="sad")),
    (D, "s", "Thank you, sweetheart.", dict(e="cry")),
    (D, "t", "My boy came back.", dict(e="cry")),
], music="sad", title="DAY 4")
scene("S18b", "flat", "table", "night", {D: "table2", O: "table"}, [
    (D, "s", "I made tea. Sit with me a minute.", dict(e="happy")),
    (D, "s", "You used to draw all the time, you know. When you were five.", dict(e="happy")),
    (D, "s", "Dinosaurs on every wall. Your dad hated it. I loved it.", dict(e="sad")),
    (D, "s", "After he left, you stopped. You stopped everything.", dict(e="sad")),
    (O, "t", "So Cole drew too. Before it all broke.", dict(e="sad")),
    (O, "s", "Maybe I'll start again.", dict(e="happy")),
    (D, "s", "I'd like that. I'd like that a lot.", dict(e="happy")),
    (D, "t", "First time in two years he's sat at this table with me.", dict(e="cry")),
])
scene("S18c", "owen_room", "desk", "night", {C: "desk"}, [
    (C, "t", "Price's drawer. Notebooks. Dozens of them.", dict(e="neutral", sfx="paper")),
    (C, "t", "Comics. Really good comics.", dict(e="shock")),
    (C, "t", "And one about a big kid who shoves a small kid into a locker.", dict(insert="comic_locker")),
    (C, "t", "He drew me as a giant with no face.", dict(insert="comic_locker", sfx="sting")),
    (C, "t", "That's what I am to him. A shape with no face.", dict(e="cry")),
    (C, "t", "He never showed anyone. Not even his mom.", dict(e="sad")),
])
# ---------------------------------------------------------------- 8. shop
scene("S19", "shop", "counter", "day", {K: "counter", O: "aisle", M: "aisle2"}, [
    (K, "s", "Ramsey. Hands where I can see them.", dict(e="angry", sfx="bell")),
    (O, "t", "Mr. Osei. Cole stole from him for a year.", dict(e="worried")),
    (O, "s", "Sneakers for her. Size twelve kids. The real ones.", dict(e="neutral")),
    (M, "s", "The pink ones?!", dict(e="happy", sfx="cute")),
    (O, "s", "And this. For the candy bars I took. Every one of them.", dict(insert="cash_counter", sfx="cash")),
    (K, "t", "In twenty years, no kid has ever come back to pay.", dict(e="shock")),
    (K, "s", "...Keep the change for the little one.", dict(e="happy")),
    (M, "s", "They fit! They actually fit!", dict(e="happy", sfx="cute")),
    (O, "t", "Her old ones were two sizes too small. She never said a word.", dict(e="sad")),
], music="warm", title="DAY 5")
# ---------------------------------------------------------------- 9. the turn
scene("S20", "flat", "door", "night", {C: "door", O: "doorin"}, [
    (C, "s", "Price. We need to talk.", dict(sfx="knock", e="worried")),
    (O, "t", "My own face. Standing at Cole's door.", dict(e="shock")),
    (C, "s", "I found something in your comic folder. An old story about two kids who swap.", dict(e="worried")),
    (C, "s", "Same lightning storm. Same night. Same bus stop.", dict(insert="comic_swap")),
    (C, "s", "I think we can switch back. Friday night.", dict(e="neutral")),
    (O, "t", "Friday. Two days.", dict(e="worried")),
    (O, "t", "Five days ago I would have given anything to get out of this body.", dict(e="sad")),
    (O, "t", "Now Mia sleeps with her new shoes on. Dana smiles when she comes home.", dict(insert="mia_shoes")),
    (C, "s", "But there's a problem.", dict(e="sad")),
    (C, "s", "When we switch back, they'll get the old me.", dict(e="sad")),
    (C, "s", "The guy who yells. The guy who takes the rice back.", dict(e="cry")),
    (C, "s", "So teach me.", dict(e="cry")),
    (O, "s", "Teach you what?", dict(e="confused")),
    (C, "s", "How to be him. The brother she sees now.", dict(e="cry")),
], music="tense", title="DAY 5, NIGHT")
scene("S21", "flat", "door", "night", {C: "door", O: "doorin"}, [
    (O, "s", "Okay. Lesson one.", dict(e="happy")),
    (O, "s", "One egg. Half a bag of rice. And you share it.", dict(e="happy")),
    (C, "s", "That's it?", dict(e="confused")),
    (O, "s", "That's the hardest one.", dict(e="happy")),
    (O, "t", "Two days. Two days to teach a bully how to be a brother.", dict(wide=True)),
    (O, "t", "And somewhere in my real house, my mom just made pancakes for the wrong kid.", dict(e="worried")),
    (O, "t", "What happens if one of us doesn't want to switch back?", dict(e="worried", sfx="boom")),
], music="tense")
scene("S22", "flat", "end", "night", {}, [
    (O, "t", "Part two. Friday night.", dict(insert="end_card")),
])

TITLE = "I Woke Up as My School Bully"

if __name__ == "__main__":
    words = sum(len(l["text"].split()) for s in SC for l in s["lines"])
    n = sum(len(s["lines"]) for s in SC)
    out = os.path.join(os.path.dirname(__file__), "..", "..", "01_PROJECTS", "wrong_body_s1e1", "wb_script_v2.json")
    if os.path.exists(out):
        raise SystemExit(f"{out} exists (never overwritten)")
    for i, sc in enumerate(SC, 1):
        sc["id"] = f"S{i:02d}"
    json.dump(dict(title=TITLE, scenes=SC), open(out, "w"), indent=1, ensure_ascii=False)
    print(len(SC), "scenes", n, "lines", words, "words, est", round(words / 175 * 60), "s")
