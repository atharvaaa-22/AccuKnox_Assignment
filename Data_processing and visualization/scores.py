import sys
import requests
import matplotlib.pyplot as plt

# Replace with your real API endpoint (must return a JSON list of
# objects with "name" and "score" keys).
API_URL = "https://example.com/api/students/scores"

# Used only if the API call fails, so the program still demonstrates the logic.
SAMPLE_DATA = [
    {"name": "Asha", "score": 85},
    {"name": "Ravi", "score": 72},
    {"name": "Meena", "score": 91},
    {"name": "Karan", "score": 64},
    {"name": "Sneha", "score": 78},
    {"name": "Arjun", "score": 88},
    {"name": "Divya", "score": 69},
]


def fetch_data(url):
    """Fetch student score data from the API; fall back to sample data on failure."""
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        if not isinstance(data, list) or not data:
            raise ValueError("API returned no usable data")
        print(f"Fetched {len(data)} records from API.")
        return data
    except (requests.RequestException, ValueError) as e:
        print(f"Could not fetch from API ({e}). Using sample data instead.")
        return SAMPLE_DATA


def clean_data(records):
    """Keep only records with a name and a numeric score."""
    names, scores = [], []
    for r in records:
        try:
            names.append(str(r["name"]))
            scores.append(float(r["score"]))
        except (KeyError, TypeError, ValueError):
            continue  # skip bad rows
    return names, scores


def calculate_average(scores):
    return sum(scores) / len(scores)


def plot_scores(names, scores, average):
    plt.figure(figsize=(10, 6))
    bars = plt.bar(names, scores, color="steelblue")

    # Show the score on top of each bar
    for bar, score in zip(bars, scores):
        plt.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1,
                 f"{score:.0f}", ha="center", fontsize=9)

    # Average line
    plt.axhline(average, color="red", linestyle="--",
                label=f"Average = {average:.2f}")

    plt.title("Student Test Scores")
    plt.xlabel("Student")
    plt.ylabel("Score")
    plt.ylim(0, max(100, max(scores) + 10))
    plt.xticks(rotation=45, ha="right")
    plt.legend()
    plt.tight_layout()

    plt.savefig("student_scores.png", dpi=150)
    print("Chart saved as student_scores.png")
    plt.show()


def main():
    records = fetch_data(API_URL)
    names, scores = clean_data(records)

    if not scores:
        print("No valid score data to process.")
        sys.exit(1)

    average = calculate_average(scores)
    print(f"\nNumber of students: {len(scores)}")
    print(f"Average score: {average:.2f}")
    print(f"Highest: {max(scores):.0f} ({names[scores.index(max(scores))]})")
    print(f"Lowest:  {min(scores):.0f} ({names[scores.index(min(scores))]})")

    plot_scores(names, scores, average)


if __name__ == "__main__":
    main()