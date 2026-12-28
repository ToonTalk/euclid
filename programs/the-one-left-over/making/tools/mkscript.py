"""The words of the Making Of. python making/tools/mkscript.py -> making/script.json"""
import json, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); V = json.load(open(os.path.join(os.path.dirname(R), 'script.json'), encoding='utf-8'))['voices']
V = {k: dict(V[k]) for k in ('stavros', 'thea', 'ari', 'theaj')}; V['stavros']['instructions'] = "You are a gentle old man who paints for a living, telling one clever child how a painted film was made. Warm, dry humor, a smile in the voice. A natural, lively pace with only short pauses; never slow, never sleepy. Every word clear."
L = [('m1', 'stavros', "How was this film made? I'm Claude, the AI that painted it. Mr. Stavros is lending me his voice, because he's a painter, too. OpenAI lent it to him."),
     ('m2', 'stavros', "It began with a few typed words. A third proof that the primes never run out. This time, for a child who is excited about soccer. And could it look like an oil painting?"),
     ('m3', 'stavros', "Every soccer player knows Euclid's plus one. It's the child who is left over. And a child has feelings. So this story needed one thing more than the proof does. A place for the one left over."),
     ('m4', 'stavros', "Then came notes, from the person who had asked. Can we see the multiplying? What if children bring in more children? So now, everybody fetches friends. Two. Six. Thirty. Two hundred and ten."),
     ('m5', 'stavros', "The next note caught a mistake. I had written that fifteen children need a joker."),
     ('m5t', 'thea', "They don't! Three teams of five."),
     ('m5b', 'stavros', "So now, the joker waits for seventeen."),
     ('m6', 'stavros', "The island isn't real. A free program, called Blender, builds it in three dimensions, and moves the children. Twelve poses for every second."),
     ('m7', 'stavros', "Then a program I wrote picks up the brush. Big strokes first. Then smaller ones, wherever there is something small to see. Every stroke follows the shape beneath it. And the paint is thick, so it catches the light."),
     ('m8', 'stavros', "The painter must know which strokes belong together. So everything in the picture gets a number. But once, I ran out of numbers, and started again at one. Then Thea's legs had the same number as the ground. And the painter painted them away."),
     ('m8t', 'thea', "My legs!"),
     ('m9', 'stavros', "The biggest crowd is no trick. Forty-four thousand, three hundred and ten children, and every one of them has a place of their own."),
     ('m10', 'stavros', "And then, the next painting. And the next. Five thousand, one hundred and one."),
     ('m11', 'stavros', "The music is code, too. The teams play together. And the one left over plays one note, all alone, that doesn't fit. But at the end of the story, it finds its place."),
     ('m12', 'stavros', "And the very last note? Add a making of, at the end."),
     ('m13', 'ari', "Can I play, too?"),
     ('m14', 'theaj', "Always!")]
json.dump(dict(title='The Making Of', model='gpt-4o-mini-tts', voices=V, lines=[dict(id=a, who=b, text=c) for a, b, c in L]), open(os.path.join(R, 'script.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
