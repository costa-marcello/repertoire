# README Style Guide

## Common Mistakes

- **No install steps** - Never assume setup is obvious
- **No examples** - Show, don't just tell
- **Wall of text** - Use headers, tables, lists
- **Stale content** - Add a "Last reviewed" date to config READMEs, and to internal ones that drift
- **Generic tone** - Write for YOUR audience

## Prose Mistakes with Examples

The project details in these examples are made up. A number, benefit, or reason goes in a README only when a benchmark, comment, commit, or the user supplies it.

### 1. Vague Descriptions

| Before | After | Why |
|--------|-------|-----|
| "A powerful tool for developers" | "Converts Markdown to PDF with syntax highlighting" | Says what it actually does |
| "Makes things easier" | "Deploys every service in the repo with one command" | Concrete, and the code can show it |
| "Handles various file types" | "Supports CSV, JSON, XML, and Parquet" | Specific, scannable |

### 2. Missing the "Why"

| Before | After | Why |
|--------|-------|-----|
| "Uses Redis for caching" | "Caches API responses in Redis, so repeat queries stay inside the rate limit" | Explains the benefit, when a comment or the author says so |
| "Written in Rust" | "Written in Rust, so it ships as one binary with no runtime to install" | Gives a reason the reader can check |

### 3. Assuming Context

| Before | After | Why |
|--------|-------|-----|
| "Run the usual setup" | "Run `npm install && npm run build`" | Explicit commands |
| "Configure the environment" | "Copy `.env.example` to `.env` and set `DATABASE_URL`" | Step-by-step |
| "Works like other CLI tools" | "Uses standard flags: `-v` for verbose, `-h` for help" | Don't assume familiarity |

### 4. Burying Important Info

| Before | After | Why |
|--------|-------|-----|
| "Note: requires Node 18+" (at the bottom) | **Requirements** section before the install command | Critical info upfront |
| "By the way, this deletes your data" (mid-paragraph) | A warning before the command that does it | Dangerous actions highlighted |

### 5. Over-Explaining Simple Things

| Before | After | Why |
|--------|-------|-----|
| "To install the package, you'll want to open your terminal application and type the following command..." | `npm install mytool` | Let the code speak |
| "The next step in the process is to..." | (just show the next step) | Remove filler |
