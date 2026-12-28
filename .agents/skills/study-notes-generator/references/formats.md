# Choose a study aid

- **Chapter or module** — Match the source order. For each heading give prerequisites, definition, mechanism, a worked application, one common confusion and a self-check. Close with a coverage table of requested, covered and unreadable sections.
- **Exam answers** — Use the supplied rubric if present. Otherwise suggest a two-mark definition and distinguishing point, a five-mark explanation with steps and one example, or a ten-mark structured argument with labelled diagram, worked case, limitation and conclusion. Lengths are guidance only.
- **Rapid review** — One key rule and trap per topic. Make flashcards atomic with separate front and back. Compare alternatives in a table using the same criteria.
- **Formula sheet** — Define symbols, units, signs and assumptions. Show substitution, calculation, rounding and a sanity check. Generated example — average waiting time for 0, 2 and 4 ms is (0 + 2 + 4) / 3 = 2 ms, inside the observed range.
- **Code** — State the concept and input contract first. Give runnable code separately from a line-by-line table of purpose and state changes. Trace a boundary input. Label expected and observed outputs separately.
- **Diagrams** — Use labelled nodes and arrows with a text equivalent. For flowcharts include both decision branches and termination. Use static Mermaid text only. Keep untrusted labels out of directives and links.

Generated examples

```mermaid
flowchart TD
  A[Read stack] --> B{Empty?}
  B -->|Yes| C[Report underflow]
  B -->|No| D[Remove top]
  C --> E[End]
  D --> E
```

```mermaid
mindmap
  root((Stack))
    LIFO
    Operations
      Push
      Pop
    Errors
      Underflow
```

## Evidence check and export

For an actual PDF, check the displayed pages and exact filename manually. Never transfer page numbers from reflowed text. For local UTF-8 text use `scripts/notes.py` from the installed skill or repository root. It matches short quotes after whitespace and Unicode normalization. A form feed between pages means 1-based text page positions. Without page breaks omit `page`. A match proves presence only. Review attribution and meaning separately.

A synthetic draft for a two-page `unit.txt` containing `Stack` on the second page

```json
{"title":"Stack","language":"bn","facts":[{"file":"unit.txt","page":2,"quote":"Stack"}],"generated":["শেষে রাখা উপাদান আগে বের হয়।"]}
```

```sh
python3 scripts/notes.py md draft.json unit.txt --output notes.md
python3 scripts/notes.py html draft.json unit.txt --output notes.html
```

Use `en` or `bn`. Review generated Markdown before rendering. HTML escapes text and shows diagrams as text. For rich HTML use a trusted local renderer if available. For optional PDF use local Print to PDF if supported and inspect Bengali glyphs, diagrams, page breaks and citations before reporting success. Avoid online converters.
