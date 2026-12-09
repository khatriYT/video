"""Builds the airport script: 01_PROJECTS/zombie_airport_s1e4/airport_scenes_v1.json + AIRPORT_SCRIPT_v1.md
(never overwrites). Each scene: (chapter, day, type, narration, shows, onscreen, sfx, music, sources).
Facts checked 2026-12-09 by web search. The source pages themselves are blocked from this machine, so each claim
says no more than the search results quoted; sources are listed for the owner to spot-check."""
import json
import os

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../01_PROJECTS/zombie_airport_s1e4")
SOURCES = {
    "F1": {"claim": "Mehran Karimi Nasseri, an Iranian refugee, lived in Terminal 1 of Charles de Gaulle Airport, Paris, from 1988 until 2006 (about 18 years); his story loosely inspired Steven Spielberg's 2004 film The Terminal (SBS News / AP; Wikipedia)",
           "url": "https://www.sbs.com.au/news/article/iranian-refugee-who-inspired-the-terminal-film-dies-inside-paris-airport-where-he-lived-for-18-years/19z06z9zi",
           "url2": "https://en.wikipedia.org/wiki/Mehran_Karimi_Nasseri"},
    "F2": {"claim": "A runway's number is its magnetic heading rounded to the nearest 10 degrees with the last zero dropped; the two ends differ by 180 degrees, so a runway pointing 270 is 27 and its other end is 09 (AOPA; Pilot Institute)",
           "url": "https://aopa.org/news-and-media/all-news/2018/june/flight-training-magazine/what-am-i-runway-markings",
           "url2": "https://pilotinstitute.com/runway-numbers/"},
    "F3": {"claim": "When radio cannot be used, the control tower signals aircraft with a light gun; to an aircraft in flight a steady green light means cleared to land and a flashing red light means airport unsafe, do not land; pilots acknowledge by rocking their wings in daylight (FAA light gun chart; SKYbrary)",
           "url": "https://www.faa.gov/airports/runway_safety/publications/ATC-Light-Gun-Signals-for-Pilots.pdf",
           "url2": "https://skybrary.aero/articles/light-and-pyrotechnic-signals"},
    "F4": {"claim": "Flight recorders ('black boxes') are painted bright orange so they can be easily found after an accident (Australian Transport Safety Bureau)",
           "url": "https://www.atsb.gov.au/node/11578"},
    "F5": {"claim": "Chicago O'Hare was built on a site called Orchard Field (Orchard Place); the city renamed it O'Hare International Airport in 1949 but its code ORD, from ORcharD, did not change (Chicago Department of Aviation via Loyola University Chicago; Wikipedia)",
           "url": "https://luc.edu/eminent-domain/siteessays/bensenvilleil/orchardfieldtooharefield",
           "url2": "https://en.wikipedia.org/wiki/O%27Hare_International_Airport"},
    "F6": {"claim": "European (EASA) aerodrome rules: the rescue and firefighting service should achieve a response time not exceeding three minutes, with an operational objective of two minutes, to any point of each operational runway, under optimum visibility and surface conditions (EASA AMC5 ADR.OPS.B.010(a)(2))",
           "url": "https://www.easa.europa.eu/en/node/144541"},
}
CHAR = {"hero": "you: traveller in a grey hoodie, red scarf, backpack, trying to catch a flight home",
        "ines": "Captain Ines Duarte, 50s, airline pilot: white shirt, black tie, four gold stripes on the shoulders, grey bun; calm and exact",
        "omar": "30s, baggage handler: orange hi-vis vest with silver stripes, ear defenders round his neck, short beard; jokes, knows every tunnel",
        "zoe": "11, flying alone: purple raincoat, 'unaccompanied minor' pouch on a lanyard, two puff bunches; quiet and brave"}

