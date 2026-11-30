# [D0-H0]: Knowledge Document Markdown Convention

## [D0-H1]: Document Element and its ID Tag Format

### [D0-H1.1]: Section Hierarchy
- Format:
  - H1: `# [D#-H0]: <Document Title>`
  - H2: `## [D#-H#]: <Section Title>`
  - H3: `### [D#-H#.#]: <Subsection Title>`
  - H4: `#### [D#-H#.#.#]: <Sub-subsection Title>`
- Content under `[D#-H#]` prior to any `[D#-H#.#]` is designated `[D#-H#.0]`.

### [D0-H1.2]: Procedural Steps (Sequential)
- Format:
  `[H<level>-S<ID>]: <Context>`
  1. Step 1.
  2. Step 2, etc.

### [D0-H1.3]: Unordered Points (Non-Procedural)
- Format:
  `[H<level>-P<ID>]: <Context>`
  - Point 1.
  - Point 2, or;
  - Key 1: Point.
  - Key 2: Point, etc.

### [D0-H1.4]: Tables
- Format:
  `[H<level>-T<ID>]: <Table Name>`
  | Header 1 | Header 2, etc |
  | :--- | :--- |
  | Row 1A | Row 1B, etc |
  | Row 2A | Row 2B, etc |
  | etc | etc |

### [D0-H1.5]: Code Blocks
- Format:
  `[H<level>-C<ID>]: [<language>] <Context>`
  ```<language>
  # code here
  ```

## [D0-H2]: Formatting Constraints
- Use literal `[TBD]` for unconfirmed parameters.
- Exclusions: Binary data, images, emojis.

## [D0-H3]: Glossary & Context
- (Optional: Define domain-specific glossaries and contexts here).