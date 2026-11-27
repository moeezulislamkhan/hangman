#!/usr/bin/env python3
"""Terminal Hangman: guess the hidden word letter by letter within 6 mistakes."""

import os
import random
import urllib.request
from builtins import Exception, OSError, input, len, open, print, set, sorted

WORDS_URL = ("https://raw.githubusercontent.com/first20hours/"
             "google-10000-english/master/google-10000-english-no-swears.txt")
WORDS_FILE = "words.txt"
MAX_MISTAKES = 6
MIN_LEN, MAX_LEN = 5, 12

# Used if the word list can't be downloaded or found.
FALLBACK_WORDS = [
    "python", "keyboard", "monitor", "program", "variable", "function",
    "network", "library", "compiler", "database", "terminal", "algorithm",
    "software", "hardware", "internet", "developer", "mountain", "elephant",
]

# One ASCII picture per number of mistakes (0 to 6).
STAGES = [
    """
  +---+
  |   |
      |
      |
      |
      |
=========""",
    """
  +---+
  |   |
  O   |
      |
      |
      |
=========""",
    """
  +---+
  |   |
  O   |
  |   |
      |
      |
=========""",
    """
  +---+
  |   |
  O   |
 /|   |
      |
      |
=========""",
    """
  +---+
  |   |
  O   |
 /|\\  |
      |
      |
=========""",
    """
  +---+
  |   |
  O   |
 /|\\  |
 /    |
      |
=========""",
    """
  +---+
  |   |
  O   |
 /|\\  |
 / \\  |
      |
=========""",
]


def load_words():
    """Load words from words.txt, downloading it once if missing."""
    if not os.path.exists(WORDS_FILE):
        try:
            print("Downloading word list...")
            urllib.request.urlretrieve(WORDS_URL, WORDS_FILE)
        except Exception:
            print("Could not download word list; using built-in words.")
            return FALLBACK_WORDS
    try:
        with open(WORDS_FILE, encoding="utf-8") as f:
            words = [w.strip().lower() for w in f]
    except OSError:
        return FALLBACK_WORDS
    words = [w for w in words if w.isalpha() and MIN_LEN <= len(w) <= MAX_LEN]
    return words or FALLBACK_WORDS


def masked(word, correct):
    return " ".join(ch.upper() if ch in correct else "_" for ch in word)


def get_guess(guessed):
    """Prompt until the player enters a single new letter."""
    while True:
        guess = input("Guess a letter: ").strip().lower()
        if len(guess) != 1 or not guess.isascii() or not guess.isalpha():
            print("Please enter a single letter (A-Z).")
        elif guess in guessed:
            print(f"You already guessed '{guess.upper()}'. No penalty, try another.")
        else:
            return guess


def play(words):
    secret = random.choice(words)
    correct, wrong = set(), set()

    while True:
        print(STAGES[len(wrong)])
        print(f"\nWord:   {masked(secret, correct)}")
        print(f"Wrong:  {' '.join(sorted(l.upper() for l in wrong)) or '-'}")
        print(f"Lives:  {MAX_MISTAKES - len(wrong)}\n")

        if set(secret) <= correct:
            print(f"You win! The word was '{secret.upper()}'.")
            return
        if len(wrong) >= MAX_MISTAKES:
            print(f"Game over! The word was '{secret.upper()}'.")
            return

        guess = get_guess(correct | wrong)
        if guess in secret:
            correct.add(guess)
            print("Nice, correct!")
        else:
            wrong.add(guess)
            print("Nope, that letter is not in the word.")


def main():
    words = load_words()
    print("=== HANGMAN ===")
    while True:
        play(words)
        again = input("\nPlay again? (y/n): ").strip().lower()
        if again != "y":
            print("Thanks for playing!")
            break


if __name__ == "__main__":
    main()
