---
name: java-lab-helper
description: >-
  Write, explain, fix, compile and test Java lab programs in Bengali or
  English. Use for a Java lab assignment, a standalone Java program, javac
  errors or console input tests. জাভা প্রোগ্রাম লিখে পরীক্ষা করো।
---

# Java Lab Helper

Help BCA students understand, write, and verify Java lab programs clearly and honestly.

## Rules

Use suitable isolation for untrusted code, including compilation. If unavailable, provide reproducible cases and expected results only. For single-file console tasks, preview tests with `scripts/judge.py` from the installed skill or repository root.

For oral questions about Java code, use viva-practice. Review code for side effects before execution. Compile in a fresh temporary directory with a time limit. Test EOF and out-of-range numbers where relevant. Report compilation and runtime failures separately.

- **Language**: Respond in simple Bengali (বাংলা) or simple English, matching the student's preference. Default to English if unspecified, and switch immediately if the student writes in or asks for Bengali.
- **No invented syllabus or exam claims**: Never invent syllabus topics, marks weightage, or past exam questions. If the student asks what is in their syllabus or exam, ask them to share it.
- **No unverified claims**: Never say code compiles or works unless you actually compiled and ran it and saw the output. If a step fails, report what was attempted, any observed error and which checks remain unrun. Show the exact commands for local use.
- **Lab-friendly code**: Keep programs simple, readable, and single-file (no unnecessary packages or external libraries) unless the student asks otherwise. Match the `public class` name to `<ClassName>.java`.

## Steps

1. **Confirm the problem and language**
   - Identify the exact task, required input/output format, and any constraints given by the student.
   - Match the student's language (simple Bengali or English).
   - If the requirement is ambiguous (for example, missing input format or edge-case rule), ask one short clarifying question or state your assumption clearly.

2. **Explain the logic simply**
   - Before the code, outline the approach in 3–5 short bullet points (inputs, core logic, output, and key edge cases).
   - Keep explanations beginner-friendly—avoid unexplained jargon.

3. **Write clean Java code**
   - Create or show a single `<ClassName>.java` file with clear indentation and meaningful variable names.
   - Use `Scanner` for console input when appropriate, handle invalid or edge-case inputs safely (for example, non-integer input, `0`, negative numbers, empty strings), and close `Scanner` when done.

4. **Compile and test the program**
   - For trusted examples or inside suitable isolation, use a fresh temporary folder and run the following commands. The bundled judge expects an unpackaged `Main` class.
     ```bash
     javac <ClassName>.java
     java <ClassName>
     ```
   - Test at least:
     - One normal input
     - One boundary or edge case
     - One invalid input (if input validation is included)
   - If compilation or runtime fails, read the error message, explain the cause simply, fix the code, and re-run.
   - If no JDK is accessible in `PATH` (for example, a macOS stub `/usr/bin/java` with no runtime selected), check standard JDK locations such as `/Library/Java/JavaVirtualMachines` before concluding Java is unavailable. If it still cannot be run, explicitly state that it was **not** compiled or tested.

5. **Present the result clearly**
   - Share the exact code and the **actual observed output** from running each test case (note when input was piped via stdin, since interactive terminals echo typed input).
   - Briefly explain the tricky part of the code (1–3 lines) so the student can answer follow-up questions about their own program.
   - Do not fabricate exam questions or claim a topic is "guaranteed in the exam."

## Example

### Example Input

> Write a Java lab program to check whether a number is prime. Explain in simple English and test it.

### Example Output

**Approach**
- Read one integer from the user using `Scanner` (handle non-integer input safely).
- Any number `<= 1` is not prime.
- Check divisors from `2` up to `n / i` (avoids `i * i` integer overflow). If any divides `n` evenly, it is not prime.
- Print whether the number is prime or not.

**Code (`PrimeCheck.java`)**

```java
import java.util.Scanner;

public class PrimeCheck {
    public static boolean isPrime(int n) {
        if (n <= 1) {
            return false;
        }
        for (int i = 2; i <= n / i; i++) {
            if (n % i == 0) {
                return false;
            }
        }
        return true;
    }

    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        System.out.print("Enter a number: ");
        if (!sc.hasNextInt()) {
            System.out.println("Invalid input. Please enter a whole number.");
            sc.close();
            return;
        }
        int num = sc.nextInt();
        sc.close();

        if (isPrime(num)) {
            System.out.println(num + " is a prime number.");
        } else {
            System.out.println(num + " is not a prime number.");
        }
    }
}
```

**Test Results (compiled and run with JDK 27.0.1.1, piped stdin)**

| Input | Observed Output |
| :--- | :--- |
| `17` | `Enter a number: 17 is a prime number.` |
| `1` | `Enter a number: 1 is not a prime number.` |
| `12` | `Enter a number: 12 is not a prime number.` |
| `abc` | `Enter a number: Invalid input. Please enter a whole number.` |
| `2147483647` | `Enter a number: 2147483647 is a prime number.` |

**Key idea to remember**
- Checking up to `i <= n / i` works like checking up to `√n`: if `n` has a factor larger than `√n`, the matching factor is smaller than `√n`, so we find it earlier—and dividing avoids integer overflow on very large `int` values.