S = [
# ---- hook (day 29, night)
("Hook: Day 29", 29, "hook", "Day twenty-nine. Four hundred of the dead are pressed against the glass at Gate Fourteen of Kestrel Bay Airport.", "Close-up through the gate window: the dead pressed on the glass, the dark apron behind them", ["400"], ["glass creak", "groans"], "Z1 dread drone", []),
("Hook: Day 29", 29, "hook", "A rescue plane is coming at dawn. But the radio is dead, and its pilot has no idea whether it's safe to land.", "Night runway from the terminal: runway lights off, the control tower dark against the stars", [], ["jet far"], None, []),
("Hook: Day 29", 29, "hook", "The only way to tell him is a lamp at the top of a tower full of the dead. Twelve hours. Four people. One runway.", "The four survivors in the dark ops room, looking up at the tower through the window", ["12 HOURS"], ["heartbeat"], None, []),
("Day 0: the delay", 0, "story", "Twenty-nine days ago, you were only trying to catch a plane home.", "Day: hero walks into the bright departures hall with a backpack and boarding pass, crowds of travellers", [], ["mall chatter"], "Z2 airport bright", []),
# ---- day 0
("Day 0: the delay", 0, "story", "Day zero. Your flight is delayed. Then delayed again. Then, line by line, the whole departures board turns red: cancelled.", "The departures board flipping row by row to red CANCELLED, hero looking up", ["CANCELLED"], ["announcement chime"], None, []),
("Day 0: the delay", 0, "story", "Down in arrivals, a man collapses by the baggage belt. When he gets up, his head hangs to one side, and he grabs the woman who stopped to help him.", "Arrivals: a passenger staggers up beside the baggage carousel, head tilted, reaching for a woman", [], ["thud", "groan"], "Z3 sting", []),
("Day 0: the delay", 0, "story", "In ninety seconds, arrivals is full of screaming. In five minutes, it's full of the dead.", "Wide: travellers running from the arrivals hall, the dead shambling after them", [], ["groans"], None, []),
("Day 0: the delay", 0, "story", "A pilot in a white shirt grabs your arm. 'Airside,' she says. 'Through security. Now.'", "Ines grabs the hero's arm and pulls him towards the security gates", [], ["footsteps"], None, []),
("Day 0: the delay", 0, "story", "She slams the security gate behind you and wedges it with a luggage trolley. On the other side, hands start to bang on the glass.", "Security gate slammed, trolley wedged; hands slap the glass behind it", [], ["door bang", "trolley crash"], None, []),
("Day 0: the delay", 0, "story", "Captain Ines Duarte. Twenty-six years of flying, and today her plane isn't going anywhere.", "Character card: Ines, pilot's shirt and four gold stripes", ["INES"], ["whoosh"], None, []),
("Day 0: the delay", 0, "story", "Under the desk at Gate Fourteen, you find two more. Omar, a baggage handler in a bright orange vest. And Zoe, eleven, flying alone, with a pouch round her neck that says Unaccompanied Minor.", "Character cards: Omar in his hi-vis vest, Zoe with her pouch", ["OMAR", "ZOE"], ["whoosh"], None, []),
("Day 0: the delay", 0, "story", "Every phone buzzes at once. 'Stay where you are. Rescue flights will begin on day thirty.'", "Phone screen: EMERGENCY ALERT, DAY 30, RESCUE FLIGHTS", ["DAY 30"], ["phone alert"], None, []),
("Day 0: the delay", 0, "story", "Through the big window, the runway is empty. No planes in. No planes out. Just the dead, wandering across the tarmac in the evening sun.", "Evening apron through the gate window: the dead wandering between parked planes", [], ["groans", "wind"], "Z4 tension", []),
# ---- day 1
("Day 1: the gate", 1, "story", "Day one. You turn Gate Fourteen into a camp: rows of seats pushed into a wall, coats for blankets, the door to the jet bridge bolted shut.", "Gate lounge: seats pushed into a barricade, coats as blankets, the jet bridge door", [], ["metal scrape"], None, []),
("Day 1: the gate", 1, "story", "Omar knows this place like his own kitchen. 'Under our feet there's a second airport,' he says. 'Tunnels, belts, the baggage hall. Nobody ever sees it.'", "Omar draws the hidden tunnels on the back of a floor plan", [], ["marker squeak"], None, []),
("Day 1: the gate", 1, "story", "Ines finds the operations room: twelve screens, one for every camera on the airfield.", "Operations room: wall of CCTV monitors, Ines at the desk", [], ["computer hum"], None, []),
("Day 1: the gate", 1, "story", "Most of them show the dead. Check-in. Arrivals. The car park. On one screen, a plane still sits at Gate Two, its door wide open.", "Close-up of monitors: crowds on each screen, one showing a parked plane", [], ["static"], None, []),
("Day 1: the gate", 1, "story", "That night, Zoe tries to call her dad. Straight to voicemail. She falls asleep holding her boarding pass.", "Night gate lounge: Zoe asleep on the seats, boarding pass in her hand, Omar putting his vest over her", [], ["phone beep"], "Z8 sad", []),
# ---- day 2
("Day 2: home", 2, "story", "Day two. Living in an airport sounds impossible. But somebody has done it before.", "Day gate lounge: the camp, morning light through the big window", [], [], None, []),
("Day 2: home", 2, "fact", "Mehran Karimi Nasseri lived in Terminal One of Charles de Gaulle Airport in Paris from 1988 until 2006. About eighteen years. His story inspired the film The Terminal.", "Fact card 'REAL': a man on a red bench with his suitcases in a terminal, a calendar flipping years", ["REAL", "18 YEARS"], ["stamp"], None, ["F1"]),
("Day 2: home", 2, "story", "He had a bench, his suitcases, and a routine. So Ines gives you all a routine too. Wash at six. Watch at eight. Nobody goes anywhere alone.", "Ines pins a routine list on the gate desk; the others nod", [], ["paper rustle"], None, []),
# ---- day 3
("Day 3: water", 3, "story", "Day three. The taps cough, splutter, and stop.", "Washroom: a tap sputters and stops", [], ["tap sputter"], "Z4 tension", []),
("Day 3: water", 3, "story", "Ines counts what's left in the cafés and duty free. Bottled water, juice, fizzy drinks. A week, if you're careful.", "Duty free: Ines counting bottles on bright shelves", ["1 WEEK"], ["plastic clatter"], None, []),
("Day 3: water", 3, "story", "Omar has an idea. 'Every plane carries its own water,' he says. 'A tank under the floor. And there's a plane at Gate Two.'", "Omar at the window pointing across the apron at the plane at Gate Two", [], [], None, []),
("Day 3: water", 3, "choice", "Do you raid the shops for every last bottle? Or cross the airfield to the plane at Gate Two?", "Choice cards: A 'RAID THE SHOPS' / B 'CROSS TO THE PLANE'", ["RAID THE SHOPS", "CROSS TO THE PLANE"], ["clock tick"], None, []),
("Day 3: water", 3, "story", "You cross to the plane. Omar takes you down through the baggage tunnels, past belts that haven't moved in three days.", "Baggage hall: still conveyor belts, abandoned suitcases, the group walking through by torchlight", [], ["drip", "footsteps"], "Z7 dark", []),
("Day 3: water", 3, "story", "You come up beside Gate Two. Six of the dead stand around the plane's stairs, swaying in the sun.", "Apron in daylight: the parked plane, six dead around its stairs", [], ["groans", "wind"], None, []),
("Day 3: water", 3, "story", "Zoe throws an empty can as far as she can. Every head turns, and every one of them follows the sound.", "Zoe throws a can; the dead turn and shuffle after it", [], ["can clink"], None, []),
("Day 3: water", 3, "story", "In the galley, Omar fills twelve bottles from the plane's tap and grins. 'Same time tomorrow?'", "Plane galley: Omar filling bottles, everyone grinning", ["12"], ["drip", "laughter"], "Z5 hope", []),
# ---- day 5
("Day 5: food", 5, "story", "Day five. Food. The sandwiches in the cafés are already turning green.", "Food court counter: sandwiches going green behind the glass", [], ["fridge hum"], None, []),
("Day 5: food", 5, "story", "So Omar takes you to catering, where the airline meals are made. Thousands of trays, frozen, in a freezer the size of a garage.", "Catering freezer: stacks of foil meal trays, frost, the group in coats", [], ["fridge hum"], None, []),
("Day 5: food", 5, "story", "The power is still on. For now, you all eat like first class.", "Gate lounge: the four eating airline trays, Zoe with a tiny dessert", [], ["spoon clink"], "Z5 hope", []),
# ---- day 7-8
("Day 7: the numbers", 7, "story", "Day seven. The dead are learning the airport too. They've found the stairs down to the baggage hall.", "Ops monitor: the dead shuffling down a service staircase", [], ["static", "groans"], "Z4 tension", []),
("Day 7: the numbers", 7, "story", "Omar takes Zoe down to bolt the doors. Through a hatch, she sees the giant numbers painted at the end of the runway. Two, seven. Why twenty-seven?", "Zoe peering through a hatch at the runway end: a huge white 27", ["27"], ["hatch creak"], None, []),
("Day 7: the numbers", 7, "fact", "Runway numbers are compass directions. A runway pointing west, at two hundred and seventy degrees, drops the last zero: runway twenty-seven. Its other end points east, at ninety degrees: runway nine.", "Fact card 'REAL': runway seen from above with a compass rose, 270 and 090 at each end", ["REAL", "27"], ["stamp"], None, ["F2"]),
("Day 7: the numbers", 7, "story", "Zoe writes it on her hand in pen. Two, seven: west. She doesn't know yet how much she'll need it.", "Close-up: Zoe writing 27 and an arrow W on the back of her hand", [], ["marker squeak"], None, []),
# ---- day 9
("Day 9: the wall", 9, "story", "Day nine. Three in the morning. The security gate starts to rattle.", "Night: the security gate shaking, the trolley wedge sliding", [], ["trolley rattle"], "Z7 dark", []),
("Day 9: the wall", 9, "story", "Twenty of the dead are pushing on it, and the luggage trolley is sliding.", "Close-up: hands through the gate bars, the trolley wheels scraping", ["20"], ["metal scrape", "groans"], None, []),
("Day 9: the wall", 9, "story", "You and Omar drag every bench, every bin and every abandoned suitcase into a wall. By sunrise it's taller than you.", "Hero and Omar stacking suitcases and benches into a wall", [], ["metal scrape", "thud"], "Z9 action", []),
("Day 9: the wall", 9, "story", "It holds. Ines draws one line on the window for every day you've survived. Nine.", "Ines drawing tally marks on the window with a marker", ["IIII IIII"], ["marker squeak"], None, []),
# ---- day 12
("Day 12: dark", 12, "story", "Day twelve. Midnight. Every light in the airport goes out at once.", "Night gate lounge: the lights snap off one by one", [], ["power down"], "Z7 dark", []),
("Day 12: dark", 12, "story", "Down in catering, the freezers fall silent. Thousands of meals start to thaw.", "Dark freezer: frost dripping, torch beam on the stacked trays", [], ["drip"], None, []),
("Day 12: dark", 12, "story", "Ines decides fast. 'We eat what's thawing, and we eat it first.' For three days, you have chicken curry for breakfast, lunch and dinner.", "Torchlit gate: the four eating curry trays, Omar pulling a face, Zoe laughing", [], ["laughter"], "Z5 hope", []),
# ---- day 14
("Day 14: the cockpit", 14, "story", "Day fourteen. Ines wants a radio. A real one. And the plane at Gate Two has two of them, up in the cockpit.", "Gate Two plane at dawn; Ines pointing at the cockpit windows", [], ["wind"], "Z4 tension", []),
("Day 14: the cockpit", 14, "story", "You climb in at dawn. Hundreds of switches. Two empty seats. A coffee cup, still in its holder.", "Cockpit interior: instrument panels, two seats, a coffee cup", [], ["creak"], None, []),
("Day 14: the cockpit", 14, "story", "Behind a panel at the back, Zoe finds a bright orange box. 'That's a black box,' Ines says. 'It just isn't black.'", "Zoe holding up a bright orange flight recorder, Ines smiling", [], ["hatch creak"], None, []),
("Day 14: the cockpit", 14, "fact", "Flight recorders, the famous black boxes, are painted bright orange, so they're easy to find after a crash.", "Fact card 'REAL': an orange flight recorder half-buried in grass, easy to spot", ["REAL"], ["stamp"], None, ["F4"]),
("Day 14: the cockpit", 14, "story", "Ines wires the radio to the plane's battery, puts on the headset, and starts to call.", "Ines in the captain's seat with a headset, pressing the radio button", [], ["radio static"], None, []),
("Day 14: the cockpit", 14, "story", "Static. More static. Nothing.", "Close-up: the radio panel, needle flat; Ines lowers the microphone", [], ["static"], "Z8 sad", []),
# ---- day 15
("Day 15: the tug", 15, "story", "Day fifteen. Zoe's dad still doesn't answer. She stops trying.", "Zoe alone at the window, phone face down beside her", [], [], "Z8 sad", []),
("Day 15: the tug", 15, "story", "So Omar teaches her to drive a baggage tug round the empty hall, faster and faster, until she laughs for the first time in a week.", "Baggage hall: Zoe driving a small tug towing carts, Omar running beside it laughing", [], ["laughter", "whoosh"], "Z5 hope", []),
# ---- day 16
("Day 16: the kitchen", 16, "story", "Day sixteen. The last of the thawed food is gone. What's left: chocolate from duty free, and a kitchen in catering full of the dead.", "Duty free chocolate shelf half empty; ops monitor showing the dead in the catering kitchen", [], ["static"], "Z4 tension", []),
("Day 16: the kitchen", 16, "choice", "Do you live on duty free chocolate? Or clear the kitchen in catering?", "Choice cards: A 'EAT THE CHOCOLATE' / B 'CLEAR THE KITCHEN'", ["EAT THE CHOCOLATE", "CLEAR THE KITCHEN"], ["clock tick"], None, []),
("Day 16: the kitchen", 16, "story", "You clear the kitchen. Zoe sets an alarm on a phone, zips it into a suitcase, and sends it down the baggage chute.", "Zoe zipping a phone into a suitcase and pushing it down the chute", [], ["zip", "whoosh"], "Z9 action", []),
("Day 16: the kitchen", 16, "story", "Beep. Beep. Beep. Twenty of the dead follow the sound down into the baggage hall, and Ines bolts the door behind them.", "The dead shuffling after the beeping suitcase; Ines slamming the bolt", [], ["phone beep", "lock clunk"], None, []),
("Day 16: the kitchen", 16, "story", "The kitchen is yours. Rice, tins, flour, and a camping stove from the outdoor shop. That night, Omar makes flatbread, and it's the best thing you've ever eaten.", "Gate lounge: Omar flipping flatbread on a camping stove, the four sharing it", [], ["sizzle", "laughter"], "Z5 hope", []),
# ---- day 18
("Day 18: three letters", 18, "story", "Day eighteen. Zoe shows you the tag on her suitcase. Three letters: O, R, D. That's where her dad is. Chicago.", "Close-up: a luggage tag reading ORD; Zoe pointing at it", ["ORD"], ["paper rustle"], None, []),
("Day 18: three letters", 18, "story", "'Why O-R-D?' she asks. 'There isn't even a D in Chicago.'", "Zoe frowning at the tag; Omar shrugging", [], [], None, []),
("Day 18: three letters", 18, "fact", "Chicago's O'Hare airport was built on a place called Orchard Field. It was renamed in 1949, but its code never changed: O, R, D, for ORcharD.", "Fact card 'REAL': an old airfield in an orchard, the sign ORCHARD with O-R-D highlighted", ["REAL", "ORD"], ["stamp"], None, ["F5"]),
("Day 18: three letters", 18, "story", "Zoe grins for the rest of the day. When she gets to Chicago, she's going to tell her dad.", "Zoe grinning, holding the tag; Ines smiling", [], [], None, []),
# ---- day 19
("Day 19: the crack", 19, "story", "Day nineteen. Outside Gate Fourteen, the dead keep coming. Two hundred now, pressed against the window.", "Gate window from inside: the dead packed against the glass", ["200"], ["groans"], "Z6 rehook", []),
("Day 19: the crack", 19, "story", "Under their weight, the glass begins to creak. Then a thin white line crawls across it.", "Close-up: a crack spreading across the gate window", [], ["glass crack"], None, []),
("Day 19: the crack", 19, "story", "Omar tapes it. Ines counts the dead. And every hour, the crack grows a little longer.", "Omar taping the crack; Ines with a notepad; the crack longer", [], ["fabric rip"], None, []),
# ---- day 20
("Day 20: the voice", 20, "story", "Day twenty. Ines tries the plane's radio one more time. And this time, somebody answers.", "Cockpit: Ines with the headset, eyes wide", [], ["radio static"], "Z5 hope", []),
("Day 20: the voice", 20, "story", "A pilot, flying rescue runs along the coast. 'Kestrel Bay,' he says. 'Dawn, day thirty. Have your runway clear.'", "Radio close-up: the needle jumping; Ines gripping the headset, the others crowding in", ["DAY 30"], ["radio static"], None, []),
("Day 20: the voice", 20, "story", "Then the plane's battery dies, and the radio goes dark.", "Cockpit panel lights going out; silence", [], ["power down"], "Z8 sad", []),
("Day 20: the voice", 20, "story", "Ines looks out at the runway. A fuel truck parked right across it. A dozen abandoned baggage carts. And the dead, everywhere.", "Apron/runway: fuel truck across the runway, baggage carts, the dead wandering", [], ["wind"], "Z4 tension", []),
# ---- day 21
("Day 21: the plan", 21, "story", "Day twenty-one. Ines draws the plan on the back of a departures board: clear the runway, reach the tower, wait for dawn.", "Ines drawing a red route on an airport map: runway, tower, a sun", [], ["marker squeak"], None, []),
("Day 21: the plan", 21, "story", "'The fire station,' Omar says. 'Every airport has its own fire engines, and they're built to be fast.'", "Omar pointing at the fire station on the map", [], [], None, []),
("Day 21: the plan", 21, "fact", "In Europe, the rules say an airport's fire crews should be able to reach any point of a working runway within three minutes, and they aim for two.", "Fact card 'REAL': a fire engine racing along a runway, a stopwatch at 3:00", ["REAL", "3 MIN"], ["stamp"], None, ["F6"]),
("Day 21: the plan", 21, "story", "A fire engine can push baggage carts off a runway. It might even push a fuel truck.", "Map close-up: a fire engine icon pushing carts off the runway line", [], [], None, []),
# ---- day 22
("Day 22: the glass", 22, "story", "Day twenty-two. Four in the morning. The window at Gate Fourteen finally gives way.", "Night: the gate window shattering inwards, the dead tumbling through", [], ["glass smash"], "Z9 action", []),
("Day 22: the glass", 22, "story", "You grab the water, the food and Zoe, and you run for the operations room. Behind you, the dead pour over the wall of suitcases.", "The four running down a dark corridor, torch beams, the dead behind", [], ["footsteps", "groans"], None, []),
("Day 22: the glass", 22, "story", "Omar holds the door until the last second. The lock clicks. His hands are shaking.", "Omar slamming the ops room door, back against it, breathing hard", [], ["door bang", "lock clunk"], None, []),
("Day 22: the glass", 22, "story", "The ops room is safe. But the rescue plane lands in eight days, and the tower is on the far side of the airfield.", "Ops room: the four in torchlight, the tower visible through the window", ["8 DAYS"], ["heartbeat"], "Z6 rehook", []),
# ---- day 24
("Day 24: half", 24, "story", "Day twenty-four. Half rations. When she thinks nobody is looking, Ines slips her chocolate into Zoe's bag.", "Ops room: Ines quietly putting her chocolate bar into Zoe's backpack", [], ["rustle"], "Z8 sad", []),
# ---- day 25
("Day 25: the fire engine", 25, "story", "Day twenty-five. You and Omar crawl through the baggage tunnels to the fire station at the edge of the runway.", "Low tunnel: hero and Omar crawling with torches", [], ["footsteps", "drip"], "Z7 dark", []),
("Day 25: the fire engine", 25, "story", "Inside: two huge yellow fire engines. Keys on their hooks. Tanks still full.", "Fire station: two big yellow fire engines, keys on a board", [], ["creak"], None, []),
("Day 25: the fire engine", 25, "story", "'Nine years driving baggage tugs,' Omar says. 'How different can it be?' The engine roars, and every head on the airfield turns.", "Omar in the fire engine cab turning the key; the dead on the apron turning towards the noise", [], ["engine roar", "groans"], "Z9 action", []),
("Day 25: the fire engine", 25, "story", "At walking pace, you push the baggage carts off runway two-seven and into the grass, one by one.", "Runway: the fire engine nudging baggage carts off onto the grass, a big 27 on the tarmac", ["27"], ["metal scrape"], None, []),
# ---- day 26
("Day 26: the fuel truck", 26, "story", "Day twenty-six. The fuel truck. The fire engine groans. The truck slides, one metre at a time, towards the grass.", "Fire engine pushing the long fuel truck sideways off the runway", [], ["metal scrape", "engine roar"], "Z9 action", []),
("Day 26: the fuel truck", 26, "story", "Then the engine stalls. In the silence, thirty of the dead turn your way.", "The fire engine stopped; thirty dead turning towards it on the runway", ["30"], ["power down", "groans"], "Z7 dark", []),
("Day 26: the fuel truck", 26, "story", "On the roof of the ops building, Ines and Zoe bang two pans together until every head turns back to them. On the fourth try, the engine starts.", "Ops roof: Ines and Zoe banging pans; the dead turning; the engine smoking back to life", [], ["pan bang", "engine roar"], None, []),
# ---- day 27
("Day 27: the lamp", 27, "story", "Day twenty-seven. The runway is clear. But the radio is dead. So how do you tell a pilot it's safe to land?", "Dawn runway, clear now; the four on the ops roof looking at the tower", [], ["wind"], "Z4 tension", []),
("Day 27: the lamp", 27, "story", "Ines knows. Every control tower keeps a signal lamp for exactly this: a plane that can't use its radio.", "Ines sketching a signal lamp with a pistol grip on the map", [], ["marker squeak"], None, []),
("Day 27: the lamp", 27, "fact", "When the radio can't be used, the tower talks to the plane with a light gun. A steady green light to a plane in the air means: cleared to land. A flashing red means: the airport isn't safe, don't land.", "Fact card 'REAL': a tower lamp beaming at a plane, a green beam labelled LAND and a red flashing one labelled DON'T", ["REAL", "GREEN = LAND"], ["stamp"], None, ["F3"]),
("Day 27: the lamp", 27, "story", "The lamp is at the top of the control tower. And the tower is full of the dead.", "Tower from below at dusk: the dead visible behind the cab windows", [], ["groans"], "Z7 dark", []),
# ---- day 28
("Day 28: rehearsal", 28, "story", "Day twenty-eight. Ines plans the route: ops room, tunnel, tower stairs, the top. Two hundred steps.", "Ines drawing the route up the tower stairs; the others watching", ["200 STEPS"], ["marker squeak"], "Z4 tension", []),
("Day 28: rehearsal", 28, "story", "You rehearse it again and again in the dark, until Zoe can do it with her eyes shut. Then she writes two-seven on her hand again.", "Corridor in the dark: the four practising with torches; Zoe writing 27 on her hand", [], ["footsteps", "marker squeak"], None, []),
# ---- day 29
("Day 29: the tower", 29, "story", "Day twenty-nine. Back to tonight. Four hundred of the dead around the terminal. The plane lands at dawn.", "The gate window from the hook, the dead pressed on the glass", ["400"], ["groans"], "Z6 rehook", []),
("Day 29: the tower", 29, "choice", "Do you climb the tower tonight, in the dark? Or wait for first light, and race the plane?", "Choice cards: A 'CLIMB TONIGHT' / B 'WAIT FOR LIGHT'", ["CLIMB TONIGHT", "WAIT FOR LIGHT"], ["clock tick"], None, []),
("Day 29: the tower", 29, "story", "You climb tonight. Torches off. Glow sticks on every landing. Two hundred steps, in silence.", "Tower stairwell: glow sticks on each landing, the four climbing quietly", [], ["footsteps", "heartbeat"], "Z7 dark", []),
("Day 29: the tower", 29, "story", "At the top: windows all round, dead screens, and five of the dead, asleep on their feet.", "Tower cab at night: consoles, windows all round, five dead standing still", ["5"], ["groans"], None, []),
("Day 29: the tower", 29, "story", "Omar sends a beeping phone bouncing down the stairs. All five follow it. The door shuts behind them, and there's the lamp, hanging on its hook.", "Omar tossing the phone down the stairwell; the dead following; Ines lifting the signal lamp off its hook", [], ["phone beep", "door bang"], None, []),
# ---- day 30
("Day 30: green", 30, "story", "Day thirty. Five fifty in the morning. Far away, over the sea: engines.", "Tower cab at dawn: the four at the windows, a tiny light in the grey sky", ["5:50 AM"], ["jet far"], "Z5 hope", []),
("Day 30: green", 30, "story", "The plane's lights line up with the runway. Zoe checks her hand. Two, seven. West. 'That's us.'", "Zoe looking at 27 on her hand; through the window the plane lining up with the runway", ["27"], ["jet far"], None, []),
("Day 30: green", 30, "story", "Ines raises the lamp and squeezes the trigger. A steady green light, straight at the cockpit.", "Ines aiming the signal lamp; a green beam shoots out across the airfield", [], ["lamp click"], None, []),
("Day 30: green", 30, "story", "Far out over the water, the plane rocks its wings. Message received.", "The plane in the dawn sky rocking its wings left and right", [], ["jet far"], None, []),
("Day 30: green", 30, "story", "It touches down at the far end of runway two-seven, roaring, and turns towards the tower.", "The plane landing on runway 27 in the sunrise, reverse thrust", [], ["jet loud"], "Z9 action", []),
("Day 30: green", 30, "story", "You run. Down two hundred steps, across the tarmac, with the dead pouring out of the terminal behind you.", "The four sprinting across the apron towards the plane, the dead behind them", [], ["footsteps", "groans"], None, []),
("Day 30: green", 30, "story", "The rear door is open. Omar lifts Zoe in. Ines pulls you up. The door slams shut.", "At the plane's rear stairs: Omar lifting Zoe, Ines pulling the hero up", [], ["door bang"], None, []),
("Day 30: green", 30, "story", "The plane climbs out over the sea. Below you, Kestrel Bay Airport gets smaller and smaller, until it's only a grey line on the coast.", "Plane window view: the airport shrinking below, sunrise over the sea", [], ["jet loud"], "Z5 hope", []),
# ---- ending
("Ending", 30, "ending", "You survived thirty days in an airport. Not by fighting. By knowing how an airport really works: its tunnels, its numbers, its codes and its lights.", "Inside the plane: the four in their seats, exhausted, smiling", [], [], None, []),
("Ending", 30, "ending", "Zoe falls asleep against the window, still holding her suitcase tag. O, R, D.", "Close-up: Zoe asleep against the window, the ORD tag in her hand", [], [], "Z8 sad", []),
("Ending", 30, "ending", "Would you have climbed the tower in the dark, or waited for the light? Tell us in the comments.", "A or B card: CLIMB TONIGHT / WAIT FOR LIGHT", ["A or B?"], [], None, []),
("End", 30, "ending", "Where should you survive next? Next episode: thirty more days, somewhere new.", "End screen: next-episode frame and subscribe button", ["NEXT EPISODE"], [], None, []),
]


