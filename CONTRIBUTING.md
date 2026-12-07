# Contributing

## Commit messages

All commits follow [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/)
as described in [How to Write Better Git Commit Messages](https://www.freecodecamp.org/news/how-to-write-better-git-commit-messages/) (freeCodeCamp).

### Format

```
<type>[optional scope]: <description>

[optional body]

[optional footer(s)]
```

### Types

| Type       | Use for                                                       |
|------------|----------------------------------------------------------------|
| `feat`     | a new feature                                                  |
| `fix`      | a bug fix                                                      |
| `chore`    | changes unrelated to a fix or feature (e.g. updating dependencies) |
| `refactor` | refactored code that neither fixes a bug nor adds a feature    |
| `docs`     | documentation only (e.g. README)                               |
| `style`    | formatting/whitespace changes that do not affect meaning       |
| `test`     | adding or correcting tests                                     |
| `perf`     | performance improvements                                       |
| `ci`       | continuous integration changes                                 |
| `build`    | build system or external dependencies                          |
| `revert`   | reverting a previous commit                                    |

### Rules

1. **Lowercase subject, no trailing period** — when using Conventional
   Commits, keep the type and description all lowercase.
2. **Imperative mood** — e.g. `add fix for dark mode toggle state`,
   not `added a fix`.
3. **Length** — subject line ideally ≤ 50 characters; body lines ≤ 72 characters.
4. **Direct content** — no filler words ("kind of", "maybe", "I think").
5. **Explain what and why** — assume the reader has no other context;
   use the body for details that do not fit in the subject.

### Examples

Good:

```
feat: improve performance with lazy load implementation for images
chore: update npm dependency to latest version
fix: add margin to nav items to prevent them from overlapping the logo
```

Bad:

```
fixed bug on landing page
Changed style
oops
I think I fixed it this time?
```

### Body and footer

Use the body (after a blank line) for detail, and the footer for
`BREAKING CHANGE: <description>` or issue links such as `Closes #123`:

```
fix: fix foo to enable bar

This fixes the broken behavior of the component by doing xyz.

BREAKING CHANGE
Before this fix foo wasn't enabled at all, behavior changes from <old> to <new>

Closes #123
```

### Setup (once per clone)

Use the repo's commit template so the format above is in front of you
for every commit:

```bash
git config commit.template .gitmessage
```
