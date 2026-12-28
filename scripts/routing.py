"""Offline discovery smoke tests. No model calls or changes to agent routing."""

# Use the same vocabulary for every prompt. Subject names alone are ambiguous.
CUES = (
    "java lab", "java program", "javac", "জাভা প্রোগ্রাম",
    "php crud", "php syntax", "headers already sent", "mysqli", "পিএইচপি ফর্মের",
    "inner join", "left join", "group by", "having", "subqueries", "normalization",
    "standalone sql", "এসকিউএল কুয়েরি",
    "next topic", "one topic at a time", "analogies", "practice questions", "সিলেবাস ধরে",
    "previous-year", "model paper", "mock test", "answer key", "revision plan",
    "study session", "choose a bca skill", "পড়ার ধাপ সাজাও", "due topics", "mistake notebook", "spaced review",
    "chapter notes", "module notes", "revision notes", "flashcards", "formula sheets", "mind maps", "নোট বানাও",
    "মডেল প্রশ্নপত্র", "viva", "mock oral", "code-output", "ভাইভা",
)

CASES = {
    "java-lab-helper": (
        "Write a Java lab program to check palindrome and test it.",
        "Help me fix and compile my Java lab assignment using javac.",
        "জাভা প্রোগ্রাম লিখে পরীক্ষা করো।",
    ),
    "php-mysql-debugger": (
        "My PHP + MySQL login query fails with headers already sent and SQL error.",
        "Debug my PHP CRUD form using prepared statements.",
        "পিএইচপি ফর্মের ভুল ঠিক করো।",
    ),
    "viva-practice": (
        "Take my OOP and DBMS viva one question at a time with score.",
        "Run a mock oral exam on Java code-output prediction.",
        "SQL নিয়ে ভাইভা নাও।",
    ),
    "syllabus-tutor": (
        "Teach my uploaded syllabus one topic at a time with analogies and wait for Next Topic.",
        "Explain the next unit from my syllabus in detailed Bengali with practice questions.",
        "সিলেবাস ধরে পড়াও।",
    ),
    "exam-preparation": (
        "Analyze my uploaded previous-year papers and create a model paper and revision plan.",
        "Build a mock test with answer key and topic priorities from my syllabus and past papers.",
        "মডেল প্রশ্নপত্র তৈরি করো।",
    ),
    "sql-lab-helper": (
        "Teach SQL INNER JOIN, GROUP BY aggregation, and 3NF normalization on an isolated test database.",
        "Help me run and verify a database practical query with subqueries and HAVING.",
        "এসকিউএল কুয়েরি বোঝাও।",
    ),
    "smart-study-coordinator": (
        "Choose a BCA skill for today's study session.",
        "Practise my mistake notebook and check due topics.",
        "পড়ার ধাপ সাজাও।",
    ),
    "study-notes-generator": (
        "Make chapter notes from this syllabus.",
        "Give me flashcards and formula sheets.",
        "মডিউল ধরে নোট বানাও।",
    ),
    None: (
        "Java", "DBMS", "Write meeting notes.", "Schedule a study room.",
        "Review a JavaScript animation.", "Change the CSS of my login page.",
        "Schedule a meeting.", "Translate this university syllabus into French.",
        "Book a train to the exam centre.", "বাংলায় একটি কবিতা লেখো।",
    ),
}


def cues(text):
    words = " " + "".join(c if c.isalnum() or c == "-" or "\u0980" <= c <= "\u09ff"
                          else " " for c in text.casefold()) + " "
    return {phrase for phrase in CUES if f" {phrase} " in words}


def candidates(prompt, descriptions):
    signals = cues(prompt)
    return {name for name, desc in descriptions.items() if signals & cues(desc)}


def route(prompt, descriptions):
    """Resolve a single requested output. Leave genuine ambiguity to the student."""
    found = candidates(prompt, descriptions)
    if len(found) == 1:
        return next(iter(found))
    if not found:
        return None
    sequence = (" then ", " followed by ", " তারপর ", " এরপরে ")
    coordinator = "smart-study-coordinator"
    if coordinator in descriptions and any(word in prompt.casefold() for word in sequence):
        return coordinator
    modes = found & {coordinator, "study-notes-generator", "viva-practice", "exam-preparation"}
    if len(modes) == 1:
        return next(iter(modes))
    if found == {"php-mysql-debugger", "sql-lab-helper"}:
        return "php-mysql-debugger"
    return None
