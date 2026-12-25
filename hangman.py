import random
import sys
from pathlib import Path
MAX_MISTAKES = 6
MIN_LENGTH, MAX_LENGTH = 4, 10
DEFAULT_WORD_FILE = Path(__file__).with_name("words.txt")
FALLBACK_WORDS = ["python", "computer", "program", "keyboard", "variable", "function"]
BLOCKED = {
    "sexual", "sexually", "sexuality", "nude", "nudist", "naked", "porn", "erotica",
    "lingerie", "fetish", "beastality", "voyeurweb", "voyuer", "upskirt", "thong",
    "thongs", "panties", "pantyhose", "penis", "breast", "sperm", "hentai",
    "transexual", "transexuales", "shemale", "swingers", "livecam", "thumbzilla",
    "pichunter", "thehun", "ampland", "nutten", "titten", "peeing", "spanking",
    "viagra", "cialis", "levitra", "phentermine", "travesti", "blowjob",
    "acdbentity", "msgid", "msgstr", "bufing", "trembl",
}
STAGES = [
    r"""
      +---+
      |   |
          |
          |
          |
          |
    =========""",
    r"""
      +---+
      |   |
      O   |
          |
          |
          |
    =========""",
    r"""
      +---+
      |   |
      O   |
      |   |
          |
          |
    =========""",
    r"""
      +---+
      |   |
      O   |
     /|   |
          |
          |
    =========""",
    r"""
      +---+
      |   |
      O   |
     /|\  |
          |
          |
    =========""",
    r"""
      +---+
      |   |
      O   |
     /|\  |
     /    |
          |
    =========""",
    r"""
      +---+
      |   |
      O   |
     /|\  |
     / \  |
          |
    =========""",
]
def load_words(path):
    """Return usable words from the file, or a built-in list if that fails."""
    try:
        with open(path, encoding="utf-8", errors="ignore") as file:
            words = [line.strip().lower() for line in file]
    except OSError:
        print(f"Could not read '{path}'. Using the built-in word list.")
        return FALLBACK_WORDS

    usable = [
        word for word in words
        if word.isascii() and word.isalpha()
        and MIN_LENGTH <= len(word) <= MAX_LENGTH
        and word not in BLOCKED
    ]
    return usable or FALLBACK_WORDS

def masked_word(word, guessed):
    """Show guessed letters and hide the rest, e.g. '_ A _ H E O N'."""
    return " ".join(c.upper() if c in guessed else "_" for c in word)


def get_guess(guessed):
    """Ask until the user types one new letter. Repeats cost nothing."""
    while True:
        guess = input("Guess a letter: ").strip().lower()
        if len(guess) != 1 or not ("a" <= guess <= "z"):
            print("Please enter a single letter (A-Z).")
        elif guess in guessed:
            print(f"You already guessed '{guess.upper()}'. No penalty, try another.")
        else:
            return guess


def show_board(word, guessed, mistakes):
    wrong = sorted(letter.upper() for letter in guessed if letter not in word)
    print(STAGES[mistakes])
    print(f"\nWord:          {masked_word(word, guessed)}")
    print(f"Wrong letters: {', '.join(wrong) or '-'}")
    print(f"Attempts left: {MAX_MISTAKES - mistakes}\n")


def play_round(word):
    """Play one game. Return True if the player wins."""
    guessed = set()
    mistakes = 0

    while mistakes < MAX_MISTAKES and not set(word) <= guessed:
        show_board(word, guessed, mistakes)
        guess = get_guess(guessed)
        guessed.add(guess)

        if guess in word:
            print(f"Good guess! '{guess.upper()}' is in the word.")
        else:
            mistakes += 1
            print(f"Sorry, '{guess.upper()}' is not in the word.")

    show_board(word, guessed, mistakes)
    won = set(word) <= guessed
    print("=" * 40)
    if won:
        print(f"  VICTORY! You guessed: {word.upper()}")
    else:
        print(f"  GAME OVER! The word was: {word.upper()}")
    print("=" * 40)
    return won


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_WORD_FILE
    words = load_words(path)
    wins = losses = 0

    print("=== HANGMAN ===")
    try:
        while True:
            if play_round(random.choice(words)):
                wins += 1
            else:
                losses += 1
            print(f"Score: {wins} won, {losses} lost")
            if input("Play again? (y/n): ").strip().lower() not in ("y", "yes"):
                break
    except (KeyboardInterrupt, EOFError):
        print()
    print("Thanks for playing!")


if __name__ == "__main__":
    main()
