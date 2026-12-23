"""Fixed Gemini voice per character + emotion direction per acting kind."""
CAST = {
    'minh':  dict(voice='Fenrir',  persona='a cocky modern Vietnamese young man, energetic, sarcastic, expressive'),
    'monk':  dict(voice='Zephyr',  persona='an innocent, naive young Vietnamese boy monk, bright and earnest'),
    'sys':   dict(voice='Charon',  persona='a cold robotic game-system AI announcer, flat and mechanical'),
    'wukong': dict(voice='Algenib', persona='a gravelly, arrogant ancient monkey king'),
}
STYLE = {
    'shock': 'in a loud shocked, disbelieving voice',
    'panic': 'in a frantic, panicked, breathless voice',
    'rage': 'in an angry, furious, shouting voice',
    'smug': 'in a smug, teasing, self-satisfied voice',
    'scheme': 'in a sly, scheming, whispery voice',
    'joy': 'in a very cheerful, excited, delighted voice',
    'plead': 'in a pleading, whiny, nervous voice',
    'confused': 'in a puzzled, hesitant voice',
    'deadpan': 'in a dry, deadpan flat voice',
    'sad': 'in a sad, defeated, sobbing voice',
    'dizzy': 'in a weak, groggy, groaning voice',
    'neutral': 'in a natural conversational voice',
    'sys': 'in a cold, robotic, emotionless announcer voice',
}
def prompt(speaker, kind, text):
    p = CAST[speaker]['persona']; st = STYLE.get(kind, STYLE['neutral'])
    return f'Say {st}, as {p}, in Vietnamese: {text}'
