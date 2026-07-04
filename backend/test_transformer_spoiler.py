import sys
import os

# Add pipeline directory to import path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from pipeline.spoiler_detector import detect_spoiler, filter_spoilers

print("Testing single review spoiler detection...")
tests = [
    ("The acting was fantastic.", False),
    ("The cinematography is excellent.", False),
    ("spoiler: the main character dies at the end of the movie.", True),
    ("SPOILER ALERT! The hero is actually the villain's brother.", True),
    ("The ending of the movie was very beautiful and satisfying.", False),
    ("The butler killed the master of the house in the final scene.", True)
]

passed = 0
for text, expected in tests:
    is_spoiler, info = detect_spoiler(text)
    print(f"Text: '{text}'")
    print(f" -> Predicted: {is_spoiler} (Expected: {expected}), Info: {info}")
    if is_spoiler == expected:
        passed += 1

print(f"\nSingle test results: {passed}/{len(tests)} passed.")

print("\nTesting batch filter_spoilers...")
reviews = [t[0] for t in tests]
clean, spoilers, count = filter_spoilers(reviews)
print(f"Clean reviews: {len(clean)}")
print(f"Spoiler reviews: {len(spoilers)} (Count: {count})")
for r in spoilers:
    print(f" - SPOILER: {r}")

if len(spoilers) == 3: # we expect 3 spoilers: main character dies, SPOILER ALERT, and butler killed
    print("\nBatch test passed!")
else:
    print("\nBatch test failed or returned unexpected count!")
