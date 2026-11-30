"""Words of the Japanese IT Pathway film (Talk 2, slide 36).

NARRATION: what the narrator says (`say`, spelled for the voice) and the caption shown on screen (`show`).
Edit a line here, then `python3 tts.py <key>` to re-voice it and `python3 build.py` to rebuild.
REAL: moments where the clip's own sound plays (teacher, students, a Japanese PM),
with Japanese + English captions. Times are seconds inside the source clip.
"""

NARRATION = {
    # opening
    'o1': dict(show='Every journey to Japan begins with a single word.'),
    'o2': dict(show="Here's what your two years really look like, step by step."),
    # 01 year 1 - Japanese
    'y1_1': dict(show='Year one starts from zero. No Japanese? No problem.'),
    'y1_2': dict(show='Teachers explain every step clearly, in English or Khmer.', say='Teachers explain every step clearly, in English or Kuh-mair.'),
    'y1_3': dict(show='You learn to read, write and listen, one skill at a time.', say='You learn to read, write, and listen. One skill at a time.'),
    'y1_4': dict(show='Outside class, fun apps let you practice anytime, anywhere.'),
    'y1_5': dict(show='The goal for year one: pass the JLPT N3.', say='The goal for year one: pass the J.L.P.T. N-three.'),
    'y1_6': dict(show="It's a big challenge. And your seniors are already passing it."),
    # 02 year 2 - IT
    'y2_1': dict(show='In year two, you study IT, in Japanese.', say='In year two, you study I.T., in Japanese.'),
    'y2_3': dict(show='But the star of your learning is always you.'),
    'y2_4': dict(show='You also learn Japanese business customs, and how IT work really gets done.', say='You also learn Japanese business customs, and how I.T. work really gets done.'),
    'y2_5': dict(show='E-learning built for Japanese IT workplaces makes it fun, with games, manga and real conversations.',
                 say='E-learning built for Japanese I.T. workplaces makes it fun, with games, manga, and real conversations.'),
    'y2_life': dict(show='You even practice life in Japan, like buying a pass to ride the train to work.'),
    'y2_6': dict(show='Not just IT. Japanese IT.', say='Not just I.T. Japanese I.T.'),
    # 03 internship
    'in_1': dict(show='Then comes the internship: real work for real Japanese companies.'),
    'in_2': dict(show='On the job, you learn business communication, and how projects really get done.'),
    'in_3': dict(show='Real clients. Real feedback.'),
    # 04 events
    'ev_1': dict(show='At Undokai, our sports day, you team up with Japanese university students and professionals.',
                 say='At Oon-doh-kai, our sports day, you team up with Japanese university students and professionals.'),
    'ev_2': dict(show='Exchange events, online chats and visiting students mean real conversations, in real Japanese.',
                 say='Exchange events, online chats, and visiting students mean real conversations, in real Japanese.'),
    'ev_3': dict(show='The fastest way to learn a language? Make friends.'),
    # 05 your future
    'fu_1': dict(show='And at the end of the path: your career in Japan.'),
    'fu_2': dict(show='We support you all the way: CV, interviews, job offers and visa.', say='We support you all the way. Your C.V., interviews, job offers, and visa.'),
    'fu_3': dict(show='Learning Japanese in two years is hard. Really hard.'),
    'fu_4': dict(show='But Japan is worth it.'),
    'fu_5': dict(show='Two years that can change your life.'),
    'fu_6': dict(show="Let's begin the journey, together."),
}

VOICE = 'am_michael'   # Kokoro voice (see tts.py)
SPEED = 0.94
