# Skill Sketch

Doc to write (truly definitiely) any random skill sketch plan and info.

## Coding Format Preference 

This subsection explains my coding writing preference.

### Writing Format

General preferences:
1. Clean writing and functinal
    - Should be human-easy readable.
2. Use appropiate new line to mark different section or subsection. 

### Comment

General term: 

1. Comment presence is a must. 
2. The main goal is functionality as future development guidance for both human (especially) and any AI agents / LLM.
3. Place comment on the important or foundational section of the code.
4. Use functional amount depending on the context. Find the balance to be not too few (for the sake of writing cleaness) or too much (bloated).
5. We will always review the comment writing eventhough the code is working as intended.

Compulsory comment: 

1. At the beginning of code:
    - Explain briefly what code or file is. 
    - Use multiple line comment. 
    - No need to include any metadata like version, last updated, etc.
    - Info example:
    ```
    The main function script that binds all ngupyl 
    features and functionality into pyl command.

    User or system should source this file to 
    activate pyl.
    ```
2. Before function:
    - Explain briefly what function is for. 
    - Free to use single comments or multiple line comment.
    - Explain the input / argument and return if any. 

3. To mark different phase:
    - Acted like document subsection.
    - Use clear differentiator and ID based on number. Adjust based on the comment mark of the language. ex my usual preference in bash: 
    ```bash
    # ///// 1. Const variables
    # ///// 2. Initiate "section A"
    # ///// 3. Run "section B"
    # ///// 4. Output
    ```


### UI/UX for Terminal Script

General preference in case of making terminal script: 

1. There are 3 possibilites to show splash message of the script or tool name: 
    - None
    - Simple, contains tool name and brief explanation of its purpose Example:
    ```
    | pyl ss -----------------------------------
    | Auto scan and load found pyl and Lmod    |
    | module from a Slurm submit script        |
    --------------------------------------------

    ```
    - ASCII art of the tool name, use simple design (and elegant if possible).

2. If it is asked to show verbose progress, append the following info:
    - Snippet name of the tool / script.
    - Use appropiate new line space if needed or easily readable by human.
    - Example: 
    ```

    [PYL] Activating module wololo
    Env dir : /bla/bla/bla
    PATH    : /bla/bla/bla
    [PYL] Check environment wololo
    [PYL] Sourcing environment wololo

    [PYL] pyl module wololo activated!

    ```

### Additional Request

Any additional or change request will be carried on the fly during development.