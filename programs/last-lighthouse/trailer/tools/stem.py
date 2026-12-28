"""The film's music and noises without the voices, for the trailer. Made from tools/sound.py; python trailer/tools/stem.py -> trailer/cache/bed.npy"""
import os, sys
M = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(M, 'tools'))
src = open(os.path.join(M, 'tools', 'sound.py'), encoding='utf-8').read(); src = src.replace('bed *= (1 - 0.45 * duck)[:, None]', 'pass'); src = src[:src.index('mix = bed + voice')] + "np.save(os.path.join(T.ROOT, 'trailer', 'cache', 'bed.npy'), bed.astype(np.float32)); print('bed saved', bed.shape, np.abs(bed).max())"
exec(compile(src, 'sound.py', 'exec'))
