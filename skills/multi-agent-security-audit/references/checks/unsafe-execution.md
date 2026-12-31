# Unsafe execution

## What it is

Input decides what the machine runs. The program meant to use the input as a value, but a shell, an interpreter or a loader treats it as a command or as code. It is among the worst problems, because the attacker then has all the rights of the program.

## How it is attacked

A server converts images by building a command line with the file's name. An attacker uploads a file whose name contains a semicolon and a second command. The shell runs both.

## What to trace

Start from each place that runs something, and go back to who controls each part.

- **Commands.** Look for text joined into a shell command, and for options that turn the shell on. Without a shell, check two more things: can input choose the program, and can a value that starts with `-` become an option of that program?
- **Code from text.** Look for `eval`, `exec`, dynamic functions, expression languages, and formulas or rules written by users.
- **Objects from data.** Look for formats that can create any object or call code while loading, such as Python's pickle, Java and .NET object streams, PHP `unserialize`, Ruby `Marshal` and unsafe YAML. Model files for machine learning can do it too.
- **Loading by name.** Look for imports, plugins, classes, templates or libraries whose name or folder comes from input, or from a folder where others can write.
- **Updates and downloads.** Look for a file that is fetched and then run. Is its signature or checksum checked before it runs, and does the expected value come from a safer place than the file?
- **Model output.** Look for text written by an AI that is run as a command, code or query. Ask who can influence that text, and what limits it when it runs.
- **Sandboxes.** If the project runs untrusted code on purpose, list what it can reach: files, network, environment variables, time and memory. Look for a way to turn the limits off.
- **Surroundings.** Look for programs found through a search path, folder or variable that others can change.

## Not a finding

- A fixed command with no outside input.
- Input passed as a separate argument, without a shell, to a program that can't mistake it for an option.
- Developer tools that run the developer's own commands on their own machine. It is different if the command comes from a project they only opened.
- A loader that accepts only simple values, such as JSON or safe YAML.

## Leave to other checks

- Text that changes a query, a page or a prompt: prompt and data injection.
- Install scripts and build steps: supply-chain and CI compromise.
- Code that was put there to do harm: malicious code and backdoors.
