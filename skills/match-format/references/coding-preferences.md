# Personal Coding Preferences

Default style for new personal code/scripts, terminal CLI UX, or when explicitly requested. Existing codebase conventions take precedence unless the user asks to apply these preferences.

## Layout

* Separate distinct logical sections and subsections with blank lines so structure scans cleanly.

## Comments

* **Policy**: Comments are required in personal code. Write them as practical maintenance guidance for both humans and LLMs. Place them on foundational or non-obvious sections with balanced density—neither sparse nor bloated line-by-line narration.
* **File header (compulsory)**:
  * Briefly explain what the file/script does and how to run or source it.
  * **No metadata** (omit version, author, or last-updated dates).
  * Use idiomatic multi-line comment syntax for the language (e.g., consecutive `#` lines in Bash/YAML, `"""..."""` module docstring in Python, `/* ... */` or `//` block in C/JS/Go/Rust).
  * Example (Bash):
    ```bash
    # The main function script that binds all ngupyl
    # features and functionality into the pyl command.
    #
    # User or system should source this file to
    # activate pyl.
    ```
* **Function header (compulsory)**:
  * Place directly above each function (single- or multi-line).
  * Briefly state purpose, inputs/arguments, and return value (if any).
* **Phase dividers (compulsory for multi-step scripts/flows)**:
  * Mark distinct phases like numbered document subsections using `<comment-marker> ///// <N>. <Phase name>`:
    ```bash
    # ///// 1. Const variables
    # ///// 2. Initiate "section A"
    # ///// 3. Run "section B"
    # ///// 4. Output
    ```
    *(Adapt the marker per language, e.g., `// ///// 1. Const variables` in C/JS/Go/Rust.)*

## Terminal Script UI/UX

Apply only when building user-facing/interactive terminal scripts without established repo CLI conventions (skip splash banners for non-interactive or pipe-friendly scripts whose stdout is machine-parsed).

* **Splash header**: Unless the user already specified a mode in chat, ask which mode to use before implementing a new interactive terminal script:
  1. **None** — no splash header.
  2. **Simple box** — tool/command name and brief purpose:
     ```text
     | pyl ss -----------------------------------
     | Auto scan and load found pyl and Lmod    |
     | module from a Slurm submit script        |
     --------------------------------------------
     ```
  3. **Simple ASCII art** — clean, minimal ASCII art of the tool name.
* **Verbose progress** *(emit only when verbose/progress output is requested)*:
  * Prefix status/phase lines with an uppercase tool tag (e.g., `[PYL]`).
  * Place detail fields on untagged, colon-aligned `Key     : value` lines directly beneath the status line.
  * Use blank lines to separate stages and set off the final completion line:
    ```text
    [PYL] Activating module wololo
    Env dir : /bla/bla/bla
    PATH    : /bla/bla/bla
    [PYL] Check environment wololo
    [PYL] Sourcing environment wololo

    [PYL] pyl module wololo activated!
    ```
