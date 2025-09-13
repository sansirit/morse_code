from pynput import keyboard
import winsound
import time
import threading
import queue

# Morse code dictionary
MORSE_CODE_DICT = {
    'A': '.-',     'B': '-...',   'C': '-.-.', 
    'D': '-..',    'E': '.',      'F': '..-.',
    'G': '--.',    'H': '....',   'I': '..',
    'J': '.---',   'K': '-.-',    'L': '.-..',
    'M': '--',     'N': '-.',     'O': '---',
    'P': '.--.',   'Q': '--.-',   'R': '.-.',
    'S': '...',    'T': '-',      'U': '..-',
    'V': '...-',   'W': '.--',    'X': '-..-',
    'Y': '-.--',   'Z': '--..',
    '1': '.----',  '2': '..---',  '3': '...--',
    '4': '....-',  '5': '.....',  '6': '-....',
    '7': '--...',  '8': '---..',  '9': '----.',
    '0': '-----',
    ' ': ' '  # Special case: pause for space
}

# Base unit duration (milliseconds)
UNIT_DURATION = 100

# Durations
DOT_DURATION = 1 * UNIT_DURATION
DASH_DURATION = 3 * UNIT_DURATION
INTRA_CHAR_SPACE = 1 * UNIT_DURATION
INTER_CHAR_SPACE = 3 * UNIT_DURATION
WORD_SPACE = 7 * UNIT_DURATION

# Queue for buffering keys
key_queue = queue.Queue()

def play_morse(morse_code):
    if morse_code == ' ':
        time.sleep(WORD_SPACE / 1000)
        return
    
    for i, symbol in enumerate(morse_code):
        if symbol == '.':
            winsound.Beep(750, DOT_DURATION)
        elif symbol == '-':
            winsound.Beep(750, DASH_DURATION)
        
        # Intra-character gap, unless it's the last symbol
        if i < len(morse_code) - 1:
            time.sleep(INTRA_CHAR_SPACE / 1000)
    
    # Inter-character space (after full character is played)
    time.sleep((INTER_CHAR_SPACE - INTRA_CHAR_SPACE) / 1000)

def morse_worker():
    while True:
        char = key_queue.get()
        if char == 'QUIT':
            break
        morse = MORSE_CODE_DICT.get(char, '')
        print(f"{char}: {morse}")
        play_morse(morse)
        key_queue.task_done()

def on_press(key):
    try:
        char = key.char.upper()
        if char in MORSE_CODE_DICT:
            key_queue.put(char)
    except AttributeError:
        if key == keyboard.Key.space:
            key_queue.put(' ')
        elif key == keyboard.Key.esc:
            print("Exiting...")
            key_queue.put('QUIT')
            return False

# Start Morse processing thread
worker_thread = threading.Thread(target=morse_worker, daemon=True)
worker_thread.start()

# Start keyboard listener
print("Type something (ESC to quit)...")
with keyboard.Listener(on_press=on_press) as listener:
    listener.join()

# Wait for queue to finish
key_queue.join()
