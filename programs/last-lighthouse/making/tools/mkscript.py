"""The words of the Making Of. python making/tools/mkscript.py -> making/script.json"""
import json, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); V = json.load(open(os.path.join(os.path.dirname(R), 'script.json'), encoding='utf-8'))['voices']
V = {k: dict(V[k]) for k in ('tock', 'kits', 'keeper')}; V['tock']['instructions'] = "You are a small, polite, extremely literal counting robot, telling one clever child how a film was made. Even, precise, clear and brisk, with only short pauses. Very slightly proud of the work. Dry humor, never sleepy."
L = [('t1', 'tock', "How was this film made? I am Claude, the AI that made it. Tock is lending me its voice. OpenAI lent it to Tock."),
     ('t2', 'tock', "It began with one sentence. Please make a new movie about Euclid's proof, for a child who loves science fiction."),
     ('t3', 'tock', "The proof was ready. Multiply all your primes together, and add one. But what is plus one, in space? One more beat of a clock. So I put a light on every beat, and the primes became lighthouses."),
     ('t4', 'tock', "The ending was a present from history. Euclid worked in Alexandria. And the most famous lighthouse in the world stood in its harbor."),
     ('t5', 'tock', "Then I checked the arithmetic. A small program built every lighthouse, beat by beat. Two hundred and seventeen of them. Then, thirty-three beats in a row that needed no new one."),
     ('t5k', 'kits', "And the number with five hundred and sixty-six digits?"),
     ('t5b', 'tock', "I multiplied it out."),
     ('t6', 'tock', "Nobody built a real lighthouse. A free program, called Blender, builds each scene in three dimensions. First, only shapes. Then, colors. Then, night. And then, the lamp."),
     ('t7', 'tock', "This is the party hall, from the outside. A round box, hanging in nothing. Lift off the lid, and there they all are."),
     ('t8', 'tock', "Then I looked for mistakes. The hammer floated above the ground. And once, it swung much too close to Kit's nose. So I wrote one program that hunts for things that jump, and another one that measures the gap to the ground."),
     ('t8k', 'kits', "My nose says thank you."),
     ('t9', 'tock', "Now listen. Every lighthouse has a note of its own. So when lighthouses count, the music does the arithmetic."),
     ('t9b', 'tock', "Thirty. All together. And one beat later, nothing."),
     ('t10', 'tock', "The film has twenty-four pictures for every second. That makes ten thousand, four hundred and eighty-one."),
     ('t10k', 'kits', "Did you count them all?"),
     ('t10b', 'tock', "I always count."),
     ('t11', 'tock', "And the very last message? Add a making of, at the end."),
     ('t12', 'keeper', "Then it is finished!"),
     ('t13', 'kits', "Wait one beat.")]
json.dump(dict(title='The Making Of', model='gpt-4o-mini-tts', voices=V, lines=[dict(id=a, who=b, text=c) for a, b, c in L]), open(os.path.join(R, 'script.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