def hud(day):
    water = 100 if day < 3 else max(15, 100 - (day - 3) * 5 + (40 if day >= 4 else 0))
    food = max(10, 100 - day * 4 + (25 if day >= 17 else 0))
    glass = 100 if day < 9 else max(10, 100 - (day - 9) * 5 - (25 if day >= 19 else 0))
    return {"water": min(100, water), "food": min(100, food), "barricade": glass}


def main():
    scenes = []
    for i, (ch, day, typ, nar, shows, ons, sfx, music, src) in enumerate(S, 1):
        scenes.append({"chapter": ch, "day": day, "type": typ, "narration": nar, "shots": [shows], "shows": shows,
                       "hud": hud(day), "onscreen": ons, "sfx": sfx, "music": music, "sources": src,
                       "pause_after_s": 2.0 if typ == "choice" else 0.0, "id": f"S{i:02d}"})
    doc = {"episode": "Zombie Outbreak S1E4 (airport)",
           "title": "Zombie Outbreak: 30 Days Trapped in an Airport (ANIMATED)",
           "script_version": "v1", "sources": SOURCES, "characters": CHAR,
           "notes": "Kestrel Bay Airport, its gates and all people are fictional. F1-F6 are real and shown with REAL stamps.",
           "tts_speed": 0.88, "scenes": scenes}
    jp = os.path.join(P, "airport_scenes_v1.json")
    mp = os.path.join(P, "AIRPORT_SCRIPT_v1.md")
    assert not os.path.exists(jp) and not os.path.exists(mp), "versioned files are never overwritten"
    json.dump(doc, open(jp, "w"), indent=1)
    words = sum(len(s["narration"].split()) for s in scenes)
    est = words / 2.95 / 0.88 + len(scenes) * 0.95 + sum(s["pause_after_s"] for s in scenes) + 20
    out = [f"# {doc['title']}: script v1 (~15 min)", "",
           f"{len(scenes)} scenes · {words} words · narration speed 0.88 · estimated {int(est // 60)}:{int(est % 60):02d} incl. end screen",
           "", "Characters: " + "; ".join(f"**{k}**: {v}" for k, v in CHAR.items()), ""]
    for s in scenes:
        srcs = f"  _(sources: {', '.join(s['sources'])})_" if s["sources"] else ""
        out.append(f"**{s['id']}** [{s['type']}, Day {s['day']}] {s['narration']}{srcs}  \n  _shows:_ {s['shows']}")
    out += ["", "## Sources (REAL facts)"] + [f"- **{k}**: {v['claim']}. {v['url']}" + (f" ; {v['url2']}" if 'url2' in v else "")
                                                for k, v in SOURCES.items()]
    open(mp, "w").write("\n".join(out) + "\n")
    print(len(scenes), "scenes,", words, "words, est", round(est), "s")


if __name__ == "__main__":
    main()
