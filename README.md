# bca-agent-skills

Open-source agent skills designed to help BCA students learn, debug, and prepare for lab sessions—in simple Bengali (বাংলা) or English.

## What's Included

Each skill lives in `.agents/skills/<name>/SKILL.md`:

| Skill | Purpose |
| :--- | :--- |
| [`java-lab-helper`](.agents/skills/java-lab-helper/SKILL.md) | Explain the approach, write clean single-file Java lab programs, compile/test them with `javac`/`java`, and summarize real observed output. |
| [`php-mysql-debugger`](.agents/skills/php-mysql-debugger/SKILL.md) | Find the root cause of PHP/MySQL errors, explain *why* they happen simply, and fix them using prepared statements. |
| [`viva-practice`](.agents/skills/viva-practice/SKILL.md) | Run interactive viva practice based on your own notes, topic, or code—one question at a time with concise feedback. |

## Core Rules Across All Skills

- **Simple Bengali or English**: Matches the student's preferred language.
- **No invented syllabus or exam questions**: Asks you for your syllabus, notes, or code instead of making them up.
- **Honest verification**: Never claims code compiles or works unless it was actually run (and clearly states when it could not be run).
- **Safe PHP/MySQL**: All PHP SQL queries use prepared statements (`mysqli` or `PDO`).

## Install

### Option 1: Clone this repository as your workspace

```bash
git clone https://github.com/<your-username>/bca-agent-skills.git
cd bca-agent-skills
```

Open the folder in Antigravity (or any agent tool that reads `.agents/skills/<name>/SKILL.md`). Antigravity automatically discovers workspace skills under `.agents/skills/`.

### Option 2: Copy skills into your own project

Copy the `.agents/skills` folder into the root of your lab/project repository:

```bash
cp -r bca-agent-skills/.agents /path/to/your-project/
```

To install only one skill, copy its subfolder (for example, `.agents/skills/java-lab-helper/`).

## Usage

Once the skills are in your workspace's `.agents/skills/` folder, just ask naturally:

- **`java-lab-helper`**
  - English: *"Write a Java lab program to check whether a string is a palindrome and test it."*
  - Bengali: *"একটি সংখ্যা even না odd চেক করার Java program লেখো এবং সহজ বাংলায় বোঝাও।"*
- **`php-mysql-debugger`**
  - *"My PHP + MySQL login query breaks on quotes and returns no rows. Find the cause, explain it, and fix it with prepared statements."*
- **`viva-practice`**
  - *"Start viva practice on my `PrimeCheck.java` file. Ask one question at a time in simple English."*

## Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.

## License

This project is licensed under the [MIT License](LICENSE).
