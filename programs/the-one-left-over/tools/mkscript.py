"""Writes script.json: who says what."""
import json, os
KID = "A real child's natural voice, light and quick, full of feeling. Every word clear. Not a cartoon, never sing-song."
V = dict(
    teller=dict(voice='ash', instructions="You are a wonderful storyteller who loves soccer, telling a true-feeling story to one eager eight-year-old. Warm, playful, lively, a twinkle in the voice, like the kindest sports commentator on a summer evening. Natural pace, clear words, real feeling."),
    hush=dict(voice='ash', instructions="You are a wonderful storyteller who loves soccer, at the quietest, most wondering moment of the story, talking to one eight-year-old. Soft, close, full of awe and tenderness. Clear words."),
    thea=dict(voice='nova', pitch=1.17, instructions="You are an eight-year-old girl who loves soccer: bright, stubborn, curious, thinking out loud. " + KID),
    theaj=dict(voice='nova', pitch=1.17, instructions="You are an eight-year-old girl who has just made a wonderful discovery and is bursting with joy, almost laughing. " + KID),
    niko=dict(voice='verse', pitch=1.24, instructions="You are a ten-year-old boy, the captain with the whistle on a village soccer field: brisk, cheerful, a bit bossy, but kind. " + KID),
    stavros=dict(voice='onyx', pitch=0.97, instructions="You are a gentle old man who has looked after a village soccer field for fifty years. Slow, warm, dry humor, a smile in the voice, patient with children. Every word clear."),
    ari=dict(voice='coral', pitch=1.36, instructions="You are a very small child, five years old, out of breath from running, shy and full of hope. Soft and clear. Speak slowly."),
    pim=dict(voice='nova', pitch=1.34, instructions="You are a very small child, five years old, out of breath from running, shy and full of hope. Soft and clear. Speak slowly."))
L = [l.split(' ', 2) for l in """
a1 teller This is the story of a girl who loved soccer, and who was always the one left over.
a2 teller Thea lived in the highest house on the island, at the very top of all the steps.
a3 teller That's a fine place to live, unless you love soccer. The field is at the bottom.
a4 teller So Thea always came last.
a5 teller And on that field, there was a rule. Niko had painted it on the wall himself.
a6 niko Equal teams! Nobody left over!
b1 teller Twelve children were waiting. Twelve is a lovely number.
b2 teller Two teams of six. Three teams of four. Four teams of three. And nobody left over!
b3 teller Then Thea ran in, all out of breath. And now there were thirteen.
b4 niko Teams of six!
b5 teller One left over.
b6 niko Teams of four!
b7 teller One left over.
b8 niko Teams of three!
b9 teller One left over.
b10 niko Teams of five?
b11 teller Three left over. That was worse.
b12 teller And because Thea had come last, the one left over was Thea.
b13 niko Sorry, Thea. It's the rule.
c1 hush But if you can't play, you can still think.
c2 teller Which numbers make equal teams, Thea wondered. And which ones never do?
c3 thea Four does. Two and two. Six does. Eight, nine, ten, and twelve.
c4 thea But two, three, five, seven, eleven, and thirteen only make one big team. And then there's nobody to play against!
c5 teller She called them one-team numbers. And she didn't like them one bit.
c6 teller Mr. Stavros was painting the white lines. He had painted them for fifty years, and he liked a good question.
c7 thea Mr. Stavros? The one-team numbers get rarer. Maybe they run out!
c8 thea Then, once there were enough of us, every number would make equal teams. And nobody would ever be left over again!
c9 stavros That would be wonderful. Shall we test it?
d1 stavros Suppose your list ends. Suppose two, three, five, and seven are all the one-team numbers there are.
d2 thea Then every crowd makes teams of two, or three, or five, or seven. Because if a team can still be split, I just split it again.
d3 stavros Good. Now let's invite a crowd that fits all four. Close your eyes, and start with two.
d4 thea Two children. And each of them fetches two friends.
d5 thea That makes two threes. Six!
d6 stavros Now each of the six fetches four friends.
d7 thea Six fives. Thirty!
d8 stavros And each of the thirty fetches six.
d9 theaj Thirty sevens! That's two hundred and ten!
d10 teller That's all multiplying is. Everybody brings friends. Two, times three, times five, times seven.
d11 thea And they're in teams of seven already!
d12 stavros Whoever comes last makes the teams. Let the fives come last, and they come in teams of five.
d13 theaj Teams of three! Teams of two! It always works!
d14 teller Nobody, nobody left over. The whole stadium cheered.
d15 hush And then, very quietly, the gate opened.
d16 ari Can I play, too?
e1 hush Two hundred and eleven.
e2 thea Teams of two!
e3 teller One left over.
e4 thea Teams of three! Teams of five!
e5 teller One left over. One left over.
e6 thea Teams of seven?
e7 hush One left over. It was the same child every time. And Thea knew just how that felt.
e8 thea But one of them had to work! So there's a one-team number that isn't on my list.
e9 stavros There is. Two hundred and eleven is one itself.
e10 thea Then I'll put it on the list! Two, three, five, seven, and two hundred and eleven.
e11 teller So each of the two hundred and ten fetched two hundred and ten friends.
e12 teller Forty-four thousand, three hundred and ten children. All the teams came out even, and the cheer was like the sea.
e13 hush And the gate opened.
e14 pim Can I play, too?
e15 theaj One left over! Twos, threes, fives, sevens, two hundred and elevens. Always one left over!
e16 stavros This crowd does make equal teams, you know. Teams of seventy-three.
e17 theaj But seventy-three isn't on my list, either!
f0 hush When Thea opened her eyes, the others had gone home, and the first stars were out.
f1 thea So it doesn't matter how long my list is. I multiply it all together, and everybody fits.
f2 thea Then one more child comes in, and nothing on my list works. So there's always another one-team number.
f3 thea They never run out.
f4 hush It was the opposite of what she had hoped for. And it was the best thing she had ever found out.
f5 stavros And look who showed you. The one left over.
g1 teller The next evening, there were thirteen again.
g2 niko Sorry, Thea.
g3 thea The numbers won't ever change, Niko. I checked. So let's change the rule.
g4 thea Two teams of six, and one joker. The joker plays for whichever team has the ball.
g5 teller Red for one team, and blue for the other. And the only yellow shirt on the island was Thea's.
g6 teller Niko thought about it. Then he blew the whistle.
g7 teller When red had the ball, Thea was red. When blue had the ball, Thea was blue. She had never run so much in her life.
g8 teller And Niko painted out half of his rule.
g9 ari Can I play, too?
g10 theaj Fourteen! Two teams of seven.
g11 niko And when the next one comes?
g12 thea Fifteen. Three teams of five. Sixteen. Two teams of eight. Seventeen...
g13 theaj Then we'll need a joker again!
g14 teller And since the one-team numbers never run out, there will always be a place for one.
h1 hush More than two thousand years ago, a Greek named Euclid wrote this proof down. Grown-ups call the one-team numbers prime numbers.
h2 teller The Greeks had a ball game, too, with two teams, and a line across the middle.
h3 teller But nobody wrote down what they did with the one left over.
""".strip().splitlines()]
json.dump(dict(title='The One Left Over', model='gpt-4o-mini-tts', voices=V, lines=[dict(id=a, who=b, text=c) for a, b, c in L]), open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'script.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False); print(len(L), 'lines,', sum(len(c.split()) for _, _, c in L), 'words')
