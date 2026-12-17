# Comment extractor

Find or remove `# LLM` comments in Python files. A tagged comment and immediately
following contiguous comment-only lines are treated as one block.

```sh
comment-extractor get-comments src
comment-extractor delete-comments src
```

`get-comments` reports files and line numbers. `delete-comments` edits matching
Python files in place, deleting tagged comment-only lines and stripping tagged
inline comments; other comments and code are unchanged. Both commands
default to the current directory when no folders are provided.
